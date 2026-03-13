"""
Dify「复杂度评估」节点内嵌代码（无 src 依赖，仅用标准库）
复制下方 main 函数整体到 Dify 代码节点中使用。

输入变量：arg1 绑定到 迭代/output，格式 { "output": [ [ {...}, ... ], ... ] }
输出变量：complexity_evaluate（object）
"""


def main(arg1, arg2=None) -> dict:
    """
    arg1: { "output": [ [ {...}, ... ], [ {...} ], [], ... ] }
    每项可有 function_type/fp_type、det、ret、ftr、reason。
    """
    import json

    # ---------- IFPUG 复杂度与加权（内联，不依赖 src）----------
    INF = float("inf")
    DATA_MATRIX = {
        (1, 1): {(1, 19): "LOW", (20, 50): "LOW", (51, INF): "MEDIUM"},
        (2, 5): {(1, 19): "LOW", (20, 50): "MEDIUM", (51, INF): "HIGH"},
        (6, INF): {(1, 19): "MEDIUM", (20, 50): "HIGH", (51, INF): "HIGH"},
    }
    TRANS_MATRIX = {
        (0, 1): {(1, 15): "LOW", (16, 19): "LOW", (20, INF): "MEDIUM"},
        (2, 2): {(1, 15): "LOW", (16, 19): "MEDIUM", (20, INF): "HIGH"},
        (3, INF): {(1, 15): "MEDIUM", (16, 19): "HIGH", (20, INF): "HIGH"},
    }
    WEIGHT_TABLE = {
        "ILF": {"LOW": 7, "MEDIUM": 10, "HIGH": 15},
        "EIF": {"LOW": 5, "MEDIUM": 7, "HIGH": 10},
        "EI": {"LOW": 3, "MEDIUM": 4, "HIGH": 6},
        "EO": {"LOW": 4, "MEDIUM": 5, "HIGH": 7},
        "EQ": {"LOW": 3, "MEDIUM": 4, "HIGH": 6},
    }

    def eval_data_complexity(det, ret):
        ret_range = None
        for (s, e) in DATA_MATRIX.keys():
            if e == INF:
                if ret >= s:
                    ret_range = (s, e)
                    break
            elif s <= ret <= e:
                ret_range = (s, e)
                break
        if not ret_range:
            return "MEDIUM"
        m = DATA_MATRIX[ret_range]
        for (ds, de), c in m.items():
            if de == INF and det >= ds or (de != INF and ds <= det <= de):
                return c
        return "MEDIUM"

    def eval_trans_complexity(det, ftr):
        ftr_range = None
        for (s, e) in TRANS_MATRIX.keys():
            if e == INF:
                if ftr >= s:
                    ftr_range = (s, e)
                    break
            elif s <= ftr <= e:
                ftr_range = (s, e)
                break
        if not ftr_range:
            return "MEDIUM"
        m = TRANS_MATRIX[ftr_range]
        for (ds, de), c in m.items():
            if de == INF and det >= ds or (de != INF and ds <= det <= de):
                return c
        return "MEDIUM"

    def get_weight(fp_type, complexity):
        return WEIGHT_TABLE.get(fp_type, {}).get(complexity, 0)

    # ---------- 解析与扁平化 ----------
    def normalize_fp_type(raw):
        if not raw:
            raise ValueError("功能点类型为空")
        return str(raw).strip().upper()

    def flatten_output(data):
        if isinstance(data, dict) and "output" in data:
            data = data["output"]
        if not isinstance(data, list):
            return []
        items = []
        for elem in data:
            if isinstance(elem, list):
                for sub in elem:
                    if isinstance(sub, dict) and (sub.get("function_type") or sub.get("fp_type")):
                        items.append(sub)
            elif isinstance(elem, dict) and (elem.get("function_type") or elem.get("fp_type")):
                items.append(elem)
        return items

    def extract_params(item):
        fp_type_raw = item.get("function_type") or item.get("fp_type")
        if not fp_type_raw:
            raise ValueError("缺少功能点类型（function_type/fp_type）")
        fp_type = normalize_fp_type(fp_type_raw)
        if fp_type not in ("ILF", "EIF", "EI", "EO", "EQ"):
            raise ValueError("未知功能点类型: " + fp_type)
        det = item.get("det")
        if det is None:
            raise ValueError("缺少 det")
        det = int(det)
        if det < 1:
            raise ValueError("det 必须 >= 1")
        ret, ftr = item.get("ret"), item.get("ftr")
        if fp_type in ("EI", "EO", "EQ"):
            ret = None
            ftr = max(0, int(ftr) if ftr is not None else 0)
        else:
            ftr = None
            ret = max(1, int(ret) if ret is not None else 1)
        return {"type": fp_type, "det": det, "ret": ret, "ftr": ftr, "reason": item.get("reason") or ""}

    # arg1 为 { "output": [ [item], [item], [], ... ] }；若为字符串则先解析 JSON
    raw = arg1
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            return {"complexity_evaluate": {"function_points": [], "ufp": 0.0, "errors": ["JSON 解析失败"]}}

    raw_items = flatten_output(raw)
    if not raw_items:
        return {"complexity_evaluate": {"function_points": [], "ufp": 0.0, "errors": ["未解析到任何功能点项"]}}

    result_list = []
    errors = []
    ufp_sum = 0

    for i, item in enumerate(raw_items):
        try:
            params = extract_params(item)
            fp_type = params["type"]
            name = "FP_%d_%s" % (i + 1, fp_type)
            description = (params.get("reason") or "").strip() or name
            if len(description) > 500:
                description = description[:500]

            if fp_type in ("ILF", "EIF"):
                complexity = eval_data_complexity(params["det"], params["ret"])
            else:
                complexity = eval_trans_complexity(params["det"], params["ftr"])
            weight = get_weight(fp_type, complexity)
            ufp_sum += weight

            result_list.append({
                "type": fp_type,
                "name": name,
                "description": description,
                "det": params["det"],
                "ret": params["ret"],
                "ftr": params["ftr"],
                "complexity": complexity,
                "weight": weight,
                "reason": item.get("reason", ""),
            })
        except Exception as e:
            errors.append("第 %d 项失败: %s" % (i + 1, e))

    ufp = round(ufp_sum, 2)
    n = len(result_list)
    status_message = "[复杂度评估] 已完成。识别功能点 %d 个，当前 UFP = %s。" % (n, ufp)
    if errors:
        status_message += " 存在 %d 条解析/评估异常。" % len(errors)
    process_state = {
        "step_name": "复杂度评估",
        "status": "done",
        "summary": {"ufp": ufp, "function_point_count": n, "errors_count": len(errors)},
    }
    return {
        "complexity_evaluate": {
            "function_points": result_list,
            "ufp": ufp,
            "errors": errors,
        },
        "status_message": status_message,
        "process_state": process_state,
    }
