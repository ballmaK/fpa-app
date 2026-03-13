"""
Dify「报告生成」代码节点（无 src 依赖）
报告展示逻辑：
  1. 必须包含：所提取的功能点分析结果数据（功能点明细表）
  2. 必须包含：各环节产生的分析数据（解析、复杂度、UFP、GSC、工作量各环节）
  3. 必须包含：最终结果数据（AFP、工作量等）

入参（显式传入，在 Dify 中按下列连线）：
  - effort_calculate  ← 工作量计算节点
  - ufp_calculate     ← UFP 计算节点
  - gsc_assessment    ← GSC 评估节点
  - complexity_evaluate ← 复杂度评估节点（可选）

节点输出（请在 Dify 中声明以下变量以便下游使用）：
  - report_text：本节点已渲染好的报告正文（Markdown 字符串），直接展示用。
  - report_data：结构化数据（JSON 对象），供【其他需要渲染报告的使用者】使用，
                 含 functions、各环节数据、最终结果等，便于自有界面/模板/图表二次渲染。
  - summary_data、status_message、process_state：其余输出。
"""


def main(
    effort_calculate,
    ufp_calculate,
    gsc_assessment,
    complexity_evaluate=None,
) -> dict:
    """
    显式传入各环节数据，便于在 Dify 中按节点连线。

    :param effort_calculate: 工作量计算节点输出（需含 afp、tcf、effort_man_days、effort_man_months、productivity_rate）
    :param ufp_calculate: UFP 计算节点输出（需含 function_points、summary、ufp）
    :param gsc_assessment: GSC 评估节点输出（需含 total_score、tcf、scores）
    :param complexity_evaluate: 可选，复杂度评估节点输出（需含 ufp、errors、function_points）
    """
    effort = _input(effort_calculate, "effort_calculate")
    ufp_data = _input(ufp_calculate, "ufp_calculate")
    gsc_data = _input(gsc_assessment, "gsc_assessment")
    complexity_data = _input(complexity_evaluate, "complexity_evaluate") if complexity_evaluate is not None else None

    # 公共数据
    fps = (ufp_data or {}).get("function_points") or (complexity_data or {}).get("function_points") or []
    n_fp = len(fps) if fps else (len((complexity_data or {}).get("function_points") or []))
    if not n_fp and isinstance(ufp_data, dict):
        n_fp = len(ufp_data.get("function_points") or [])
    summary = (ufp_data or {}).get("summary") or {}
    by_type = summary.get("by_type") or {}
    total_count = summary.get("total_count") or n_fp
    type_dist_str = "、".join("%s:%s 个" % (t, by_type[t].get("count", 0)) for t in sorted(by_type.keys())) if by_type else "—"
    ufp = None
    errors_count = 0
    if isinstance(complexity_data, dict):
        ufp = complexity_data.get("ufp")
        errors_count = len(complexity_data.get("errors") or [])
    if ufp is None and isinstance(ufp_data, dict):
        ufp = ufp_data.get("ufp") or summary.get("ufp")
    tcf = (effort or {}).get("tcf") or (gsc_data or {}).get("tcf")
    total_score = (gsc_data or {}).get("total_score")
    scores = (gsc_data or {}).get("scores") or {}
    afp = (effort or {}).get("afp")
    man_days = (effort or {}).get("effort_man_days")
    man_months = (effort or {}).get("effort_man_months")
    rate = (effort or {}).get("productivity_rate")

    lines = ["## 功能点分析报告", ""]

    # ========== 一、所提取的功能点分析结果数据（必须） ==========
    lines.append("### 一、所提取的功能点分析结果")
    lines.append("")
    lines.append("共识别 **%s** 个功能点，明细如下。" % (n_fp or total_count))
    lines.append("")
    if fps:
        lines.append("| 序号 | 名称 | 类型 | 复杂度 | 权重 |")
        lines.append("|------|------|------|--------|------|")
        for i, fp in enumerate(fps[:50], 1):
            name = (fp.get("name") or "")[:32]
            typ = fp.get("type") or "—"
            comp = fp.get("complexity") or "—"
            w = fp.get("weight") or "—"
            lines.append("| %d | %s | %s | %s | %s |" % (i, name, typ, comp, w))
        if len(fps) > 50:
            lines.append("| ... | （共 %d 项，仅展示前 50 项） | | | |" % len(fps))
        # 1.2 functions 完整数据（含 DET/RET/FTR、说明等）
        lines.append("")
        lines.append("#### 1.2 功能点完整数据（functions）")
        lines.append("")
        _append_functions_section(lines, fps)
    else:
        lines.append("暂无功能点明细。请确认上游已传入 UFP 计算或复杂度评估节点输出的 `function_points`。")
    lines.append("")

    # ========== 二、各环节产生的分析数据（必须） ==========
    lines.append("### 二、各环节产生的分析数据")
    lines.append("")

    lines.append("#### 2.1 功能点解析环节")
    lines.append("| 项目 | 结果 |")
    lines.append("|------|------|")
    lines.append("| 识别功能点数量 | %s |" % (n_fp or total_count))
    lines.append("")

    lines.append("#### 2.2 复杂度评估环节")
    lines.append("| 项目 | 结果 |")
    lines.append("|------|------|")
    lines.append("| 未调整功能点（UFP） | %s |" % _v(ufp))
    lines.append("| 评估异常条数 | %s |" % errors_count)
    lines.append("")

    lines.append("#### 2.3 UFP 计算环节")
    lines.append("| 项目 | 结果 |")
    lines.append("|------|------|")
    lines.append("| 功能点总数 | %s |" % total_count)
    lines.append("| UFP 合计 | %s |" % _v(ufp))
    if by_type:
        lines.append("| 类型分布 | %s |" % type_dist_str)
    lines.append("")

    lines.append("#### 2.4 GSC 评估环节")
    lines.append("| 项目 | 结果 |")
    lines.append("|------|------|")
    lines.append("| 14 项 GSC 总分 | %s |" % _v(total_score))
    lines.append("| 技术复杂度调整因子（TCF） | %s |" % _v(tcf))
    if scores:
        lines.append("| 14 项得分明细 | %s |" % "、".join("%s=%s" % (k, scores[k]) for k in sorted(scores.keys())))
    lines.append("")

    lines.append("#### 2.5 工作量计算环节（输入与中间结果）")
    lines.append("| 项目 | 结果 |")
    lines.append("|------|------|")
    lines.append("| 调整后功能点（AFP） | %s |" % _v(afp))
    lines.append("| 生产定额（FP/人日） | %s |" % _v(rate))
    lines.append("")

    # ========== 三、最终结果数据（必须） ==========
    lines.append("### 三、最终结果数据")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|------|------|")
    lines.append("| 未调整功能点（UFP） | %s |" % _v(ufp))
    lines.append("| 技术复杂度调整因子（TCF） | %s |" % _v(tcf))
    lines.append("| 调整后功能点（AFP） | %s |" % _v(afp))
    lines.append("| 生产定额 | %s FP/人日 |" % _v(rate))
    lines.append("| **预估工作量（人日）** | **%s** |" % _v(man_days))
    lines.append("| **预估工作量（人月）** | **%s** |" % _v(man_months))
    lines.append("")
    lines.append("**结论**：本次分析共 **%s** 个功能点，UFP=%s，AFP=%s，预估工作量 **%s 人日**（**%s 人月**）。" % (
        (n_fp or total_count), _v(ufp), _v(afp), _v(man_days), _v(man_months)))
    lines.append("")

    # 附录：结构化数据汇总说明
    lines.append("### 附录：结构化数据汇总")
    lines.append("")
    lines.append("用于渲染本报告的全部数据已输出为结构化 JSON，请使用节点输出中的 **report_data** 字段（包含 functions、各环节数据、最终结果）。")
    lines.append("")

    # 构建「包含渲染本报告所需全部数据」的结构化 JSON
    report_data = _build_report_data(
        fps=fps,
        n_fp=n_fp,
        total_count=total_count,
        ufp=ufp,
        errors_count=errors_count,
        by_type=by_type,
        total_score=total_score,
        tcf=tcf,
        scores=scores,
        afp=afp,
        rate=rate,
        man_days=man_days,
        man_months=man_months,
        summary=summary,
        ufp_data=ufp_data,
        effort=effort,
        gsc_data=gsc_data,
        complexity_data=complexity_data,
    )

    report_text = "\n".join(lines)

    # 各环节汇总数据（API 结构，供图表/表格/Excel 等展现形式复用）
    summary_data = _build_summary_data(
        n_fp=n_fp,
        total_count=total_count,
        ufp=ufp,
        errors_count=errors_count,
        by_type=by_type,
        total_score=total_score,
        tcf=tcf,
        scores=scores,
        afp=afp,
        rate=rate,
        man_days=man_days,
        man_months=man_months,
        fps=fps,
    )

    status_message = "[报告生成] 已完成。报告已包含各关键节点结果（UFP=%s，TCF=%s，AFP=%s，预估 %s 人日）。" % (
        _v(ufp), _v(tcf), _v(afp), _v(man_days)
    )
    process_state = {
        "step_name": "报告生成",
        "status": "done",
        "summary": summary_data.get("overview", {}),
    }
    report_text = "\n".join(lines)

    # 节点输出：report_text 供直接展示；report_data 供其他需要渲染报告的使用者二次渲染
    return {
        "report_text": report_text,
        "report_data": report_data,
        "summary_data": summary_data,
        "status_message": status_message,
        "process_state": process_state,
    }


def _append_functions_section(lines, fps):
    """在报告中追加 functions 完整数据：扩展表（含 DET/RET/FTR/说明）+ 可选 JSON。"""
    # 扩展表：序号、名称、类型、复杂度、权重、DET、RET、FTR、说明
    has_det_ret_ftr = any(
        fp.get("det") is not None or fp.get("ret") is not None or fp.get("ftr") is not None
        for fp in fps[:50] if isinstance(fp, dict)
    )
    if has_det_ret_ftr:
        lines.append("| 序号 | 名称 | 类型 | 复杂度 | 权重 | DET | RET | FTR | 说明 |")
        lines.append("|------|------|------|--------|------|-----|-----|-----|------|")
        for i, fp in enumerate(fps[:50], 1):
            name = (fp.get("name") or "")[:24]
            typ = fp.get("type") or "—"
            comp = fp.get("complexity") or "—"
            w = fp.get("weight") or "—"
            det = fp.get("det") if fp.get("det") is not None else "—"
            ret = fp.get("ret") if fp.get("ret") is not None else "—"
            ftr = fp.get("ftr") if fp.get("ftr") is not None else "—"
            reason = (fp.get("reason") or fp.get("description") or "")[:16]
            lines.append("| %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (i, name, typ, comp, w, det, ret, ftr, reason))
        if len(fps) > 50:
            lines.append("| ... | （共 %d 项，仅展示前 50 项） | | | | | | | |" % len(fps))
    else:
        lines.append("（当前功能点数据无 DET/RET/FTR 字段，仅见上表。完整 JSON 见节点输出 **report_data.functions**。）")
    lines.append("")


def _build_report_data(
    fps,
    n_fp,
    total_count,
    ufp,
    errors_count,
    by_type,
    total_score,
    tcf,
    scores,
    afp,
    rate,
    man_days,
    man_months,
    summary,
    ufp_data,
    effort,
    gsc_data,
    complexity_data,
) -> dict:
    """
    构建包含渲染本报告所需全部数据的 JSON 结构。
    下游可直接用 report_data 再次渲染报告或做图表/导出。
    """
    # functions：完整列表，保留每项全部 key（便于展示与二次渲染）
    functions = []
    if isinstance(fps, list):
        for fp in fps:
            if isinstance(fp, dict):
                functions.append(dict(fp))

    by_type_serial = {}
    if isinstance(by_type, dict):
        for t, v in by_type.items():
            if isinstance(v, dict):
                by_type_serial[t] = {"count": v.get("count"), "weight_sum": v.get("weight_sum")}
            else:
                by_type_serial[t] = {"count": v, "weight_sum": None}

    return {
        "functions": functions,
        "extracted_function_points": {
            "count": n_fp or total_count,
            "list": functions,
        },
        "stages": {
            "fp_parse": {"function_point_count": n_fp or total_count},
            "complexity_evaluate": {"ufp": ufp, "error_count": errors_count},
            "ufp_calculate": {
                "total_count": total_count,
                "ufp": ufp,
                "summary": dict(summary) if isinstance(summary, dict) else {},
                "by_type": by_type_serial,
            },
            "gsc_assessment": {
                "total_score": total_score,
                "tcf": tcf,
                "scores": dict(scores) if isinstance(scores, dict) else {},
            },
            "effort_calculate": {
                "afp": afp,
                "productivity_rate": rate,
                "effort_man_days": man_days,
                "effort_man_months": man_months,
            },
        },
        "final_result": {
            "ufp": ufp,
            "tcf": tcf,
            "afp": afp,
            "productivity_rate": rate,
            "effort_man_days": man_days,
            "effort_man_months": man_months,
        },
    }


def _build_summary_data(
    n_fp,
    total_count,
    ufp,
    errors_count,
    by_type,
    total_score,
    tcf,
    scores,
    afp,
    rate,
    man_days,
    man_months,
    fps,
) -> dict:
    """构建各环节汇总的 API 数据结构，便于其他展现形式（图表/表格/Excel/API）直接使用。"""
    # 类型分布：仅保留 count/weight_sum，便于前端画图
    by_type_api = {}
    if isinstance(by_type, dict):
        for t, v in by_type.items():
            if isinstance(v, dict):
                by_type_api[t] = {"count": v.get("count"), "weight_sum": v.get("weight_sum")}
            else:
                by_type_api[t] = {"count": v, "weight_sum": None}

    # GSC 得分：保持 key 一致，便于展示
    scores_api = dict(scores) if isinstance(scores, dict) else {}

    # 功能点清单摘要：仅输出用于表格展示的字段，限制条数
    function_points_list = []
    if isinstance(fps, list):
        for fp in fps[:100]:
            if isinstance(fp, dict):
                function_points_list.append({
                    "name": fp.get("name"),
                    "type": fp.get("type"),
                    "complexity": fp.get("complexity"),
                    "weight": fp.get("weight"),
                })

    # 与报告三条逻辑一致：1 提取的功能点 2 各环节分析数据 3 最终结果数据
    final_result = {
        "ufp": ufp,
        "tcf": tcf,
        "afp": afp,
        "productivity_rate": rate,
        "effort_man_days": man_days,
        "effort_man_months": man_months,
    }
    stages = {
        "fp_parse": {"function_point_count": n_fp},
        "complexity_evaluate": {"ufp": ufp, "error_count": errors_count},
        "ufp_calculate": {"total_count": total_count, "ufp": ufp, "by_type": by_type_api},
        "gsc_assessment": {"total_score": total_score, "tcf": tcf, "scores": scores_api},
        "effort_calculate": {"afp": afp, "productivity_rate": rate, "effort_man_days": man_days, "effort_man_months": man_months},
    }
    return {
        "extracted_function_points": {
            "count": n_fp or total_count,
            "list": function_points_list,
        },
        "stages": stages,
        "final_result": final_result,
        "overview": final_result,
        "function_points": function_points_list,
    }


def _input(obj, key):
    """
    统一入参格式：若传入的是节点整包输出（含 key 的 dict），则取出 key 对应对象；
    若传入的已是该 key 的内层对象，则原样返回。
    """
    if obj is None:
        return None
    if isinstance(obj, dict) and key in obj:
        v = obj[key]
        return v if isinstance(v, dict) else obj
    return obj if isinstance(obj, dict) else None


def _v(x):
    """格式化为展示用字符串"""
    if x is None:
        return "—"
    return str(x)
