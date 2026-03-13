"""
Dify「GSC评估」节点内嵌代码（无 src 依赖，仅用标准库）
接收 14 项 GSC 评分（0-5），计算总分与 TCF，供下游 AFP/工作量使用。

输入变量：arg1 = GSC 评分（object，14 项），arg2 = 可选（如 ufp_calculate 供上游 LLM 参考）。
输出变量：gsc_assessment（object），含 scores、total_score、tcf、status_message、process_state。
"""

# IFPUG 14 项 GSC 英文 key，与项目 fpa_models 一致
GSC_KEYS = [
    "data_communications",      # 1. 数据通信
    "distributed_data",        # 2. 分布式数据处理
    "performance",             # 3. 性能
    "heavily_used_config",     # 4. 重度使用的配置
    "transaction_rate",        # 5. 事务率
    "online_data_entry",       # 6. 在线数据输入
    "end_user_efficiency",     # 7. 最终用户效率
    "online_update",           # 8. 在线更新
    "complex_processing",      # 9. 复杂处理
    "reusability",             # 10. 可重用性
    "installation_ease",      # 11. 安装便利性
    "operational_ease",        # 12. 操作便利性
    "multiple_sites",          # 13. 多站点
    "facilitate_change",       # 14. 易变更性
]

# 中文名，用于展示与 LLM 输出解析
GSC_NAMES_CN = [
    "数据通信", "分布式数据处理", "性能", "重度使用的配置", "事务率",
    "在线数据输入", "最终用户效率", "在线更新", "复杂处理", "可重用性",
    "安装便利性", "操作便利性", "多站点", "易变更性",
]


def main(arg1, arg2=None) -> dict:
    """
    根据 14 项 GSC 评分计算 total_score 与 TCF。
    arg1: GSC 评分，支持以下格式之一：
          - Dify LLM 输出：{ "text": "{\"data_communications\": 0, ...}" }
          - 字典，key 为英文名或 gsc_1..gsc_14，或含 gsc/gsc_scores/scores
          - JSON 字符串（含 14 项评分的对象）
    arg2: 未使用
    """
    import json
    import re
    raw = arg1
    # 兼容 Dify LLM 节点输出：{ "text": "JSON字符串" }
    if isinstance(raw, dict) and "text" in raw:
        raw = raw["text"]
    data = raw
    if isinstance(data, str):
        data = data.strip()
        parsed = None
        try:
            parsed = json.loads(data)
        except json.JSONDecodeError:
            pass
        if not parsed and "```" in data:
            for block in re.findall(r"```(?:json)?\s*([\s\S]*?)```", data):
                try:
                    parsed = json.loads(block.strip())
                    break
                except json.JSONDecodeError:
                    continue
        if isinstance(parsed, dict):
            data = parsed
        else:
            data = {}
    elif not isinstance(data, dict):
        data = {}

    # 兼容：从 gsc、gsc_scores、scores 等子对象中取分
    if "gsc" in data and isinstance(data["gsc"], dict):
        data = data["gsc"]
    elif "gsc_scores" in data and isinstance(data["gsc_scores"], dict):
        data = data["gsc_scores"]
    elif "scores" in data and isinstance(data["scores"], dict):
        data = data["scores"]

    scores = {}
    for i, key in enumerate(GSC_KEYS):
        # 支持英文 key、gsc_1..gsc_14、中文 key（若上游 LLM 用中文）
        v = data.get(key) or data.get("gsc_%d" % (i + 1)) or data.get(GSC_NAMES_CN[i])
        if v is None:
            v = 0
        try:
            v = int(v)
        except (TypeError, ValueError):
            v = 0
        scores[key] = max(0, min(5, v))

    total_score = sum(scores.values())
    # TCF = 0.65 + 0.01 * ΣGSC
    tcf = round(0.65 + 0.01 * total_score, 2)

    gsc_assessment = {
        "scores": scores,
        "total_score": total_score,
        "tcf": tcf,
    }

    status_message = "[GSC评估] 已完成。14 项总分 %d，TCF = %s。" % (total_score, tcf)
    process_state = {
        "step_name": "GSC评估",
        "status": "done",
        "summary": {"total_score": total_score, "tcf": tcf},
    }

    return {
        "gsc_calculate": gsc_assessment,
        "status_message": status_message,
        "process_state": process_state,
    }
