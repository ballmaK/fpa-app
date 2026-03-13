"""
Dify「需求文档预处理」代码节点（可选，用于缩短需求解析耗时）
在需求解析 LLM 之前对需求文档做长度截断与空白整理，减少输入 token，从而缩短解析耗时。
不改变文档语义与功能，仅做安全截断与清洗。
"""


def main(arg1, arg2=None) -> dict:
    """
    arg1: 原始需求文档（字符串），或 { "requirement_document": "..." } 或 开始节点传入的变量
    arg2: 可选，最大保留字符数（默认 4000）。若为数字或可转为数字的字符串则生效
    """
    raw = arg1
    if isinstance(raw, dict):
        raw = raw.get("requirement_document") or raw.get("requirement") or raw.get("text") or ""
    if not isinstance(raw, str):
        raw = str(raw) if raw is not None else ""

    doc = raw.strip()
    if not doc:
        return {"requirement_document": ""}

    # 最大字符数（约 4000 字 ≈ 2K+ 中英 token 量级，可按需调大）
    max_chars = 4000
    if arg2 is not None:
        try:
            max_chars = int(arg2)
            if max_chars < 100:
                max_chars = 4000
        except (TypeError, ValueError):
            pass

    if len(doc) <= max_chars:
        return {"requirement_document": doc}

    # 按段落或句号截断，避免截在词中间
    doc = doc[: max_chars]
    last_period = max(doc.rfind("。"), doc.rfind("\n"), doc.rfind("."), doc.rfind("；"))
    if last_period > max_chars // 2:
        doc = doc[: last_period + 1]
    doc = doc.rstrip()
    doc = doc + "\n\n（以上为需求文档前%d字，已截断。请仅基于以上内容提取功能点。）" % max_chars

    return {"requirement_document": doc}
