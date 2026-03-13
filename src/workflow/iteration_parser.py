"""
迭代结果解析工具
用于解析Dify迭代节点输出的JSON字符串数组
"""

import json
import re
from typing import List, Dict, Any, Union


def parse_iteration_output(iteration_output: Union[List, str]) -> Dict[str, Any]:
    """
    解析迭代节点的输出
    
    处理以下情况：
    1. 数组中的JSON字符串
    2. 被```json代码块包裹的JSON字符串
    3. 纯JSON字符串
    4. 已经是字典的对象
    
    Args:
        iteration_output: 迭代节点的输出（可能是数组或字符串）
        
    Returns:
        解析后的结果字典，包含function_points数组和count
    """
    # 如果输入是字符串，尝试解析为数组
    if isinstance(iteration_output, str):
        try:
            iteration_output = json.loads(iteration_output)
        except json.JSONDecodeError:
            # 如果不是JSON字符串，尝试作为单个项处理
            iteration_output = [iteration_output]
    
    # 确保是列表
    if not isinstance(iteration_output, list):
        iteration_output = [iteration_output]
    
    parsed_results = []
    
    for item in iteration_output:
        if isinstance(item, str):
            # 处理字符串格式的JSON
            parsed_item = parse_json_string(item)
            parsed_results.append(parsed_item)
        elif isinstance(item, dict):
            # 如果已经是字典，检查是否有text字段需要解析
            if 'text' in item:
                parsed_item = parse_json_string(item['text'])
                parsed_results.append(parsed_item)
            else:
                # 直接使用字典
                parsed_results.append(item)
        else:
            # 其他类型，尝试转换为字符串再解析
            parsed_item = parse_json_string(str(item))
            parsed_results.append(parsed_item)
    
    return {
        "function_points": parsed_results,
        "count": len(parsed_results)
    }


def parse_json_string(json_str: str) -> Dict[str, Any]:
    """
    从字符串中解析JSON，处理不完整JSON和代码块
    
    Args:
        json_str: 可能包含JSON的字符串
        
    Returns:
        解析后的JSON对象
        
    Raises:
        ValueError: 如果无法解析
    """
    if not json_str:
        raise ValueError("输入字符串为空")
    
    json_str = json_str.strip()
    
    # 尝试1：直接解析
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    
    # 尝试2：提取```json代码块
    json_block_match = re.search(r'```json\s*(\{[\s\S]*?)\s*```', json_str, re.IGNORECASE | re.DOTALL)
    if json_block_match:
        json_str = json_block_match.group(1).strip()
    else:
        # 尝试3：提取```代码块（没有json标记）
        code_block_match = re.search(r'```[a-z]*\s*(\{[\s\S]*?)\s*```', json_str, re.IGNORECASE | re.DOTALL)
        if code_block_match:
            json_str = code_block_match.group(1).strip()
        else:
            # 尝试4：查找第一个{开始的内容
            first_brace = json_str.find('{')
            if first_brace != -1:
                json_str = json_str[first_brace:]
            else:
                raise ValueError(f"未找到JSON对象。字符串前200字符：{json_str[:200]}")
    
    # 找到完整的JSON对象（匹配大括号）
    brace_count = 0
    json_end = -1
    for i, char in enumerate(json_str):
        if char == '{':
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0:
                json_end = i + 1
                break
    
    if json_end > 0:
        json_str = json_str[:json_end]
    else:
        # 修复缺失的右括号
        open_braces = json_str.count('{')
        close_braces = json_str.count('}')
        missing_braces = open_braces - close_braces
        if missing_braces > 0:
            json_str += '}' * missing_braces
    
    # 清理JSON字符串
    json_str = re.sub(r'\s+', ' ', json_str)
    json_str = json_str.replace('{ ', '{').replace(' }', '}')
    
    # 尝试解析
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        # 最后尝试：提取type和reason字段
        type_match = re.search(r'"type"\s*:\s*"([^"]+)"', json_str)
        reason_match = re.search(r'"reason"\s*:\s*"([^"]*)"', json_str)
        
        if type_match:
            result = {"type": type_match.group(1)}
            if reason_match:
                result["reason"] = reason_match.group(1)
            return result
        
        raise ValueError(f"无法从字符串中解析JSON。字符串前200字符：{json_str[:200]}")


# Dify代码节点使用示例
if __name__ == "__main__":
    # 示例：处理迭代节点的输出
    sample_output = {
        "output": [
            "{\"type\": \"EI\", \"reason\": \"...\"}",
            "```json\n{\"type\": \"EI\", \"reason\": \"...\"}\n```",
            "{\"type\": \"EQ\", \"reason\": \"...\"}"
        ]
    }
    
    try:
        result = parse_iteration_output(sample_output.get('output', []))
        print("解析成功：")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"解析失败：{e}")
