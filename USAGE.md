# 使用指南

## 一、系统原理

### 1.1 功能点分析流程

```mermaid
flowchart LR
    A[需求文档] --> B[识别功能点]
    B --> C[评估复杂度]
    C --> D[计算UFP]
    D --> E[评估GSC]
    E --> F[计算TCF]
    F --> G[计算AFP]
    G --> H[转换工作量]
    
    style A fill:#e1f5ff
    style H fill:#c8e6c9
    style D fill:#fff9c4
    style G fill:#fff9c4
```

### 1.2 核心计算公式

**未调整功能点（UFP）：**
```
UFP = Σ(功能点数量 × 对应复杂度加权值)
```

**技术复杂度调整因子（TCF）：**
```
TCF = 0.65 + (0.01 × ΣGSC)
```

**调整后功能点（AFP）：**
```
AFP = UFP × TCF
```

**工作量预估：**
```
工作量(人日) = AFP ÷ 生产定额(FP/人日)
```

## 二、执行步骤

### 步骤1：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤2：启动API服务

```bash
python main.py
```

服务将在 `http://localhost:8000` 启动

### 步骤3：使用API接口

#### 3.1 评估单个功能点

```python
import requests

url = "http://localhost:8000/function-points/evaluate"
data = {
    "type": "ILF",
    "name": "用户表",
    "description": "用户基本信息表",
    "det": 10,
    "ret": 1
}

response = requests.post(url, json=data)
print(response.json())
```

#### 3.2 完整项目分析

```python
import requests

url = "http://localhost:8000/projects/analyze"
data = {
    "project_name": "用户管理系统",
    "function_points": [
        {
            "type": "ILF",
            "name": "用户表",
            "description": "用户基本信息",
            "det": 8,
            "ret": 1
        },
        {
            "type": "EI",
            "name": "用户注册",
            "description": "用户注册功能",
            "det": 6,
            "ftr": 1
        }
    ],
    "gsc_assessment": {
        "data_communications": 2,
        "distributed_data": 1,
        "performance": 2,
        "heavily_used_config": 1,
        "transaction_rate": 1,
        "online_data_entry": 2,
        "end_user_efficiency": 2,
        "online_update": 1,
        "complex_processing": 1,
        "reusability": 1,
        "installation_ease": 1,
        "operational_ease": 1,
        "multiple_sites": 0,
        "facilitate_change": 1
    },
    "productivity_rate": 0.5
}

response = requests.post(url, json=data)
print(response.json())
```

### 步骤4：运行测试用例

```bash
pytest tests/test_fpa.py -v
```

## 三、Dify工作流配置

### 3.1 导入工作流

1. 登录Dify平台
2. 创建工作流
3. 导入 `src/workflow/workflow.json` 配置文件
4. 配置LLM模型（建议使用GPT-4）

### 3.2 配置提示词

在Dify工作流中，将以下提示词模板配置到对应节点：

- **需求解析节点**：使用 `src/workflow/prompts.py` 中的 `REQUIREMENT_PARSE_PROMPT`
- **功能点识别节点**：使用 `FUNCTION_POINT_IDENTIFY_PROMPT`
- **GSC评估节点**：使用 `GSC_ASSESSMENT_PROMPT`
- **报告生成节点**：使用 `REPORT_GENERATION_PROMPT`

### 3.3 配置代码节点

在Dify工作流的代码节点中，需要导入以下模块：

```python
from src.fpa_core.complexity import ComplexityEvaluator
from src.fpa_core.function_point import FunctionPointCalculator
from src.models.fpa_models import FunctionPoint, GSCAssessment
```

## 四、测试用例示例

### 案例1：简单项目（用户管理系统）

**输入：**
- ILF：用户表（DET=8, RET=1）
- EI：用户注册（DET=6, FTR=1）
- EQ：用户查询（DET=5, FTR=1）

**预期结果：**
- UFP = 13（7+3+3）
- TCF = 0.79（假设GSC总分14）
- AFP = 10.27
- 工作量 = 20.54人日（生产定额0.5）

### 案例2：中等项目（电商系统）

**输入：**
- ILF：商品表（DET=25, RET=2）
- ILF：订单表（DET=30, RET=3）
- EI：下单（DET=15, FTR=2）
- EO：订单报表（DET=18, FTR=2）
- EQ：商品查询（DET=10, FTR=1）

**预期结果：**
- UFP = 31（10+10+3+5+3）
- TCF = 0.99（假设GSC总分34）
- AFP = 30.69
- 工作量 = 76.73人日（生产定额0.4）

### 案例3：大型项目（电商平台）

**输入：**
- 10个功能点（3个ILF，1个EIF，2个EI，2个EO，2个EQ）
- 高复杂度配置

**预期结果：**
- UFP = 73
- TCF = 1.08（假设GSC总分43）
- AFP = 78.84
- 工作量 = 262.8人日（生产定额0.3）

## 五、注意事项

1. **功能点类型选择**：
   - ILF：应用内部维护的数据
   - EIF：外部应用维护的数据
   - EI：数据输入功能
   - EO：数据输出功能（含处理逻辑）
   - EQ：数据查询功能（不含处理逻辑）

2. **复杂度评估**：
   - 数据功能：根据DET和RET评估
   - 交易功能：根据DET和FTR评估

3. **生产定额设置**：
   - 简单项目：0.5-1.0 FP/人日
   - 中等项目：0.3-0.5 FP/人日
   - 复杂项目：0.2-0.3 FP/人日

4. **GSC评估**：
   - 每项评分0-5分
   - 根据项目实际情况客观评估
   - 避免过度评分

## 六、常见问题

### Q1：如何确定功能点类型？
A：根据IFPUG标准判断：
- 如果是数据存储，判断是ILF还是EIF
- 如果是数据操作，判断是EI、EO还是EQ

### Q2：复杂度如何评估？
A：使用系统提供的复杂度评估器，根据DET、RET、FTR参数自动计算。

### Q3：生产定额如何设置？
A：根据项目历史数据或行业标准设置，建议从保守值开始。

### Q4：GSC评估是否必须？
A：不是必须的，但建议进行评估以获得更准确的工作量预估。
