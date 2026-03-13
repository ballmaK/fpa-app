# Dify界面提示词配置指南

本文档包含所有可以直接复制到Dify界面使用的提示词配置。

## 使用说明

1. 在Dify工作流中创建LLM节点
2. 将对应的提示词复制到"提示词"输入框
3. 配置变量引用（使用 `{{variable}}` 格式）
4. 设置输出格式为JSON（如需要）

---

## 1. 需求解析节点提示词

**节点类型**：LLM节点  
**模型建议**：GPT-4  
**输出格式**：JSON

### 提示词内容：

```
你是一个专业的软件需求分析师。请分析以下需求文档，提取出所有功能点。

要求：
1. 识别每个功能的基本信息（名称、描述）
2. 初步判断功能类型（数据功能或交易功能）
3. 提取关键数据字段

需求文档：
{{requirement_document}}

**重要：请只输出JSON格式，不要包含任何解释性文字、说明或代码块标记。**

输出格式（必须是有效的JSON，不要用代码块包裹）：
{
    "functions": [
        {
            "name": "功能名称",
            "description": "功能描述",
            "type": "数据功能/交易功能",
            "fields": ["字段1", "字段2", ...]
        }
    ]
}
```

**关键提示词优化**：
- 强调"只输出JSON格式，不要包含任何解释性文字"
- 明确说明"不要用代码块包裹"
- 要求输出"有效的JSON"

### 输入变量配置：
- `requirement_document`：从工作流输入或上一个节点获取需求文档内容
  - 引用方式：`{{#start.requirement_document#}}` 或 `{{requirement_document}}`

### 输出变量说明：
**节点ID**：`requirement_parse`（建议）

**输出变量结构**：
```json
{
    "functions": [
        {
            "name": "功能名称",
            "description": "功能描述",
            "type": "数据功能/交易功能",
            "fields": ["字段1", "字段2", ...]
        }
    ]
}
```

**输出变量使用**：
- `{{#requirement_parse.functions#}}` - 获取功能列表
- `{{#requirement_parse.functions[0].name#}}` - 获取第一个功能的名称
- 在后续节点中引用：`{{#requirement_parse.functions#}}`

**Dify配置步骤**：
1. **关键设置**：在节点设置中，找到"输出格式"或"Response Format"，**必须选择"JSON"**
2. 如果Dify版本支持，启用"结构化输出"或"JSON模式"
3. 在提示词中明确要求只输出JSON（见上面的提示词）
4. 在"输出变量"中定义变量名（可选，Dify会自动识别JSON结构）
5. 后续节点使用 `{{#requirement_parse.functions#}}` 引用输出

**如果仍然输出文本格式，解决方案**：
- 方案1：添加代码节点提取JSON
  ```python
  import json
  import re
  
  # 获取LLM输出
  llm_output = "{{#requirement_parse.text#}}"
  
  # 尝试提取JSON（处理代码块包裹的情况）
  json_match = re.search(r'\{[\s\S]*\}', llm_output)
  if json_match:
      json_str = json_match.group(0)
      try:
          result = json.loads(json_str)
      except:
          # 如果失败，尝试提取```json代码块中的内容
          json_block = re.search(r'```json\s*(\{[\s\S]*?\})\s*```', llm_output)
          if json_block:
              result = json.loads(json_block.group(1))
          else:
              raise ValueError("无法解析JSON")
  else:
      raise ValueError("未找到JSON内容")
  
  # 输出解析后的JSON
  output = result
  ```

- 方案2：在提示词中使用更严格的指令
  ```
  请严格按照以下格式输出，不要添加任何其他文字：
  {"functions": [...]}
  ```

---

## 2. 功能点识别节点提示词

**节点类型**：LLM节点  
**模型建议**：GPT-4  
**输出格式**：JSON

### 提示词内容：

```
你是一个IFPUG功能点分析专家。请根据以下功能描述，识别功能点类型。

IFPUG功能点类型：
1. ILF（内部逻辑文件）：应用内部维护的数据逻辑组
2. EIF（外部接口文件）：被应用引用但由其他应用维护的数据逻辑组
3. EI（外部输入）：从应用边界外输入数据或控制信息
4. EO（外部输出）：向应用边界外输出数据，包含处理逻辑
5. EQ（外部查询）：向应用边界外输出数据，不包含处理逻辑

功能描述：
{{function_description}}

**严格要求（必须遵守）：**
1. 只输出JSON格式，不要包含任何解释性文字、说明、分析或代码块标记
2. 不要使用```json```代码块包裹
3. 不要添加"输出如下"、"分析："等文字
4. 直接输出JSON对象，不要有任何前缀或后缀文字

**输出格式（必须是有效的JSON对象）：**
```json
{
    "type": "ILF/EIF/EI/EO/EQ",
    "reason": "判断理由",
    "function_name": "功能名称",
    "function_description": "功能描述"
}
```

**正确输出示例（直接输出，不要代码块包裹）：**
```json
{
    "type": "EI",
    "reason": "用户登录功能从应用边界外接收用户名和密码，用于验证身份，属于外部输入。",
    "function_name": "用户登录",
    "function_description": "用户登录功能接收来自外部的用户名和密码作为输入，用于验证用户身份并允许其访问系统"
}
```

**注意**：上面的示例使用了代码块格式是为了展示清晰，实际输出时应该直接输出JSON对象，格式如下：
```
{"type": "EI", "reason": "用户登录功能从应用边界外接收用户名和密码，用于验证身份，属于外部输入。", "function_name": "用户登录", "function_description": "用户登录功能接收来自外部的用户名和密码作为输入，用于验证用户身份并允许其访问系统"}
```

**错误示例（禁止这样做）：**
❌ "根据功能描述，这是一个EI功能..."
❌ "```json\n{...}\n```"
❌ "输出如下：\n```json\n{...}\n```"
❌ 任何解释性文字

**记住：只输出JSON对象，不要任何其他文字！**
```

### 输入变量配置：
- `function_description`：从需求解析节点获取功能描述
  - 引用方式：`{{#requirement_parse.functions#}}`（传入整个功能列表，LLM会逐个处理）

### 输出变量说明：
**节点ID**：`function_point_identify`（建议）

**输出变量结构**：
```json
{
    "type": "ILF/EIF/EI/EO/EQ",
    "reason": "判断理由",
    "function_name": "功能名称",
    "function_description": "功能描述"
}
```

**字段说明**：
- `type`：功能点类型（ILF/EIF/EI/EO/EQ）
- `reason`：判断理由
- `function_name`：功能名称（从输入的功能描述中提取）
- `function_description`：功能描述（完整的描述信息）

**输出变量使用**：
- `{{#function_point_identify.type#}}` - 获取功能点类型
- `{{#function_point_identify.reason#}}` - 获取判断理由
- `{{#function_point_identify.function_name#}}` - 获取功能名称
- `{{#function_point_identify.function_description#}}` - 获取功能描述
- 在后续节点中引用：`{{#function_point_identify.type#}}`、`{{#function_point_identify.function_name#}}` 等

**注意**：如果处理多个功能点，建议使用循环节点或迭代节点，每个功能点单独处理。

**Dify配置步骤**：
1. 在节点设置中，确保"输出格式"选择为"JSON"
2. 如果处理多个功能，考虑使用"迭代"节点循环处理
3. 后续节点使用 `{{#function_point_identify.type#}}` 引用输出

---

## 3. GSC评估节点提示词

**节点类型**：LLM节点  
**模型建议**：GPT-4  
**输出格式**：JSON

### 提示词内容：

```
你是一个软件系统评估专家。请根据项目特征，评估以下14项通用系统特征（GSC），每项评分0-5分。

14项GSC：
1. 数据通信（Data Communications）：系统是否使用数据通信
2. 分布式数据处理（Distributed Data Processing）：数据是否分布在多个处理节点
3. 性能（Performance）：是否有性能要求
4. 重度使用的配置（Heavily Used Configuration）：是否在重度使用的配置下运行
5. 事务率（Transaction Rate）：事务处理频率
6. 在线数据输入（Online Data Entry）：在线数据输入的比例
7. 最终用户效率（End User Efficiency）：最终用户操作的便利性
8. 在线更新（Online Update）：在线更新的比例
9. 复杂处理（Complex Processing）：处理逻辑的复杂程度
10. 可重用性（Reusability）：代码可重用程度
11. 安装便利性（Installation Ease）：安装和部署的便利性
12. 操作便利性（Operational Ease）：操作和维护的便利性
13. 多站点（Multiple Sites）：是否在多站点部署
14. 易变更性（Facilitate Change）：系统变更的便利性

项目信息：
{{project_info}}

**重要：请只输出JSON格式，不要包含任何解释性文字、说明或代码块标记。**

请为每项GSC评分（0-5分），并说明理由。输出格式（必须是有效的JSON）：
{
    "scores": {
        "data_communications": 0-5,
        "distributed_data": 0-5,
        "performance": 0-5,
        "heavily_used_config": 0-5,
        "transaction_rate": 0-5,
        "online_data_entry": 0-5,
        "end_user_efficiency": 0-5,
        "online_update": 0-5,
        "complex_processing": 0-5,
        "reusability": 0-5,
        "installation_ease": 0-5,
        "operational_ease": 0-5,
        "multiple_sites": 0-5,
        "facilitate_change": 0-5
    },
    "reasons": {
        "data_communications": "评分理由",
        "distributed_data": "评分理由",
        "performance": "评分理由",
        "heavily_used_config": "评分理由",
        "transaction_rate": "评分理由",
        "online_data_entry": "评分理由",
        "end_user_efficiency": "评分理由",
        "online_update": "评分理由",
        "complex_processing": "评分理由",
        "reusability": "评分理由",
        "installation_ease": "评分理由",
        "operational_ease": "评分理由",
        "multiple_sites": "评分理由",
        "facilitate_change": "评分理由"
    }
}
```

### 输入变量配置：
- `project_info`：从工作流输入获取项目信息（项目名称、技术栈、部署环境等）
  - 引用方式：`{{#start.project_info#}}` 或 `{{project_info}}`

### 输出变量说明：
**节点ID**：`gsc_assessment`（建议）

**输出变量结构**：
```json
{
    "scores": {
        "data_communications": 0-5,
        "distributed_data": 0-5,
        "performance": 0-5,
        "heavily_used_config": 0-5,
        "transaction_rate": 0-5,
        "online_data_entry": 0-5,
        "end_user_efficiency": 0-5,
        "online_update": 0-5,
        "complex_processing": 0-5,
        "reusability": 0-5,
        "installation_ease": 0-5,
        "operational_ease": 0-5,
        "multiple_sites": 0-5,
        "facilitate_change": 0-5
    },
    "reasons": {
        "data_communications": "评分理由",
        ...
    }
}
```

**输出变量使用**：
- `{{#gsc_assessment.scores#}}` - 获取所有GSC评分
- `{{#gsc_assessment.scores.data_communications#}}` - 获取数据通信评分
- `{{#gsc_assessment.reasons#}}` - 获取所有评分理由
- 在代码节点中引用：`{{#gsc_assessment.scores#}}`

**Dify配置步骤**：
1. 在节点设置中，确保"输出格式"选择为"JSON"
2. 后续代码节点可以直接使用 `{{#gsc_assessment.scores#}}` 获取评分数据
3. 建议在代码节点中将JSON字符串解析为对象使用

---

## 4. 报告生成节点提示词

**节点类型**：LLM节点  
**模型建议**：GPT-4  
**输出格式**：Markdown

### 提示词内容：

```
你是一个专业的项目分析报告撰写专家。请根据以下功能点分析结果，生成一份详细的分析报告。

分析结果：
{{analysis_result}}

报告应包含以下内容：
1. 项目概述
2. 功能点清单（包括类型、复杂度、加权值）
3. 未调整功能点（UFP）计算
4. GSC评估详情（如果有）
5. 技术复杂度调整因子（TCF）计算
6. 调整后功能点（AFP）计算
7. 工作量预估
8. 风险评估和建议

请使用Markdown格式输出报告，要求：
- 结构清晰
- 数据准确
- 建议合理
```

### 输入变量配置：
- `analysis_result`：从工作量计算节点获取完整的分析结果（JSON格式）
  - 引用方式：`{{#effort_calculate.result#}}` 或组合多个节点的输出

**建议的输入变量组合**：
```
项目名称：{{#start.project_name#}}
功能点清单：{{#ufp_calculate.function_points#}}
UFP值：{{#ufp_calculate.ufp#}}
TCF值：{{#tcf_calculate.tcf#}}
AFP值：{{#effort_calculate.afp#}}
预估工作量：{{#effort_calculate.estimated_effort#}}人日
```

### 输出变量说明：
**节点ID**：`report_generation`（建议）

**输出变量结构**：
```markdown
# 项目分析报告

## 1. 项目概述
...

## 2. 功能点清单
...

## 3. 未调整功能点（UFP）计算
...

## 4. GSC评估详情
...

## 5. 技术复杂度调整因子（TCF）计算
...

## 6. 调整后功能点（AFP）计算
...

## 7. 工作量预估
...

## 8. 风险评估和建议
...
```

**输出变量使用**：
- `{{#report_generation.text#}}` - 获取完整报告文本（Markdown格式）
- 可以直接作为最终输出展示给用户
- 也可以保存到文件或发送到其他系统

**Dify配置步骤**：
1. 在节点设置中，输出格式选择"文本"或"Markdown"
2. 输出变量会自动命名为 `text` 或 `output`
3. 在结束节点中引用：`{{#report_generation.text#}}`

---

## 5. 功能点参数提取节点提示词（新增）

**节点类型**：LLM节点  
**模型建议**：GPT-4  
**输出格式**：JSON

### 提示词内容：

```
你是一个IFPUG功能点分析专家。请根据功能点信息，同时完成：
1) 功能点具体类型识别：ILF/EIF/EI/EO/EQ
2) 参数提取：DET、RET、FTR

参数说明：
- DET（数据元素类型）：用户可识别的唯一字段数
- RET（记录元素类型）：逻辑文件中的数据元素分组数（仅数据功能需要）
- FTR（文件引用类型）：被读取或维护的文件数（仅交易功能需要）

功能点类型判定规则（必须遵守）：
- ILF：本应用边界内维护的数据逻辑组（本系统创建/修改/删除该数据）
- EIF：本应用只读取、不维护，由外部系统维护的数据逻辑组
- EI：从应用边界外输入数据/控制信息，且会维护（新增/修改/删除）至少一个ILF/EIF
- EO：向应用边界外输出数据，且包含派生/计算/汇总/复杂处理逻辑（不仅仅是查询展示）
- EQ：向应用边界外输出数据，仅查询/检索/简单过滤展示，不包含派生/计算/汇总等复杂处理

功能点信息：
{{function_info}}

严格输出要求（必须遵守）：
1. 只输出 JSON 对象，不要包含任何解释性文字、分析、标题、列表、代码块标记（```）、或 <think> 内容
2. 必须输出所有字段：function_type、det、ret、ftr、reason
3. 如果某字段不适用，用 0 填充（例如：交易功能ret=0；数据功能ftr=0）

请输出JSON（必须是有效JSON）：
{
    "function_type": "ILF/EIF/EI/EO/EQ",
    "det": 数字,
    "ret": 数字,
    "ftr": 数字,
    "reason": "一句话说明为什么是该function_type，以及DET/RET/FTR如何得出（精简）"
}
```

### 输入变量配置：
- `function_info`：从功能点识别节点获取功能点信息
  - 引用方式：`{{#function_point_identify#}}`（传入完整的功能点识别结果）

### 输出变量说明：
**节点ID**：`parameter_extract`（建议）

**输出变量结构**：
```json
{
    "function_type": "ILF/EIF/EI/EO/EQ",
    "det": 数字,
    "ret": 数字,
    "ftr": 数字,
    "reason": "简短理由"
}
```

**输出变量使用**：
- `{{#parameter_extract.function_type#}}` - 获取具体功能点类型（ILF/EIF/EI/EO/EQ）
- `{{#parameter_extract.det#}}` - 获取DET值
- `{{#parameter_extract.ret#}}` - 获取RET值（数据功能）
- `{{#parameter_extract.ftr#}}` - 获取FTR值（交易功能）
- `{{#parameter_extract.reason#}}` - 获取简短理由（可用于报告/调试）
- 在复杂度评估代码节点中引用：`{{#parameter_extract.det#}}`

**Dify配置步骤**：
1. 在节点设置中，确保"输出格式"选择为"JSON"
2. 后续代码节点使用 `{{#parameter_extract.det#}}` 等引用参数
3. 根据功能类型判断使用ret还是ftr

---

## 输出变量引用规则说明

### Dify变量引用格式

在Dify工作流中，引用其他节点的输出变量使用以下格式：

1. **引用当前节点的输入变量**：
   ```
   {{variable_name}}
   ```

2. **引用其他节点的输出变量**：
   ```
   {{#node_id.variable_name#}}
   ```

3. **引用嵌套的JSON字段**：
   ```
   {{#node_id.object.field#}}
   ```

4. **引用数组元素**：
   ```
   {{#node_id.array[0].field#}}
   ```

### 常见输出变量引用示例

| 节点 | 输出变量 | 引用方式 | 说明 |
|------|---------|---------|------|
| requirement_parse | functions | `{{#requirement_parse.functions#}}` | 功能列表 |
| function_point_identify | type | `{{#function_point_identify.type#}}` | 功能点类型 |
| parameter_extract | det | `{{#parameter_extract.det#}}` | DET参数 |
| complexity_evaluate | complexity | `{{#complexity_evaluate.complexity#}}` | 复杂度等级 |
| ufp_calculate | ufp | `{{#ufp_calculate.ufp#}}` | UFP值 |
| gsc_assessment | scores | `{{#gsc_assessment.scores#}}` | GSC评分 |
| tcf_calculate | tcf | `{{#tcf_calculate.tcf#}}` | TCF值 |
| effort_calculate | estimated_effort | `{{#effort_calculate.estimated_effort#}}` | 预估工作量 |
| report_generation | text | `{{#report_generation.text#}}` | 报告文本 |

### JSON输出变量的处理

当节点输出JSON格式时，Dify会自动解析JSON结构，可以直接引用嵌套字段：

```json
// 输出示例
{
    "scores": {
        "data_communications": 3,
        "performance": 4
    }
}
```

引用方式：
- `{{#gsc_assessment.scores.data_communications#}}` - 获取数据通信评分
- `{{#gsc_assessment.scores.performance#}}` - 获取性能评分

### 代码节点中的变量使用

在代码节点中，需要使用字符串插值或直接访问变量：

```python
# 方式1：使用字符串插值
det_value = {{#parameter_extract.det#}}
ret_value = {{#parameter_extract.ret#}}

# 方式2：在代码中解析JSON字符串
import json
gsc_scores_str = "{{#gsc_assessment.scores#}}"
gsc_scores = json.loads(gsc_scores_str)
```

---

## Dify工作流配置步骤

### 步骤1：创建工作流
1. 登录Dify平台
2. 点击"创建工作流"
3. 命名为"功能点分析智能体"

### 步骤2：添加开始节点
1. 添加"开始"节点
2. 配置输入变量：
   - `requirement_document`（文本类型）
   - `project_info`（文本类型，可选）
   - `productivity_rate`（数字类型，默认0.5）

### 步骤3：添加需求解析节点
1. 添加"LLM"节点
2. 节点名称：需求解析
3. **节点ID**：`requirement_parse`（重要：用于后续节点引用）
4. 模型选择：GPT-4
5. 提示词：复制"需求解析节点提示词"内容（已优化，强调只输出JSON）
6. **输入变量**：
   - `requirement_document`：`{{#start.requirement_document#}}`
7. **输出格式设置**：
   - **方法1（推荐）**：在节点设置中找到"输出格式"或"Response Format"，选择"JSON"
   - **方法2**：如果Dify版本支持，启用"结构化输出"或"JSON模式"
   - **方法3**：如果上述方法无效，添加一个代码节点提取JSON（见下方）
8. **输出变量**：Dify会自动识别JSON结构，生成 `functions` 变量
9. **测试输出**：运行节点，确认输出格式正确

**如果输出是JSON字符串（包裹在text字段中），添加JSON解析节点**：

这是最常见的情况：LLM输出了JSON字符串，但Dify把它放在了 `text` 字段中。

1. 在需求解析节点后添加"代码"节点
2. 节点名称：JSON解析
3. 节点ID：`json_parse`
4. **输入变量**：`text_content`（从 `{{#requirement_parse.text#}}` 获取）
5. 代码内容（Dify格式）：
```python
def main(text_content: str) -> dict:
    import json
    
    # 解析JSON字符串
    result = json.loads(text_content)
    
    # 返回结果（注意：输出变量名需要在返回值中声明）
    return {
        'functions': result.get('functions', []),
        'raw': result  # 保留原始数据
    }
```

**简化版本（推荐）**：
```python
def main(text_content: str) -> dict:
    import json
    result = json.loads(text_content)
    return result  # 直接返回解析后的对象
```

6. **输出变量**：在返回值中声明的键名（如 `functions`、`raw`）
7. 后续节点使用 `{{#json_parse.functions#}}` 引用功能列表

**验证**：
- 运行JSON解析节点后，检查输出
- 应该能看到 `functions` 数组，而不是 `text` 字段
- 后续节点可以直接使用 `{{#json_parse.functions#}}`

### 步骤4（可选）：添加JSON解析节点

**如果需求解析节点输出的是 `{"text": "..."}` 格式**，需要先添加JSON解析节点：

1. 添加"代码"节点
2. 节点名称：JSON解析
3. **节点ID**：`json_parse`
4. 代码内容：
```python
import json
text_content = "{{#requirement_parse.text#}}"
result = json.loads(text_content)
output = result
```
5. **输出变量**：解析后的JSON对象，包含 `functions` 字段

### 步骤5：添加功能点识别节点

**方案A：单个功能点处理**
1. 添加"LLM"节点
2. 节点名称：功能点识别
3. **节点ID**：`function_point_identify`
4. 模型选择：GPT-4
5. 提示词：复制"功能点识别节点提示词"内容
6. **输入变量**：
   - 如果添加了JSON解析节点：`function_description`：`{{#json_parse.functions[0]#}}`
   - 如果没有JSON解析节点：`function_description`：`{{#requirement_parse.functions[0]#}}`
7. **输出格式**：选择"JSON"
8. **输出变量**：自动生成 `type`、`reason` 等变量

**方案B：多个功能点迭代处理（推荐）**

1. **添加迭代节点**：
   - 节点类型：迭代节点
   - 节点名称：功能点迭代
   - 节点ID：`function_iteration`
   - **迭代变量**：`{{#json_parse.functions#}}` 或 `{{#requirement_parse.functions#}}`
   - **当前项变量名**：`current_function`

2. **在迭代节点内添加LLM节点**：
   - 节点名称：功能点识别
   - 节点ID：`function_point_identify`
   - 模型选择：GPT-4
   - 提示词：复制"功能点识别节点提示词"内容（已优化，严格要求只输出JSON）
   - **输入变量**：`function_description`：`{{#function_iteration.current_function#}}`
   - **输出格式设置**（关键）：
     - **必须**在节点设置中找到"输出格式"或"Response Format"，选择"JSON"
     - 如果Dify版本支持，启用"结构化输出"或"JSON模式"
     - 在提示词中明确要求只输出JSON（见上面的提示词）
   - **如果仍然输出文本格式**：在功能点识别节点后添加JSON提取节点（见下方）

2.5. **（可选）添加JSON提取节点**（如果功能点识别节点输出text格式）：
   - 节点类型：代码节点
   - 节点名称：JSON提取
   - 节点ID：`json_extract`
   - **输入变量**：`text_content`（从 `{{#function_point_identify.text#}}` 获取）
   - 代码内容：
   ```python
   def main(text_content: str) -> dict:
       import json
       import re
       
       # 提取JSON（处理代码块包裹的情况）
       json_match = re.search(r'```json\s*(\{[\s\S]*?\})\s*```', text_content, re.IGNORECASE | re.DOTALL)
       if json_match:
           json_str = json_match.group(1).strip()
       else:
           # 提取第一个完整的JSON对象
           json_match = re.search(r'\{[\s\S]*?\}', text_content, re.DOTALL)
           if json_match:
               json_str = json_match.group(0)
           else:
               return {"error": "未找到JSON", "raw": text_content[:200]}
       
       try:
           result = json.loads(json_str)
           return result
       except json.JSONDecodeError:
           return {"error": "JSON解析失败", "raw": text_content[:200]}
   ```
   - **输出变量**：`type`、`reason` 或 `error`

3. **添加迭代结果解析节点**（重要）：
   - 节点类型：代码节点
   - 节点名称：迭代结果解析
   - 节点ID：`iteration_parse`
   - **输入变量**：`iteration_output`（从 `{{#function_iteration.output#}}` 获取）
   - 代码内容（Dify格式）：
   ```python
   def main(iteration_output) -> dict:
       import json
       import re
       
       def extract_and_parse_json(text):
           """
           从文本中提取并解析JSON，处理多种情况：
           1. 代码块包裹的JSON（```json或```）
           2. 纯JSON字符串
           3. 不完整的JSON字符串（自动修复）
           4. 包含解释性文字的文本（提取JSON部分）
           5. 包含换行符和转义字符的JSON
           """
           if not text or not isinstance(text, str):
               return None
           
           text = text.strip()
           if not text:
               return None
           
           # 步骤1：尝试直接解析（处理纯JSON字符串）
           try:
               return json.loads(text)
           except json.JSONDecodeError:
               pass
           
           # 步骤2：提取```json代码块（优先处理）
           json_block_match = re.search(r'```json\s*(\{[\s\S]*?)\s*```', text, re.IGNORECASE | re.DOTALL)
           if json_block_match:
               json_str = json_block_match.group(1).strip()
           else:
               # 步骤3：提取```代码块（没有json标记）
               code_block_match = re.search(r'```[a-z]*\s*(\{[\s\S]*?)\s*```', text, re.IGNORECASE | re.DOTALL)
               if code_block_match:
                   json_str = code_block_match.group(1).strip()
               else:
                   # 步骤4：查找第一个{开始的内容（处理包含解释性文字的情况）
                   first_brace = text.find('{')
                   if first_brace != -1:
                       json_str = text[first_brace:]
                   else:
                       # 如果没有找到{，尝试提取type和reason字段作为备选
                       return extract_fields_fallback(text)
           
           # 步骤5：找到完整的JSON对象（使用大括号匹配，更准确）
           json_str = extract_complete_json_object(json_str)
           if not json_str:
               # 如果提取失败，尝试字段提取
               return extract_fields_fallback(text)
           
           # 步骤6：尝试解析JSON
           try:
               return json.loads(json_str)
           except json.JSONDecodeError:
               # 步骤7：尝试修复常见的JSON错误
               fixed_json = fix_json_string(json_str)
               if fixed_json:
                   try:
                       return json.loads(fixed_json)
                   except json.JSONDecodeError:
                       pass
           
           # 步骤8：最后尝试：提取type和reason字段
           return extract_fields_fallback(json_str)
       
       def extract_complete_json_object(json_str):
           """
           提取完整的JSON对象，使用大括号匹配
           处理嵌套对象和数组
           """
           if not json_str:
               return None
           
           brace_count = 0
           in_string = False
           escape_next = False
           json_start = -1
           json_end = -1
           
           for i, char in enumerate(json_str):
               if escape_next:
                   escape_next = False
                   continue
               
               if char == '\\':
                   escape_next = True
                   continue
               
               if char == '"' and not escape_next:
                   in_string = not in_string
                   continue
               
               if not in_string:
                   if char == '{':
                       if brace_count == 0:
                           json_start = i
                       brace_count += 1
                   elif char == '}':
                       brace_count -= 1
                       if brace_count == 0:
                           json_end = i + 1
                           break
           
           if json_start >= 0 and json_end > json_start:
               return json_str[json_start:json_end]
           elif json_start >= 0:
               # JSON不完整，尝试修复（添加缺失的右括号）
               open_braces = json_str[json_start:].count('{')
               close_braces = json_str[json_start:].count('}')
               missing_braces = open_braces - close_braces
               if missing_braces > 0:
                   return json_str[json_start:] + '}' * missing_braces
           
           return None
       
       def fix_json_string(json_str):
           """
           修复常见的JSON错误
           """
           if not json_str:
               return None
           
           # 修复未闭合的字符串
           quote_count = json_str.count('"')
           if quote_count % 2 != 0:
               # 字符串未闭合，尝试修复
               json_str = json_str.rstrip()
               if not json_str.endswith('"'):
                   json_str += '"'
           
           # 修复缺失的右括号
           open_braces = json_str.count('{')
           close_braces = json_str.count('}')
           missing_braces = open_braces - close_braces
           if missing_braces > 0:
               json_str += '}' * missing_braces
           
           # 清理多余的空白字符（但保留字符串内的空格）
           # 注意：这里不能简单地替换所有空白，因为会破坏字符串内容
           # 只清理大括号和逗号周围的空白
           json_str = re.sub(r'\s*\{\s*', '{', json_str)
           json_str = re.sub(r'\s*\}\s*', '}', json_str)
           json_str = re.sub(r'\s*,\s*', ',', json_str)
           json_str = re.sub(r'\s*:\s*', ':', json_str)
           
           return json_str
       
       def extract_fields_fallback(text):
           """
           提取type和reason字段作为备选方案
           使用正则表达式提取，即使JSON格式不完整也能工作
           """
           if not text:
               return None
           
           # 提取type字段（支持转义字符）
           type_patterns = [
               r'"type"\s*:\s*"([^"\\]*(\\.[^"\\]*)*)"',  # 支持转义字符
               r'"type"\s*:\s*"([^"]+)"',  # 简单匹配
               r'type["\s]*:["\s]*([A-Z]{2,3})',  # 更宽松的匹配
           ]
           
           type_value = None
           for pattern in type_patterns:
               match = re.search(pattern, text, re.IGNORECASE)
               if match:
                   type_value = match.group(1)
                   break
           
           # 提取reason字段（支持多行和转义字符）
           reason_patterns = [
               r'"reason"\s*:\s*"([^"\\]*(\\.[^"\\]*)*)"',  # 支持转义字符
               r'"reason"\s*:\s*"([^"]*)"',  # 简单匹配
           ]
           
           reason_value = None
           for pattern in reason_patterns:
               match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
               if match:
                   reason_value = match.group(1)
                   # 处理转义字符
                   if reason_value:
                       reason_value = reason_value.replace('\\n', '\n').replace('\\"', '"').replace('\\\\', '\\')
                   break
           
           if type_value:
               result = {"type": type_value}
               if reason_value:
                   result["reason"] = reason_value
               return result
           
           return None
       
       # 如果iteration_output是字符串，尝试解析
       if isinstance(iteration_output, str):
           try:
               iteration_output = json.loads(iteration_output)
           except:
               pass
       
       # 如果iteration_output是字典，检查是否有output、iteration_output或functions/funtions字段
       if isinstance(iteration_output, dict):
           if 'output' in iteration_output:
               iteration_output = iteration_output['output']
           elif 'iteration_output' in iteration_output:
               iteration_output = iteration_output['iteration_output']
           elif 'functions' in iteration_output:
               # 处理新的输出结构：{"functions": [...], "__is_success": 1, "__reason": ""}
               iteration_output = iteration_output['functions']
           elif 'funtions' in iteration_output:
               # 兼容拼写错误：funtions
               iteration_output = iteration_output['funtions']
       
       # 确保是列表
       if not isinstance(iteration_output, list):
           iteration_output = [iteration_output]
       
       # 解析每个JSON字符串或对象
       parsed_results = []
       for idx, item in enumerate(iteration_output):
           if isinstance(item, str):
               # 字符串格式，需要解析
               parsed_item = extract_and_parse_json(item)
               if parsed_item:
                   parsed_results.append(parsed_item)
               else:
                   # 解析失败，记录原始数据
                   parsed_results.append({
                       "error": "无法解析JSON",
                       "raw": item[:200],  # 保留前200字符用于调试
                       "index": idx
                   })
           elif isinstance(item, dict):
               # 如果已经是字典，检查结构
               if 'text' in item:
                   # 包含text字段，提取JSON
                   parsed_item = extract_and_parse_json(item['text'])
                   if parsed_item:
                       parsed_results.append(parsed_item)
                   else:
                       parsed_results.append({
                           "error": "无法解析text字段中的JSON",
                           "raw": str(item)[:200],
                           "index": idx
                       })
               elif 'name' in item and 'description' in item:
                   # 新的输出结构：{"name": "...", "description": "...", "type": "...", "fields": [...]}
                   # 直接使用，但需要转换为功能点识别格式
                   parsed_results.append({
                       "function_name": item.get('name', ''),
                       "function_description": item.get('description', ''),
                       "type_category": item.get('type', ''),  # "数据功能"或"交易功能"
                       "fields": item.get('fields', [])
                   })
               elif 'det' in item or 'ret' in item or 'ftr' in item:
                   # 如果已经是参数提取结果（包含det、ret、ftr），直接使用
                   # 这种情况说明迭代节点已经完成了参数提取，可以直接用于复杂度评估
                   parsed_results.append(item)
               else:
                   # 其他字典格式，直接使用
                   parsed_results.append(item)
           else:
               parsed_results.append({
                   "error": "未知的数据类型",
                   "raw": str(item)[:200],
                   "index": idx
               })
       
       # 返回解析后的结果（注意：输出变量名需要在返回值中声明）
       return {
            "result": {
           "parsed_results": parsed_results,  # 主要输出参数
           "function_points": parsed_results,  # 兼容性输出
           "count": len(parsed_results),
           "success_count": len([r for r in parsed_results if "error" not in r])
        }
       }
   ```
   - **输出变量**：`function_points`（数组）、`count`（数量）

4. **后续节点引用**：
   - 使用 `{{#iteration_parse.function_points#}}` 获取解析后的功能点数组
   - 使用 `{{#iteration_parse.function_points[0].type#}}` 获取第一个功能点的类型

### 步骤6：添加参数提取节点（如果迭代节点未输出参数）

**位置说明**：此节点应配置在**迭代结果解析节点之后**，用于提取功能点的DET、RET、FTR参数。

**重要说明**：
1. **如果迭代节点已经输出了参数提取结果**（包含det、ret、ftr的JSON数组），**可以跳过此节点**，直接使用迭代结果解析节点的输出。
2. 如果迭代节点只输出了功能列表（name、description、type、fields），可以使用参数提取节点来提取参数。
3. **无需功能点识别节点**，参数提取节点可以直接使用功能列表信息。

**配置步骤**：
1. 添加"LLM"节点
2. 节点名称：参数提取
3. **节点ID**：`parameter_extract`
4. 模型选择：GPT-4
5. 提示词：复制"功能点参数提取节点提示词"内容
6. **输入变量配置**：
   - **从迭代结果解析节点获取**：`function_info`：`{{#iteration_parse.result.parsed_results[0]#}}`（传入解析后的功能点，包含name、description、type、fields）
   - 如果使用了功能点识别节点：`function_info`：`{{#function_point_identify#}}`（传入功能点识别结果）
7. **输出格式**：选择"JSON"
8. **输出变量**：自动生成 `det`、`ret`、`ftr` 变量
9. **后续使用**：在复杂度评估代码节点中引用 `{{#parameter_extract.det#}}` 等

**注意**：
- 参数提取节点会根据 `type`（"数据功能"或"交易功能"）和 `fields` 数组自动提取参数
- DET = fields数组的长度
- RET（数据功能）和FTR（交易功能）由LLM根据功能描述判断

**方案B：使用代码节点直接计算参数（可选，如果只需要简单计算）**

如果迭代结果解析节点的输出包含 `fields` 字段（如 `{"function_name": "...", "function_description": "...", "type_category": "数据功能", "fields": [...]}`），可以直接使用代码节点计算参数：

1. 添加"代码"节点
2. 节点名称：参数计算
3. **节点ID**：`parameter_calculate`
4. **输入变量**（在节点设置中配置）：
   - `function_data`：`{{#iteration_parse.result.parsed_results[0]#}}`
5. 代码内容（Dify格式）：
```python
def main(function_data) -> dict:
    import json
    
    # 如果function_data是字符串，解析为字典
    if isinstance(function_data, str):
        function_data = json.loads(function_data)
    
    # 提取字段
    fields = function_data.get('fields', [])
    type_category = function_data.get('type_category', '')
    
    # 计算DET（数据元素类型）：字段数量
    det = len(fields) if isinstance(fields, list) else 0
    
    # 根据类型分类判断RET或FTR
    # 数据功能：需要RET（记录元素类型），默认设为1（单个逻辑文件）
    # 交易功能：需要FTR（文件引用类型），默认设为1（引用一个文件）
    ret = None
    ftr = None
    
    if type_category == "数据功能":
        ret = 1  # 默认值，可以根据实际情况调整
    elif type_category == "交易功能":
        ftr = 1  # 默认值，可以根据实际情况调整
    
    # 返回结果
    return {
        "det": det,
        "ret": ret,
        "ftr": ftr,
        "type_category": type_category,
        "fields_count": det
    }
```
6. **输出变量**：`det`、`ret`、`ftr`、`type_category`、`fields_count`

**注意**：
- 如果迭代节点直接输出 `{"functions": [{"name": "...", "description": "...", "type": "数据功能", "fields": [...]}]}` 格式，迭代结果解析节点会自动提取并转换为标准格式
- DET可以直接从 `fields` 数组的长度计算
- RET和FTR需要根据 `type_category`（"数据功能"或"交易功能"）来判断，默认值可以根据实际情况调整

### 步骤7：添加代码节点（复杂度评估）
1. 添加"代码"节点
2. 节点名称：复杂度评估
3. **节点ID**：`complexity_evaluate`
4. **输入变量**（在节点设置中配置）：
   - `fp_type`：`{{#function_point_identify.type#}}` 或 `{{#iteration_parse.function_points[0].type#}}`
   - `det`：`{{#parameter_extract.det#}}`
   - `ret`：`{{#parameter_extract.ret#}}`（数据功能需要）
   - `ftr`：`{{#parameter_extract.ftr#}}`（交易功能需要）
   - `function_name`：`{{#json_parse.functions[0].name#}}`
   - `function_description`：`{{#json_parse.functions[0].description#}}`
5. 代码内容（Dify格式）：
```python
def main(fp_type: str, det: int, ret: int = None, ftr: int = None, 
         function_name: str = "", function_description: str = "") -> dict:
    from src.fpa_core.complexity import ComplexityEvaluator
    from src.models.fpa_models import FunctionPoint, FunctionPointType
    
    # 根据功能点类型创建对象
    fp_type_map = {
        "ILF": FunctionPointType.ILF,
        "EIF": FunctionPointType.EIF,
        "EI": FunctionPointType.EI,
        "EO": FunctionPointType.EO,
        "EQ": FunctionPointType.EQ
    }
    fp_type_enum = fp_type_map.get(fp_type)
    
    if not fp_type_enum:
        return {"error": f"未知的功能点类型: {fp_type}"}
    
    # 创建功能点对象
    if fp_type_enum in [FunctionPointType.ILF, FunctionPointType.EIF]:
        if ret is None:
            return {"error": f"{fp_type}类型必须提供ret参数"}
        function_point = FunctionPoint(
            type=fp_type_enum,
            name=function_name,
            description=function_description,
            det=det,
            ret=ret
        )
    else:
        if ftr is None:
            return {"error": f"{fp_type}类型必须提供ftr参数"}
        function_point = FunctionPoint(
            type=fp_type_enum,
            name=function_name,
            description=function_description,
            det=det,
            ftr=ftr
        )
    
    # 评估复杂度
    evaluator = ComplexityEvaluator()
    complexity = evaluator.evaluate(function_point)
    
    # 返回结果（注意：输出变量名需要在返回值中声明）
    return {
        "complexity": complexity.value,
        "function_point": function_point.dict()
    }
```
6. **输出变量**：`complexity`、`function_point`
7. **后续引用**：`{{#complexity_evaluate.complexity#}}`

### 步骤8：添加代码节点（UFP计算）
1. 添加"代码"节点
2. 节点名称：UFP计算
3. **节点ID**：`ufp_calculate`
4. **输入变量**（在节点设置中配置）：
   - `function_points_data`：`{{#complexity_evaluate.function_point#}}` 或 `{{#iteration_parse.function_points#}}`
   - 如果有多个功能点，需要先收集所有功能点
5. 代码内容（Dify格式）：
```python
def main(function_points_data) -> dict:
    from src.fpa_core.function_point import FunctionPointCalculator
    from src.models.fpa_models import FunctionPoint
    import json
    
    # 处理输入数据
    if isinstance(function_points_data, str):
        function_points_data = json.loads(function_points_data)
    
    # 确保是列表
    if not isinstance(function_points_data, list):
        function_points_data = [function_points_data]
    
    # 转换为FunctionPoint对象
    function_points = []
    for fp_data in function_points_data:
        if isinstance(fp_data, dict):
            function_points.append(FunctionPoint(**fp_data))
        elif isinstance(fp_data, str):
            fp_dict = json.loads(fp_data)
            function_points.append(FunctionPoint(**fp_dict))
    
    # 计算UFP
    calculator = FunctionPointCalculator()
    ufp = calculator.calculate_ufp(function_points)
    
    # 返回结果（注意：输出变量名需要在返回值中声明）
    return {
        "ufp": ufp,
        "function_points": [fp.dict() for fp in function_points],
        "count": len(function_points)
    }
```
6. **输出变量**：`ufp`、`function_points`、`count`
7. **后续引用**：`{{#ufp_calculate.ufp#}}`

### 步骤9：添加GSC评估节点
1. 添加"LLM"节点
2. 节点名称：GSC评估
3. **节点ID**：`gsc_assessment`
4. 模型选择：GPT-4
5. 提示词：复制"GSC评估节点提示词"内容
6. **输入变量**：
   - `project_info`：`{{#start.project_info#}}`
7. **输出格式**：选择"JSON"
8. **输出变量**：自动生成 `scores`、`reasons` 变量
9. **后续引用**：`{{#gsc_assessment.scores#}}`

### 步骤10：添加代码节点（TCF计算）
1. 添加"代码"节点
2. 节点名称：TCF计算
3. **节点ID**：`tcf_calculate`
4. **输入变量**（在节点设置中配置）：
   - `gsc_scores`：`{{#gsc_assessment.scores#}}` 或 `{{#gsc_assessment.text#}}`（如果输出是text格式）
5. 代码内容（Dify格式）：
```python
def main(gsc_scores) -> dict:
    from src.fpa_core.function_point import FunctionPointCalculator
    from src.models.fpa_models import GSCAssessment
    import json
    
    # 处理输入数据
    if isinstance(gsc_scores, str):
        # 如果是JSON字符串，先解析
        try:
            gsc_scores = json.loads(gsc_scores)
        except:
            # 如果解析失败，可能是text字段中的JSON
            pass
    
    # 如果gsc_scores是字典且包含text字段
    if isinstance(gsc_scores, dict) and 'text' in gsc_scores:
        gsc_scores = json.loads(gsc_scores['text'])
    
    # 创建GSC评估对象
    gsc = GSCAssessment(**gsc_scores)
    
    # 计算TCF
    calculator = FunctionPointCalculator()
    tcf = calculator.calculate_tcf(gsc)
    
    # 返回结果（注意：输出变量名需要在返回值中声明）
    return {
        "tcf": tcf,
        "gsc_total_score": gsc.total_score,
        "gsc": gsc.dict()
    }
```
6. **输出变量**：`tcf`、`gsc_total_score`、`gsc`
7. **后续引用**：`{{#tcf_calculate.tcf#}}`

### 步骤11：添加代码节点（工作量计算）
1. 添加"代码"节点
2. 节点名称：工作量计算
3. **节点ID**：`effort_calculate`
4. **输入变量**（在节点设置中配置）：
   - `ufp`：`{{#ufp_calculate.ufp#}}`
   - `tcf`：`{{#tcf_calculate.tcf#}}`
   - `productivity_rate`：`{{#start.productivity_rate#}}`
5. 代码内容（Dify格式）：
```python
def main(ufp: float, tcf: float, productivity_rate: float = 0.5) -> dict:
    from src.fpa_core.function_point import FunctionPointCalculator
    
    calculator = FunctionPointCalculator()
    
    # 计算AFP和工作量
    afp = calculator.calculate_afp(ufp, tcf)
    effort = calculator.calculate_effort(afp, productivity_rate)
    
    # 返回结果（注意：输出变量名需要在返回值中声明）
    return {
        "ufp": ufp,
        "tcf": tcf,
        "afp": afp,
        "productivity_rate": productivity_rate,
        "estimated_effort": effort,
        "estimated_effort_months": round(effort / 22, 2)  # 转换为月
    }
```
6. **输出变量**：`ufp`、`tcf`、`afp`、`estimated_effort`、`estimated_effort_months`
7. **后续引用**：`{{#effort_calculate.estimated_effort#}}`

### 步骤12：添加报告生成节点
1. 添加"LLM"节点
2. 节点名称：报告生成
3. **节点ID**：`report_generation`
4. 模型选择：GPT-4
5. 提示词：复制"报告生成节点提示词"内容
6. **输入变量组合**：
   ```
   项目名称：{{#start.project_name#}}
   功能点清单：{{#ufp_calculate.function_points#}}
   UFP值：{{#ufp_calculate.ufp#}}
   TCF值：{{#tcf_calculate.tcf#}}
   AFP值：{{#effort_calculate.afp#}}
   预估工作量：{{#effort_calculate.estimated_effort#}}人日
   ```
   或者创建一个组合变量：
   ```
   {{#start.project_name#}}
   {{#ufp_calculate.ufp#}}
   {{#tcf_calculate.tcf#}}
   {{#effort_calculate.afp#}}
   {{#effort_calculate.estimated_effort#}}
   ```
7. **输出格式**：选择"文本"或"Markdown"
8. **输出变量**：自动生成 `text` 或 `output` 变量
9. **最终输出**：`{{#report_generation.text#}}`

### 步骤13：连接节点
按照以下顺序连接节点：

**如果需求解析节点输出text格式**：
```
开始 → 需求解析 → JSON解析 → 功能点识别 → 参数提取 → 复杂度评估 → UFP计算 
       ↓
      GSC评估 → TCF计算 → 工作量计算 → 报告生成 → 结束
```

**如果需求解析节点直接输出JSON**：
```
开始 → 需求解析 → 功能点识别 → 参数提取 → 复杂度评估 → UFP计算 
       ↓
      GSC评估 → TCF计算 → 工作量计算 → 报告生成 → 结束
```

**节点连接说明**：
- 开始节点输出：`requirement_document`、`project_info`、`productivity_rate`
- 需求解析节点：输入 `{{#start.requirement_document#}}`，输出 `functions`
- 功能点识别节点：输入 `{{#requirement_parse.functions#}}`，输出 `type`、`reason`
- 参数提取节点：输入 `{{#function_point_identify#}}`，输出 `det`、`ret`、`ftr`
- 复杂度评估节点：输入 `{{#function_point_identify.type#}}`、`{{#parameter_extract.det#}}` 等，输出 `complexity`
- UFP计算节点：输入 `{{#complexity_evaluate.function_point#}}`，输出 `ufp`
- GSC评估节点：输入 `{{#start.project_info#}}`，输出 `scores`
- TCF计算节点：输入 `{{#gsc_assessment.scores#}}`，输出 `tcf`
- 工作量计算节点：输入 `{{#ufp_calculate.ufp#}}`、`{{#tcf_calculate.tcf#}}` 等，输出 `estimated_effort`
- 报告生成节点：输入组合多个节点的输出，输出 `text`

---

## 注意事项

1. **变量引用格式**：
   - Dify使用 `{{variable}}` 引用当前节点的输入变量
   - 使用 `{{#node_id.variable#}}` 引用其他节点的输出变量

2. **JSON输出**：
   - 确保LLM节点配置了JSON输出格式
   - 在提示词中明确要求JSON格式输出

3. **代码节点**：
   - 确保代码节点可以访问项目代码
   - 或者将核心计算逻辑打包为Python包并安装

4. **错误处理**：
   - 建议在每个代码节点中添加try-except错误处理
   - 在LLM节点中要求输出有效的JSON格式

5. **测试**：
   - 先用简单的测试数据验证每个节点
   - 逐步连接节点并测试完整流程
