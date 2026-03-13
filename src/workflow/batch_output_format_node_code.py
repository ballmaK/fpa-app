"""
Dify「批量输出格式化」节点内嵌代码（无 src 依赖）
支持两种 arg1 格式：
1) { "arg1": [ { "name", "description", "type": "交易功能"|"数据功能", "fields": [...] }, ... ] }
   → 按规则推断 fp_type、det、ret、ftr，输出 { "output": [ ... ] } 供复杂度评估消费。
2) 原格式：LLM 输出的 { "text": "[ {...} ]" } 或已是带 fp_type/det/ret/ftr 的数组 → 透传或解析后输出。
输出变量：iteration_output（object），即 { "output": [ item1, item2, ... ] }
"""


def main(arg1, arg2=None) -> dict:
    """
    若 arg1 为 { "arg1": [ { name, description, type, fields }, ... ] }，则转换为 fp_type/det/ret/ftr；
    否则按原逻辑解析 LLM 的 JSON 数组或 text。
    """
    import json
    import re

    raw = arg1

    # ---------- 格式 1：直接数组 或 { "arg1": [ ... ] } 或 { "functions": [ ... ] } ----------
    arr = None
    if isinstance(raw, list):
        arr = raw
    elif isinstance(raw, dict):
        for key in ("arg1", "functions"):
            if key in raw and isinstance(raw[key], list):
                arr = raw[key]
                break
    if arr is not None:
        if not arr:
            return {"iteration_output": {"output": []}}
        first = arr[0] if isinstance(arr[0], dict) else {}
        # 是否为 name/type/fields 格式（需转换）
        if (first.get("name") is not None or first.get("type") is not None or "fields" in first) and \
           not first.get("fp_type") and not first.get("function_type"):
            items = _convert_name_type_fields_to_fp(arr)
            return {"iteration_output": {"output": items}}
        # 已是 fp 格式，直接包装
        items = [x for x in arr if isinstance(x, dict) and (x.get("function_type") or x.get("fp_type"))]
        return {"iteration_output": {"output": items}}

    # ---------- 格式 2：LLM 输出 { "text": "..." } 或 字符串 ----------
    if isinstance(raw, dict) and "text" in raw:
        raw = raw["text"]
    if not isinstance(raw, str):
        if isinstance(raw, list):
            items = [x for x in raw if isinstance(x, dict) and (x.get("function_type") or x.get("fp_type"))]
            return {"iteration_output": {"output": items}}
        return {"iteration_output": {"output": []}}

    raw = raw.strip()
    parsed = None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        pass
    if not parsed and "```" in raw:
        for block in re.findall(r"```(?:json)?\s*([\s\S]*?)```", raw):
            try:
                parsed = json.loads(block.strip())
                break
            except json.JSONDecodeError:
                continue
    if isinstance(parsed, list):
        items = [x for x in parsed if isinstance(x, dict) and (x.get("function_type") or x.get("fp_type"))]
    elif isinstance(parsed, dict) and "output" in parsed and isinstance(parsed["output"], list):
        items = parsed["output"]
    else:
        items = []

    return {"iteration_output": {"output": items}}


def _convert_name_type_fields_to_fp(arr):
    """将 [ { name, description, type, fields }, ... ] 转为 [ { fp_type, det, ret, ftr, reason }, ... ]"""
    result = []
    for x in arr:
        if not isinstance(x, dict):
            continue
        name = (x.get("name") or "").strip()
        desc = (x.get("description") or "").strip()
        typ = (x.get("type") or "").strip()
        fields = x.get("fields")
        if not isinstance(fields, list):
            fields = []
        det = max(1, len(fields))
        reason = desc or name or ""

        if "数据功能" in typ or "数据" in typ:
            # 数据功能：ILF/EIF，查看/查询类多为 EIF
            fp_type = "EIF" if any(k in (name + desc) for k in ("查看", "查询", "详情", "读取")) else "ILF"
            result.append({
                "fp_type": fp_type,
                "function_type": fp_type,
                "det": det,
                "ret": 1,
                "ftr": None,
                "reason": reason,
            })
        else:
            # 交易功能：EI/EO/EQ
            n = (name + desc).lower()
            if any(k in name + desc for k in ("添加", "创建", "录入", "修改", "编辑", "删除", "重置", "启用", "禁用", "设置")):
                fp_type = "EI"
            elif any(k in name + desc for k in ("导出", "报表", "统计", "汇总")):
                fp_type = "EO"
            else:
                fp_type = "EQ"
            result.append({
                "fp_type": fp_type,
                "function_type": fp_type,
                "det": det,
                "ret": None,
                "ftr": 1,
                "reason": reason,
            })
    return result
