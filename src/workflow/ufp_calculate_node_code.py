"""
Dify「UFP计算」节点内嵌代码（无 src 依赖，仅用标准库）
复制下方 main 函数整体到 Dify 代码节点的编辑器中。

输入变量：arg1 绑定到 复杂度评估节点 的输出（complexity_evaluate 对象）。
输出变量：ufp_calculate（object），包含 ufp、function_points、summary。
"""


def main(arg1, arg2=None) -> dict:
    """
    接收复杂度评估节点的输出，整理并输出 UFP 及汇总信息，供下游（TCF/工作量/报告）使用。
    arg1: complexity_evaluate 对象，含 ufp、function_points、errors。
    arg2: 未使用。
    """
    # 兼容：若传入的是整节点输出 { "complexity_evaluate": {...} }，则取出内部对象
    data = arg1
    if isinstance(data, dict) and "complexity_evaluate" in data and isinstance(data["complexity_evaluate"], dict):
        data = data["complexity_evaluate"]

    if not isinstance(data, dict):
        return {
            "ufp_calculate": {
                "ufp": 0.0,
                "function_points": [],
                "summary": {"total_count": 0, "by_type": {}, "errors": ["输入格式错误：需为 complexity_evaluate 对象"]},
            }
        }

    function_points = data.get("function_points")
    if not isinstance(function_points, list):
        function_points = []

    # 优先使用已有 ufp，否则按权重求和
    ufp = data.get("ufp")
    if ufp is None or not function_points:
        ufp_sum = 0.0
        for fp in function_points:
            if isinstance(fp, dict) and "weight" in fp:
                ufp_sum += float(fp["weight"])
        ufp = round(ufp_sum, 2)
    else:
        ufp = round(float(ufp), 2)

    errors = data.get("errors")
    if not isinstance(errors, list):
        errors = []

    # 按类型汇总数量与权重
    by_type = {}
    for fp in function_points:
        if not isinstance(fp, dict):
            continue
        t = fp.get("type") or "UNKNOWN"
        by_type.setdefault(t, {"count": 0, "weight_sum": 0})
        by_type[t]["count"] += 1
        by_type[t]["weight_sum"] += int(fp.get("weight") or 0)

    summary = {
        "total_count": len(function_points),
        "ufp": ufp,
        "by_type": by_type,
        "errors": errors,
    }

    status_message = "[UFP计算] 已完成。功能点总数 %d，UFP = %s。" % (len(function_points), ufp)
    if errors:
        status_message += " 存在 %d 条异常。" % len(errors)
    process_state = {
        "step_name": "UFP计算",
        "status": "done",
        "summary": {"ufp": ufp, "total_count": len(function_points), "by_type": by_type},
    }

    return {
        "ufp_calculate": {
            "ufp": ufp,
            "function_points": function_points,
            "summary": summary,
        },
        "status_message": status_message,
        "process_state": process_state,
    }
