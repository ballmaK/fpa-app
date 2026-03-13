"""
Dify「最终报告格式化」代码节点（无 src 依赖）
将 工作量计算 / UFP / GSC 等结果格式化为一段可读的 Markdown 报告，
供「最终回复」节点展示，避免直接输出多段 JSON。
"""


def main(arg1, arg2=None) -> dict:
    """
    arg1: effort_calculate 节点输出（含 ufp、tcf、afp、effort_man_days、effort_man_months 等）
    可选：若传入的为包含 ufp_calculate / gsc_assessment 的汇总，则从中取 function_points、summary、scores 丰富报告
    arg2: 可选，ufp_calculate 节点输出（用于输出功能点清单与 by_type）
    """
    effort = arg1
    if isinstance(effort, dict) and "effort_calculate" in effort:
        effort = effort["effort_calculate"]
    if not isinstance(effort, dict):
        effort = {}

    ufp = effort.get("ufp")
    tcf = effort.get("tcf")
    afp = effort.get("afp")
    man_days = effort.get("effort_man_days")
    man_months = effort.get("effort_man_months")
    rate = effort.get("productivity_rate")

    lines = [
        "## 功能点分析报告",
        "",
        "### 一、规模与工作量",
        "| 指标 | 数值 |",
        "|------|------|",
        "| 未调整功能点（UFP） | %s |" % (ufp if ufp is not None else "—"),
        "| 技术复杂度调整因子（TCF） | %s |" % (tcf if tcf is not None else "—"),
        "| 调整后功能点（AFP） | %s |" % (afp if afp is not None else "—"),
        "| 生产定额 | %s FP/人日 |" % (rate if rate is not None else "—"),
        "| **预估工作量（人日）** | **%s** |" % (man_days if man_days is not None else "—"),
        "| **预估工作量（人月）** | **%s** |" % (man_months if man_months is not None else "—"),
        "",
    ]

    # 若传入 arg2（ufp_calculate）或 arg1 中含 ufp_calculate，补充功能点清单与按类型汇总
    ufp_data = arg2
    if isinstance(ufp_data, dict) and "ufp_calculate" in ufp_data:
        ufp_data = ufp_data["ufp_calculate"]
    if ufp_data is None and isinstance(arg1, dict) and "ufp_calculate" in arg1:
        ufp_data = arg1["ufp_calculate"]
    if isinstance(ufp_data, dict):
        summary = ufp_data.get("summary") or {}
        by_type = summary.get("by_type") or {}
        if by_type:
            lines.append("### 二、功能点类型分布")
            lines.append("| 类型 | 数量 | 权重和 |")
            lines.append("|------|------|--------|")
            for t, v in by_type.items():
                c = v.get("count", 0)
                w = v.get("weight_sum", 0)
                lines.append("| %s | %s | %s |" % (t, c, w))
            lines.append("")

        fps = ufp_data.get("function_points") or []
        if fps:
            lines.append("### 三、功能点清单")
            lines.append("| 序号 | 名称 | 类型 | 复杂度 | 权重 |")
            lines.append("|------|------|------|--------|------|")
            for i, fp in enumerate(fps[:30], 1):  # 最多 30 条，避免过长
                name = (fp.get("name") or "")[:20]
                typ = fp.get("type") or "—"
                comp = fp.get("complexity") or "—"
                w = fp.get("weight") or "—"
                lines.append("| %d | %s | %s | %s | %s |" % (i, name, typ, comp, w))
            if len(fps) > 30:
                lines.append("| ... | （共 %d 项，仅展示前 30 项） | | | |" % len(fps))
            lines.append("")

    report_text = "\n".join(lines)
    status_message = "[报告生成] 已完成。已生成功能点分析报告（UFP=%s，AFP=%s，预估 %s 人日）。" % (
        ufp if ufp is not None else "—", afp if afp is not None else "—", man_days if man_days is not None else "—"
    )
    process_state = {"step_name": "报告生成", "status": "done", "summary": {"ufp": ufp, "afp": afp, "effort_man_days": man_days, "effort_man_months": man_months}}
    return {"report_text": report_text, "status_message": status_message, "process_state": process_state}
