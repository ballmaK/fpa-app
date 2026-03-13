"""
Dify「过程状态输出」节点内嵌代码（无 src 依赖）
放在关键业务节点（如复杂度评估、UFP计算）之后，用于生成当前步骤的状态与可读文案，
便于接「回复」节点做中间过程输出。

输入变量：arg1 = 步骤名称（str），arg2 = 上一步节点的输出（object）。
输出变量：process_state（object），status_message（str，供回复节点展示）。
"""


def main(arg1, arg2=None) -> dict:
    """
    根据步骤名称和上一步输出，生成统一的过程状态与可读消息。
    arg1: 步骤名称，如 "功能点解析"、"复杂度评估"、"UFP计算"、"TCF与工作量"
    arg2: 上一步节点的输出（如 complexity_evaluate、ufp_calculate 等）
    """
    import time
    step_name = str(arg1 or "未命名步骤").strip()
    payload = arg2

    # 兼容：若传入整节点输出 { "complexity_evaluate": {...} } 或 { "ufp_calculate": {...} }，则取出内部对象
    data = payload
    if isinstance(payload, dict):
        if "complexity_evaluate" in payload and isinstance(payload["complexity_evaluate"], dict):
            data = payload["complexity_evaluate"]
            if not step_name or step_name == "未命名步骤":
                step_name = "复杂度评估"
        elif "ufp_calculate" in payload and isinstance(payload["ufp_calculate"], dict):
            data = payload["ufp_calculate"]
            if not step_name or step_name == "未命名步骤":
                step_name = "UFP计算"

    process_state = {
        "step_name": step_name,
        "status": "done",
        "summary": {},
        "timestamp": round(time.time(), 2),
    }
    status_message = ""

    if not isinstance(data, dict):
        process_state["status"] = "unknown"
        process_state["summary"] = {"error": "无有效输出"}
        status_message = "[%s] 已完成，但无有效输出数据。" % step_name
        return {"process_state": process_state, "status_message": status_message}

    # 根据数据结构生成 summary 与 status_message
    if "ufp" in data and "function_points" in data:
        # 复杂度评估 或 UFP计算 输出
        ufp = data.get("ufp")
        fps = data.get("function_points") or []
        errs = data.get("errors") or []
        n = len(fps)
        process_state["summary"] = {
            "ufp": ufp,
            "function_point_count": n,
            "errors_count": len(errs),
        }
        status_message = "[%s] 已完成。识别功能点 %d 个，当前 UFP = %s。" % (step_name, n, ufp)
        if errs:
            status_message += " 存在 %d 条解析/评估异常，详见最终报告。" % len(errs)
    elif "summary" in data and isinstance(data["summary"], dict):
        # 已有 summary（如 UFP 节点的 summary）
        s = data["summary"]
        process_state["summary"] = {
            "ufp": s.get("ufp"),
            "total_count": s.get("total_count"),
            "by_type": s.get("by_type"),
        }
        ufp = s.get("ufp")
        total = s.get("total_count", 0)
        status_message = "[%s] 已完成。功能点总数 %s，UFP = %s。" % (step_name, total, ufp)
    else:
        process_state["summary"] = {"raw_keys": list(data.keys())[:10]}
        status_message = "[%s] 已完成。" % step_name

    return {"process_state": process_state, "status_message": status_message}
