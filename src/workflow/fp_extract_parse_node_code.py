"""
Dify「功能点参数提取」代码节点（替代原 LLM 参数提取）
从上游 LLM 输出中解析 JSON（支持整段 JSON、```json 代码块、或首个 { ... }），
输出结构化结果供下游「批量输出格式化」或「复杂度评估」使用。

输入变量：arg1 = LLM 节点的输出（通常为 { "text": "..." } 或直接字符串）
输出变量：output（object/list），解析得到的 JSON
"""


def main(arg1, arg2=None) -> dict:
    """
    从 LLM 输出文本中提取 JSON 并返回。
    支持：纯 JSON 字符串、```json ... ``` 代码块、或文本中首个 { ... } 对象/数组。
    """
    import json
    import re

    raw = arg1
    if isinstance(raw, dict) and "text" in raw:
        raw = raw["text"]
    if not isinstance(raw, str):
        if isinstance(raw, (list, dict)):
            return {"output": raw}
        return {"output": None}

    llm_output = raw.strip()
    # 去掉 <think>...</think> 块，只保留后面的 JSON 部分
    llm_output = re.sub(r"<think>[\s\S]*?</think>", "", llm_output, flags=re.IGNORECASE | re.DOTALL)
    llm_output = llm_output.strip()
    result = None

    # 1) 尝试直接解析整段
    try:
        result = json.loads(llm_output)
    except json.JSONDecodeError:
        pass

    # 2) 尝试提取 ```json ... ``` 代码块
    if result is None and "```" in llm_output:
        block = re.search(r"```json\s*([\s\S]*?)\s*```", llm_output, re.IGNORECASE)
        if block:
            try:
                result = json.loads(block.group(1).strip())
            except json.JSONDecodeError:
                pass
        if result is None:
            block = re.search(r"```\s*([\s\S]*?)\s*```", llm_output)
            if block:
                try:
                    result = json.loads(block.group(1).strip())
                except json.JSONDecodeError:
                    pass

    # 3) 尝试提取首个 { ... } 或 [ ... ]
    if result is None:
        for pattern in [r"\{[\s\S]*\}", r"\[[\s\S]*\]"]:
            match = re.search(pattern, llm_output)
            if match:
                try:
                    result = json.loads(match.group(0))
                    break
                except json.JSONDecodeError:
                    # 可能匹配到外层括号，尝试从内层找平衡括号
                    continue

    if result is None:
        return {"output": None}

    # 若根对象是 { "functions": [ ... ] }，直接输出数组，便于下游使用
    if isinstance(result, dict) and "functions" in result and isinstance(result["functions"], list):
        return {"output": result["functions"]}
    return {"output": result}
