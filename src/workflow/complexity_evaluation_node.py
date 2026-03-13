"""
复杂度评估节点处理
接收迭代部分（功能点解析结果处理）输出的 JSON，解析后执行 IFPUG 复杂度评估并计算 UFP。
供 Dify 工作流中「复杂度评估」代码节点调用。
"""

import json
from typing import Any, Dict, List, Union

from ..models.fpa_models import (
    FunctionPoint,
    FunctionPointType,
)
from ..fpa_core.complexity import ComplexityEvaluator
from ..fpa_core.function_point import FunctionPointCalculator


# 迭代输出格式：{ "output": [ [ item, ... ], [ item ], [], ... ] }
# 每个 item 可能含 function_type 或 fp_type，以及 det, ret, ftr, reason


def _normalize_fp_type(raw: str) -> str:
    """规范化功能点类型字符串（大写、去空格）。"""
    if not raw:
        raise ValueError("功能点类型为空")
    return str(raw).strip().upper()


def _extract_type_and_params(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    从迭代输出的一项中提取并统一字段名。
    支持 function_type / fp_type，统一为 type；保证 det, ret, ftr 为合法值。
    """
    fp_type_raw = item.get("function_type") or item.get("fp_type")
    if not fp_type_raw:
        raise ValueError(f"缺少功能点类型（function_type/fp_type）：{item}")

    fp_type = _normalize_fp_type(fp_type_raw)
    if fp_type not in ("ILF", "EIF", "EI", "EO", "EQ"):
        raise ValueError(f"未知功能点类型: {fp_type}")

    det = item.get("det")
    if det is None:
        raise ValueError(f"缺少 det：{item}")
    try:
        det = int(det)
    except (TypeError, ValueError):
        raise ValueError(f"det 必须为整数：{item.get('det')}")
    if det < 1:
        raise ValueError(f"det 必须 >= 1：{det}")

    ret = item.get("ret")
    ftr = item.get("ftr")

    # 交易功能：ret 在 IFPUG 中不适用，模型里为 Optional；传 0 会触发 ret 的 ge=1，故用 None
    if fp_type in ("EI", "EO", "EQ"):
        ret = None
        if ftr is None:
            ftr = 0
        ftr = max(0, int(ftr))
    else:
        # 数据功能 ILF/EIF：需要 ret，ftr 不适用
        ftr = None
        if ret is None:
            ret = 1
        ret = max(1, int(ret))

    reason = item.get("reason") or ""
    return {
        "type": fp_type,
        "det": det,
        "ret": ret,
        "ftr": ftr,
        "reason": reason,
    }


def _flatten_output(output: Union[List, Dict]) -> List[Dict[str, Any]]:
    """
    将迭代输出扁平化为功能点项列表。
    支持格式：
    - { "output": [ [ item, ... ], [ item ], [], ... ] }
    - 或直接 [ [ item, ... ], ... ]
    - 或直接 [ item, item, ... ]
    """
    if isinstance(output, dict) and "output" in output:
        output = output["output"]
    if not isinstance(output, list):
        return []

    items = []
    for elem in output:
        if isinstance(elem, list):
            for sub in elem:
                if isinstance(sub, dict) and (sub.get("function_type") or sub.get("fp_type")):
                    items.append(sub)
        elif isinstance(elem, dict) and (elem.get("function_type") or elem.get("fp_type")):
            items.append(elem)
    return items


def _item_to_function_point(item: Dict[str, Any], index: int) -> FunctionPoint:
    """将规范化后的一项转为 FunctionPoint（name/description 用 reason 补全）。"""
    params = _extract_type_and_params(item)
    fp_type = FunctionPointType(params["type"])
    name = f"FP_{index + 1}_{params['type']}"
    description = (params.get("reason") or "").strip() or name

    # 构造模型所需字段；交易功能不传 ret，数据功能不传 ftr
    kwargs = {
        "type": fp_type,
        "name": name,
        "description": description[:500],
        "det": params["det"],
    }
    if params["ret"] is not None:
        kwargs["ret"] = params["ret"]
    if params["ftr"] is not None:
        kwargs["ftr"] = params["ftr"]

    return FunctionPoint(**kwargs)


def process_complexity_evaluation(iteration_output: Union[Dict, List, str]) -> Dict[str, Any]:
    """
    复杂度评估节点入口：解析迭代输出，评估每个功能点复杂度并计算 UFP。

    Args:
        iteration_output: 迭代部分输出。可为：
            - 字典 { "output": [ [ {...}, ... ], ... ] }
            - 已解析的列表（同上 output 结构或扁平列表）
            - JSON 字符串

    Returns:
        {
            "function_points": [ {"type", "name", "description", "det", "ret", "ftr", "complexity", "weight", "reason"}, ... ],
            "ufp": float,
            "errors": [ str ]  // 解析/评估过程中跳过的错误信息，不中断整体
        }
    """
    errors = []

    # 反序列化
    if isinstance(iteration_output, str):
        try:
            iteration_output = json.loads(iteration_output)
        except json.JSONDecodeError as e:
            return {
                "function_points": [],
                "ufp": 0.0,
                "errors": [f"JSON 解析失败: {e}"],
            }

    raw_items = _flatten_output(iteration_output)
    if not raw_items:
        return {
            "function_points": [],
            "ufp": 0.0,
            "errors": ["未从迭代输出中解析到任何功能点项"],
        }

    evaluator = ComplexityEvaluator()
    calculator = FunctionPointCalculator()
    function_points: List[FunctionPoint] = []
    result_list: List[Dict[str, Any]] = []

    for i, item in enumerate(raw_items):
        try:
            fp = _item_to_function_point(item, i)
            calculator.evaluate_and_calculate_weight(fp)
            function_points.append(fp)
            result_list.append({
                "type": fp.type.value,
                "name": fp.name,
                "description": fp.description,
                "det": fp.det,
                "ret": fp.ret,
                "ftr": fp.ftr,
                "complexity": fp.complexity.value if fp.complexity else None,
                "weight": fp.weight,
                "reason": item.get("reason", ""),
            })
        except Exception as e:
            errors.append(f"第 {i + 1} 项解析/评估失败: {e}")

    ufp = calculator.calculate_ufp(function_points) if function_points else 0.0

    return {
        "function_points": result_list,
        "ufp": round(ufp, 2),
        "errors": errors,
    }
