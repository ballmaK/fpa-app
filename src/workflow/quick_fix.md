# 快速修复：JSON字符串解析

## 问题1：LLM节点输出JSON字符串包裹在text字段中

LLM节点输出格式：
```json
{
  "text": "{\"functions\": [...]}"
}
```

需要解析 `text` 字段中的JSON字符串。

## 问题2：迭代节点输出JSON字符串数组

迭代节点输出格式：
```json
{
  "output": [
    "{\"type\": \"EI\", \"reason\": \"...\"}",
    "```json\n{\"type\": \"EI\", \"reason\": \"...\"}\n```",
    "{\"type\": \"EQ\", \"reason\": \"...\"}"
  ]
}
```

需要解析数组中的每个JSON字符串（有些还被代码块包裹）。

## 解决方案

### 方法1：添加JSON解析代码节点（推荐）

**节点配置**：
- 节点类型：代码节点
- 节点名称：JSON解析
- 节点ID：`json_parse`

**代码**（Dify格式）：
```python
def main(text_content: str) -> dict:
    import json
    result = json.loads(text_content)
    return result  # 直接返回解析后的对象
```

**后续引用**：
- 使用 `{{#json_parse.functions#}}` 而不是 `{{#requirement_parse.functions#}}`

### 方法2：在后续代码节点中直接解析

如果不想添加额外节点，可以在使用该输出的代码节点中解析：

```python
import json

# 获取text字段并解析
text_content = "{{#requirement_parse.text#}}"
functions_data = json.loads(text_content)

# 使用functions_data
functions = functions_data.get('functions', [])
```

## 通用JSON解析函数

如果需要处理多种情况，使用这个函数：

```python
import json

def parse_json_output(llm_output):
    """
    解析LLM输出，支持多种格式：
    1. 直接的JSON对象
    2. text字段中的JSON字符串
    3. 转义的JSON字符串
    """
    # 如果是字典且包含text字段
    if isinstance(llm_output, dict) and 'text' in llm_output:
        text_content = llm_output['text']
    elif isinstance(llm_output, str):
        text_content = llm_output
    else:
        return llm_output
    
    # 解析JSON字符串
    try:
        return json.loads(text_content)
    except json.JSONDecodeError:
        # 处理转义字符
        text_content = text_content.replace('\\n', '\n').replace('\\"', '"')
        return json.loads(text_content)

# 使用
llm_output = "{{#requirement_parse#}}"
result = parse_json_output(llm_output)
output = result
```

## 验证

运行JSON解析节点后，检查输出：
- ✅ 正确：`{"functions": [...]}`
- ❌ 错误：`{"text": "..."}`

---

## 快速修复：迭代节点输出解析

### 问题
迭代节点输出JSON字符串数组，每个元素可能是：
- 纯JSON字符串：`"{\"type\": \"EI\", \"reason\": \"...\"}"`
- 代码块包裹：`"```json\n{...}\n```"`

### 解决方案

**添加迭代结果解析代码节点**：

```python
def main(iteration_output) -> dict:
    import json
    import re
    
    def extract_and_parse_json(text):
        """从文本中提取并解析JSON，处理不完整JSON和代码块"""
        if not text:
            return None
        
        text = text.strip()
        
        # 提取```json代码块
        json_block_match = re.search(r'```json\s*(\{[\s\S]*?)\s*```', text, re.IGNORECASE | re.DOTALL)
        if json_block_match:
            json_str = json_block_match.group(1).strip()
        else:
            # 查找第一个{开始的内容
            first_brace = text.find('{')
            if first_brace != -1:
                json_str = text[first_brace:]
            else:
                return None
        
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
            # 提取type和reason字段作为备选方案
            type_match = re.search(r'"type"\s*:\s*"([^"]+)"', json_str)
            reason_match = re.search(r'"reason"\s*:\s*"([^"]*)"', json_str)
            
            if type_match:
                result = {"type": type_match.group(1)}
                if reason_match:
                    result["reason"] = reason_match.group(1)
                return result
            
            return None
    
    # 处理输入
    if isinstance(iteration_output, str):
        try:
            iteration_output = json.loads(iteration_output)
        except:
            pass
    
    if isinstance(iteration_output, dict) and 'output' in iteration_output:
        iteration_output = iteration_output['output']
    
    if not isinstance(iteration_output, list):
        iteration_output = [iteration_output]
    
    # 解析每个JSON字符串
    parsed_results = []
    for idx, item in enumerate(iteration_output):
        if isinstance(item, str):
            parsed_item = extract_and_parse_json(item)
            if parsed_item:
                parsed_results.append(parsed_item)
            else:
                parsed_results.append({
                    "error": "无法解析JSON",
                    "raw": item[:200],
                    "index": idx
                })
        elif isinstance(item, dict):
            if 'text' in item:
                parsed_item = extract_and_parse_json(item['text'])
                if parsed_item:
                    parsed_results.append(parsed_item)
                else:
                    parsed_results.append({
                        "error": "无法解析text字段",
                        "raw": str(item)[:200],
                        "index": idx
                    })
            else:
                parsed_results.append(item)
    
    return {
        "parsed_results": parsed_results,  # 主要输出参数
        "function_points": parsed_results,  # 兼容性输出
        "count": len(parsed_results),
        "success_count": len([r for r in parsed_results if "error" not in r])
    }
```

**后续引用**：
- `{{#iteration_parse.function_points#}}` - 获取所有解析后的功能点
- `{{#iteration_parse.function_points[0].type#}}` - 获取第一个功能点的类型
- `{{#iteration_parse.count#}}` - 获取功能点数量

### 验证

运行迭代结果解析节点后，检查输出：
- ✅ 正确：`{"function_points": [{"type": "EI", "reason": "..."}, ...], "count": 6}`
- ❌ 错误：`{"output": ["{...}", "..."]}`
