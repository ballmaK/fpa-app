# Dify工作流故障排除指南

## 问题1：LLM节点输出JSON字符串包裹在text字段中

### 问题描述（最新情况）
LLM节点输出类似这样的内容：
```json
{
  "text": "{\n    \"functions\": [\n        {\n            \"name\": \"用户管理\",\n            \"description\": \"对系统中的用户进行增删改查操作\",\n            \"type\": \"数据功能\",\n            \"fields\": [\"用户名\", \"密码\", \"邮箱\", \"手机号\", \"用户角色\"]\n        }\n    ]\n}"
}
```

**这是好的进展！** LLM已经输出了纯JSON字符串，但需要解析 `text` 字段。

### 解决方案

**添加JSON解析代码节点**：

1. 在LLM节点后添加"代码"节点
2. 节点名称：JSON解析
3. 节点ID：`json_parse`
4. 代码内容：
```python
import json

# 获取text字段中的JSON字符串
text_content = "{{#requirement_parse.text#}}"

# 解析JSON字符串
result = json.loads(text_content)

# 输出解析后的对象
output = result
```

5. 后续节点使用 `{{#json_parse.functions#}}` 引用

**验证输出**：
- JSON解析节点输出应该是：`{"functions": [...]}`
- 可以直接访问 `{{#json_parse.functions#}}`

---

## 问题2：LLM节点输出包含解释性文字，而不是纯JSON

### 问题描述
LLM节点输出类似这样的内容：
```json
{
  "text": "为了更好地完成任务，我需要根据提供的需求文档内容进行分析...\n\n```json\n{\"functions\": [...]}\n```\n\n请注意，上述JSON是基于..."
}
```

而不是直接输出：
```json
{
  "functions": [...]
}
```

### 原因分析
1. Dify的LLM节点默认输出格式是文本，不是JSON
2. LLM模型在输出时添加了解释性文字
3. 提示词没有足够强调只输出JSON

### 解决方案

#### 方案1：配置Dify节点输出格式为JSON（推荐）

1. **在Dify界面中配置**：
   - 打开LLM节点设置
   - 找到"输出格式"或"Response Format"选项
   - 选择"JSON"格式
   - 如果支持，启用"结构化输出"或"JSON模式"

2. **使用更新的提示词**：
   - 使用 `dify_prompts.md` 中已优化的提示词
   - 提示词中明确要求："**重要：请只输出JSON格式，不要包含任何解释性文字、说明或代码块标记。**"

#### 方案2：添加JSON提取代码节点

如果方案1无效，在LLM节点后添加一个代码节点来提取JSON：

**节点配置**：
- 节点类型：代码节点
- 节点名称：JSON提取
- 节点ID：`json_extract`

**代码内容**：
```python
import json
import re

# 获取LLM输出
llm_output = "{{#requirement_parse.text#}}"

def extract_json(text):
    """
    从文本中提取JSON内容
    处理代码块包裹、解释性文字等情况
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
    
    # 尝试3：提取```代码块中的内容
    code_block_pattern = r'```[a-z]*\s*(\{[\s\S]*?\})\s*```'
    code_block_match = re.search(code_block_pattern, text, re.IGNORECASE)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    # 尝试4：查找第一个完整的JSON对象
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
    
    raise ValueError(f"无法从文本中提取有效的JSON。文本前200字符：{text[:200]}")

# 提取JSON
try:
    result = extract_json(llm_output)
    # 输出解析后的JSON
    output = result
except Exception as e:
    # 错误处理
    error_output = {
        "error": str(e),
        "raw_output": llm_output[:500]  # 保留前500字符用于调试
    }
    output = error_output
```

**后续节点引用**：
- 使用 `{{#json_extract.functions#}}` 而不是 `{{#requirement_parse.functions#}}`

#### 方案3：使用系统提示词强制JSON输出

在Dify的LLM节点设置中，添加系统提示词：
```
你是一个JSON输出专家。对于所有请求，你必须只输出有效的JSON格式，不要添加任何解释性文字、说明或代码块标记。直接输出JSON对象，不要用```json```包裹。
```

### 验证方法

运行节点后，检查输出：
- ✅ 正确：直接是JSON对象，可以直接访问 `{{#node_id.functions#}}`
- ❌ 错误：包含 `text` 字段，需要提取JSON

## 问题2：无法引用其他节点的输出变量

### 问题描述
使用 `{{#node_id.variable#}}` 时提示变量不存在

### 解决方案

1. **检查节点ID**：
   - 确保节点ID正确（在节点设置中查看）
   - 节点ID区分大小写

2. **检查输出变量名**：
   - 对于JSON输出，变量名是JSON的键名
   - 例如：`{"functions": [...]}` 对应的变量是 `functions`

3. **检查节点连接**：
   - 确保节点已正确连接
   - 确保引用的节点已执行完成

4. **使用调试方法**：
   ```python
   # 在代码节点中打印所有可用变量
   import json
   all_vars = {
       "requirement_parse": "{{#requirement_parse#}}",
       "functions": "{{#requirement_parse.functions#}}"
   }
   print(json.dumps(all_vars, indent=2))
   ```

## 问题3：代码节点无法导入项目模块

### 问题描述
代码节点中 `from src.fpa_core.complexity import ComplexityEvaluator` 报错

### 解决方案

#### 方案1：将代码打包为Python包并安装

1. 在Dify服务器上安装项目：
   ```bash
   pip install -e /path/to/FunctionPointAnalysisAgent
   ```

2. 或者在代码节点中使用绝对路径：
   ```python
   import sys
   sys.path.append('/path/to/FunctionPointAnalysisAgent')
   from src.fpa_core.complexity import ComplexityEvaluator
   ```

#### 方案2：将核心逻辑内联到代码节点

将必要的计算逻辑直接写在代码节点中，不依赖外部模块。

#### 方案3：使用API调用

将核心计算逻辑部署为API服务，代码节点通过HTTP调用API。

## 问题4：多个功能点处理问题

### 问题描述
需求解析节点返回多个功能点，但后续节点只能处理一个

### 解决方案

#### 方案1：使用迭代节点

1. 在需求解析节点后添加"迭代"节点
2. 迭代变量：`{{#requirement_parse.functions#}}`
3. 后续节点处理单个功能点：`{{#iteration.current_item#}}`

#### 方案2：在代码节点中循环处理

```python
import json

# 获取功能列表
functions_str = "{{#requirement_parse.functions#}}"
functions = json.loads(functions_str) if isinstance(functions_str, str) else functions_str

# 处理每个功能点
results = []
for func in functions:
    # 处理单个功能点
    result = process_function_point(func)
    results.append(result)

# 输出结果
output = {"processed_functions": results}
```

## 问题5：GSC评估输出格式不正确

### 问题描述
GSC评估节点输出的JSON结构不符合预期

### 解决方案

1. **检查提示词**：确保提示词中明确要求输出14项GSC评分
2. **添加验证代码节点**：
   ```python
   import json
   
   gsc_output = "{{#gsc_assessment.scores#}}"
   gsc_scores = json.loads(gsc_output) if isinstance(gsc_output, str) else gsc_output
   
   # 验证必需的字段
   required_fields = [
       "data_communications", "distributed_data", "performance",
       "heavily_used_config", "transaction_rate", "online_data_entry",
       "end_user_efficiency", "online_update", "complex_processing",
       "reusability", "installation_ease", "operational_ease",
       "multiple_sites", "facilitate_change"
   ]
   
   missing_fields = [f for f in required_fields if f not in gsc_scores]
   if missing_fields:
       raise ValueError(f"缺少必需的GSC字段：{missing_fields}")
   
   output = gsc_scores
   ```

## 常见错误代码

### 错误1：JSON解析失败
```
ValueError: 无法从文本中提取有效的JSON
```
**解决方法**：使用JSON提取代码节点

### 错误2：变量不存在
```
KeyError: 'functions'
```
**解决方法**：检查节点ID和变量名是否正确

### 错误3：类型错误
```
TypeError: expected string or bytes-like object
```
**解决方法**：确保变量是字符串类型，使用 `str()` 转换

## 调试技巧

1. **添加调试节点**：
   - 在关键节点后添加代码节点，打印输出
   - 使用 `print()` 或返回调试信息

2. **逐步测试**：
   - 先测试单个节点
   - 再逐步连接节点
   - 每次连接后测试

3. **查看节点输出**：
   - 在Dify界面中查看每个节点的实际输出
   - 检查输出格式是否符合预期

4. **使用测试数据**：
   - 使用简单的测试数据验证流程
   - 确认无误后再使用真实数据

## 获取帮助

如果以上方法都无法解决问题，请：
1. 检查Dify版本和文档
2. 查看节点输出的完整内容
3. 提供错误信息和节点配置截图
