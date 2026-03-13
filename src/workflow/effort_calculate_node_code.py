"""
Dify「工作量计算」节点内嵌代码（无 src 依赖，仅用标准库）
根据 UFP、TCF、生产定额计算 AFP 与预估工作量（人日/人月）。

输入变量：arg1 = UFP计算输出（ufp_calculate），arg2 = GSC评估输出（gsc_assessment）。
可选：生产定额由 arg1/arg2 中的 productivity_rate 传入，或默认 0.5 FP/人日。
输出变量：effort_calculate（object），含 afp、effort_man_days、effort_man_months、status_message、process_state。
"""


def main(arg1, arg2=None) -> dict:
    """
    计算 AFP = UFP × TCF，工作量(人日) = AFP ÷ 生产定额，人月 = 人日/22。
    arg1: ufp_calculate 对象（含 ufp），或整节点输出 { "ufp_calculate": {...} }
    arg2: gsc_assessment 对象（含 tcf），或整节点输出 { "gsc_assessment": {...} }
    生产定额：从 arg1/arg2 的 productivity_rate 读取，缺省 0.5
    """
    # 取出 ufp_calculate
    ufp_data = arg1
    if isinstance(ufp_data, dict) and "ufp_calculate" in ufp_data and isinstance(ufp_data["ufp_calculate"], dict):
        ufp_data = ufp_data["ufp_calculate"]
    if not isinstance(ufp_data, dict):
        ufp_data = {}
    ufp = ufp_data.get("ufp")
    if ufp is None:
        ufp = ufp_data.get("summary", {}).get("ufp") if isinstance(ufp_data.get("summary"), dict) else None
    try:
        ufp = float(ufp)
    except (TypeError, ValueError):
        ufp = 0.0
    ufp = max(0.0, ufp)

    # 取出 gsc_assessment
    gsc_data = arg2
    if isinstance(gsc_data, dict) and "gsc_assessment" in gsc_data and isinstance(gsc_data["gsc_assessment"], dict):
        gsc_data = gsc_data["gsc_assessment"]
    if not isinstance(gsc_data, dict):
        gsc_data = {}
    tcf = gsc_data.get("tcf")
    try:
        tcf = float(tcf)
    except (TypeError, ValueError):
        tcf = 1.0
    tcf = max(0.0, tcf) if tcf is not None else 1.0

    # 生产定额（FP/人日），默认 0.5
    productivity_rate = None
    for src in (ufp_data, gsc_data, (arg1 if isinstance(arg1, dict) else {}), (arg2 if isinstance(arg2, dict) else {})):
        if isinstance(src, dict) and "productivity_rate" in src:
            try:
                productivity_rate = float(src["productivity_rate"])
                break
            except (TypeError, ValueError):
                pass
    if productivity_rate is None or productivity_rate <= 0:
        productivity_rate = 0.5

    # AFP = UFP × TCF
    afp = round(ufp * tcf, 2)
    # 工作量(人日) = AFP ÷ 生产定额
    effort_man_days = round(afp / productivity_rate, 2)
    # 人月 ≈ 人日 / 22
    effort_man_months = round(effort_man_days / 22.0, 2)

    effort_calculate = {
        "ufp": ufp,
        "tcf": tcf,
        "afp": afp,
        "productivity_rate": productivity_rate,
        "effort_man_days": effort_man_days,
        "effort_man_months": effort_man_months,
    }

    status_message = "[工作量计算] 已完成。AFP = %s，预估 %s 人日（约 %s 人月），生产定额 %s FP/人日。" % (
        afp, effort_man_days, effort_man_months, productivity_rate
    )
    process_state = {
        "step_name": "工作量计算",
        "status": "done",
        "summary": {
            "afp": afp,
            "effort_man_days": effort_man_days,
            "effort_man_months": effort_man_months,
        },
    }

    return {
        "effort_calculate": effort_calculate,
        "status_message": status_message,
        "process_state": process_state,
    }
