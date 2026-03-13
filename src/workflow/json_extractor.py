"""
JSON提取工具
用于从LLM输出中提取纯JSON内容
在Dify代码节点中使用
"""

import json
import re
from typing import Any, Dict, List


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    从文本中提取JSON内容
    
    处理以下情况：
    1. 纯JSON文本
    2. 被```json代码块包裹的JSON
    3. 包含解释性文字的文本中的JSON
    
    Args:
        text: 包含JSON的文本
        
    Returns:
        解析后的JSON对象
        
    Raises:
        ValueError: 如果无法提取有效的JSON
    """
    if not text:
        raise ValueError("输入文本为空")
    
    # 尝试1：直接解析整个文本
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
    
    # 尝试2：提取```json代码块中的内容
    json_block_pattern = r'```json\s*(\{[\s\S]*?\})\s*```'
    json_block_match = re.search(json_block_pattern, text, re.IGNORECASE)
    if json_block_match:
        try:
            return json.loads(json_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    # 尝试3：提取```代码块中的内容（可能是json但没有标记）
    code_block_pattern = r'```[a-z]*\s*(\{[\s\S]*?\})\s*```'
    code_block_match = re.search(code_block_pattern, text, re.IGNORECASE)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    # 尝试4：查找第一个完整的JSON对象（从{开始到}结束）
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    json_matches = re.findall(json_pattern, text, re.DOTALL)
    
    for match in json_matches:
        try:
            return json.loads(match.strip())
        except json.JSONDecodeError:
            continue
    
    # 尝试5：查找第一个{到最后一个}之间的内容
    first_brace = text.find('{')
    last_brace = text.rfind('}')
    
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        json_str = text[first_brace:last_brace + 1]
        try:
            return json.loads(json_str.strip())
        except json.JSONDecodeError:
            pass
    
    raise ValueError(f"无法从文本中提取有效的JSON。文本内容：{text[:200]}...")


def extract_functions_from_llm_output(llm_output: str) -> List[Dict[str, Any]]:
    """
    从LLM输出中提取功能列表
    
    Args:
        llm_output: LLM的输出文本（可能包含解释性文字）
        
    Returns:
        功能列表
    """
    # 如果是字典格式（Dify可能已经解析），直接提取
    if isinstance(llm_output, dict):
        if 'text' in llm_output:
            llm_output = llm_output['text']
        elif 'functions' in llm_output:
            return llm_output['functions']
    
    # 提取JSON
    json_obj = extract_json_from_text(str(llm_output))
    
    # 返回功能列表
    if 'functions' in json_obj:
        return json_obj['functions']
    elif isinstance(json_obj, list):
        return json_obj
    else:
        raise ValueError(f"JSON中未找到functions字段。JSON结构：{list(json_obj.keys())}")


# Dify代码节点使用示例
if __name__ == "__main__":
    # 示例：处理需求解析节点的输出
    sample_output = """为了更好地完成任务，我需要根据提供的需求文档内容进行分析...

```json
{
    "functions": [
        {
            "name": "用户注册",
            "description": "允许新用户创建账户",
            "type": "交易功能",
            "fields": ["用户名", "密码", "电子邮件"]
        }
    ]
}
```"""
    
    try:
        result = extract_functions_from_llm_output(sample_output)
        print("提取成功：")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"提取失败：{e}")
