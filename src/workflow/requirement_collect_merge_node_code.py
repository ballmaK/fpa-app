"""
Dify「需求收集合并」代码节点（多轮对话用）
将多轮用户回复合并为一份 requirement_document，并判断是否结束收集。
与多轮需求收集改造方案配合使用：前半段用对话收集需求，本节点输出合并结果与是否继续。

入参（显式传入）：
  - user_message：本轮用户输入（字符串）
  - accumulated_requirement：上一轮已合并的需求文本（字符串，首轮可空）
  - round_index：当前轮次（从 1 开始，可选）
  - uploaded_file_content：可选，由 Dify 文档提取器解析上传文件得到的纯文本。首轮且有值时直接作为需求文档（视为已有文档），无值时走多轮对话收集

输出：
  - requirement_document：合并后的需求全文，供后续「需求预处理 → 需求解析 LLM」使用
  - continue_collecting：是否继续收集（True=继续问用户，False=进入分析）
  - suggest_refinement：是否建议追问「是否需要我们根据此描述帮您细化需求」（首轮且描述较短时为 True）
  - ask_user_to_paste：用户选择了「上传需求文档」时为 True，工作流可回复「请直接粘贴文档内容…」
  - status_message：简短状态说明
  - round_index：当前轮次（1、2、3…）
  - next_round_index：下一轮应使用的轮次。变量赋值器请保存 next_round_index 到会话变量 round_index
"""

# 用户说以下任一视为「我要上传/粘贴需求文档」（未上传文件时），不写入 requirement_document，仅触发引导粘贴的回复
UPLOAD_INTENT_KEYWORDS = ("上传需求文档", "上传文档", "我有需求文档", "粘贴需求文档", "我有文档")

# 用户回复「需要」表示已选择「要细化」，下一句应由 LLM 引导补充，不再重复问「是否需要细化」
REFINEMENT_YES_KEYWORDS = ("需要", "要", "好的", "可以", "帮我细化")

# 用户说以下任一即视为「结束收集，开始分析」（不含单字「开始」，避免与「我们开始吧」等开场混淆）
END_KEYWORDS = ("开始分析", "够了", "就这些", "没了", "没有补充", "可以了", "进入分析", "分析吧")

# 首轮用户消息低于此字符数视为「简单描述」，建议追问是否需要需求细化
SIMPLE_DESCRIPTION_THRESHOLD = 80


def main(user_message, accumulated_requirement=None, round_index=1, uploaded_file_content=None) -> dict:
    """
    :param user_message: 本轮用户输入
    :param accumulated_requirement: 上一轮已合并的需求文本，首轮传 None 或 ""
    :param round_index: 当前轮次，从 1 开始
    :param uploaded_file_content: 上传文件经文档提取器解析后的纯文本，首轮且有值时直接作为需求文档（不依赖下拉选择）
    """
    msg = _str(user_message)
    prev = _str(accumulated_requirement)
    file_content = _str(uploaded_file_content)
    # 多文件时 Dify 可能传 list，合并为一段文本
    if isinstance(uploaded_file_content, (list, tuple)):
        file_content = "\n\n".join(_str(x) for x in uploaded_file_content).strip()

    try:
        rnd = int(round_index) if round_index is not None else 1
        if rnd < 1:
            rnd = 1
    except (TypeError, ValueError):
        rnd = 1

    # 是否结束收集：用户说「开始分析」等明确结束词 或 达到最大轮次
    msg_stripped = msg.strip()
    end_by_keyword = any(kw in msg_stripped for kw in END_KEYWORDS)
    max_rounds = 10
    end_by_round = rnd >= max_rounds

    # 是否「已有文档」：仅根据首轮是否上传并解析出内容判断，无需用户下拉选择
    has_uploaded_doc = rnd == 1 and bool(file_content)
    # 用户说「上传需求文档」等但未上传文件时，引导粘贴
    ask_user_to_paste = False
    if has_uploaded_doc:
        requirement_document = file_content
        continue_collecting = False  # 已有上传文档则直接进入分析，不再多轮追问
        status_message = "[需求收集] 已使用上传的文档内容，进入分析。"
    elif rnd == 1 and any(kw in msg_stripped for kw in UPLOAD_INTENT_KEYWORDS):
        ask_user_to_paste = True
        requirement_document = prev
        continue_collecting = True
        status_message = "[需求收集] 用户选择上传文档，已提示粘贴内容。"
    elif end_by_keyword or end_by_round:
        continue_collecting = False
        requirement_document = prev
        if end_by_keyword:
            status_message = "[需求收集] 用户已确认结束收集，将进入功能点分析。"
        else:
            status_message = "[需求收集] 已达最大轮次 %d，结束收集。" % max_rounds
    else:
        # 追加本轮内容
        if prev:
            requirement_document = prev.rstrip() + "\n\n" + _section(rnd, msg_stripped)
        else:
            requirement_document = msg_stripped
        continue_collecting = True
        status_message = "[需求收集] 第 %d 轮已合并，请继续补充或回复「开始分析」。" % rnd

    # 首轮且用户描述较短时，建议追问「是否需要我们根据此描述帮您细化需求」（排除上传意图）
    # 若用户已回复「需要」等（或已有上一轮内容），不再重复问，避免死循环（尤其当 round_index 未正确写回时）
    is_refinement_yes = any(kw in msg_stripped for kw in REFINEMENT_YES_KEYWORDS)
    suggest_refinement = (
        rnd == 1
        and not ask_user_to_paste
        and bool(msg_stripped)
        and len(msg_stripped) < SIMPLE_DESCRIPTION_THRESHOLD
        and not is_refinement_yes
        and not prev
    )

    return {
        "requirement_document": requirement_document or "",
        "continue_collecting": continue_collecting,
        "suggest_refinement": suggest_refinement,
        "ask_user_to_paste": ask_user_to_paste,
        "status_message": status_message,
        "round_index": rnd,
        "next_round_index": rnd + 1,
    }


def _str(x):
    if x is None:
        return ""
    if isinstance(x, str):
        return x.strip()
    return str(x).strip() if x else ""


def _section(round_index, text):
    """给本轮内容加一个小标题，便于阅读"""
    if not text:
        return ""
    return "【第%d轮补充】\n%s" % (round_index, text)
