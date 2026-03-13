# 系统架构设计文档

## 一、整体架构图

```mermaid
graph TB
    subgraph "用户交互层"
        A[Dify智能体界面]
        B[API接口]
    end
    
    subgraph "工作流编排层"
        C[需求解析节点]
        D[功能点识别节点]
        E[复杂度评估节点]
        F[UFP计算节点]
        G[GSC评估节点]
        H[TCF计算节点]
        I[工作量计算节点]
        J[报告生成节点]
    end
    
    subgraph "核心计算引擎"
        K[复杂度评估器]
        L[功能点计算器]
    end
    
    subgraph "数据模型层"
        M[功能点模型]
        N[GSC评估模型]
        O[项目分析模型]
    end
    
    A --> C
    B --> K
    B --> L
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    E --> K
    F --> L
    I --> L
    K --> M
    L --> M
    L --> N
    L --> O
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style K fill:#fff9c4
    style L fill:#fff9c4
    style M fill:#c8e6c9
    style N fill:#c8e6c9
    style O fill:#c8e6c9
```

## 二、模块设计

### 2.1 核心模块架构

```mermaid
classDiagram
    class ComplexityEvaluator {
        +evaluate_data_complexity(det, ret) ComplexityLevel
        +evaluate_transaction_complexity(det, ftr) ComplexityLevel
        +evaluate(function_point) ComplexityLevel
    }
    
    class FunctionPointCalculator {
        +calculate_weight(fp_type, complexity) int
        +evaluate_and_calculate_weight(fp) int
        +calculate_ufp(function_points) float
        +calculate_tcf(gsc_assessment) float
        +calculate_afp(ufp, tcf) float
        +calculate_effort(afp, productivity_rate) float
        +analyze_project(project) ProjectAnalysis
    }
    
    class FunctionPoint {
        +id: str
        +type: FunctionPointType
        +name: str
        +description: str
        +det: int
        +ret: int
        +ftr: int
        +complexity: ComplexityLevel
        +weight: int
    }
    
    class GSCAssessment {
        +data_communications: int
        +distributed_data: int
        +performance: int
        +total_score: int
    }
    
    class ProjectAnalysis {
        +project_name: str
        +function_points: List[FunctionPoint]
        +ufp: float
        +tcf: float
        +afp: float
        +estimated_effort: float
    }
    
    ComplexityEvaluator --> FunctionPoint
    FunctionPointCalculator --> FunctionPoint
    FunctionPointCalculator --> GSCAssessment
    FunctionPointCalculator --> ProjectAnalysis
```

### 2.2 数据流图

```mermaid
sequenceDiagram
    participant User as 用户
    participant Dify as Dify平台
    participant API as API服务
    participant Core as 核心引擎
    participant Model as 数据模型
    
    User->>Dify: 输入需求文档
    Dify->>Dify: 需求解析
    Dify->>Dify: 功能点识别
    Dify->>API: 调用复杂度评估
    API->>Core: evaluate_complexity()
    Core->>Model: 创建FunctionPoint
    Model-->>Core: 返回FunctionPoint
    Core-->>API: 返回复杂度
    API-->>Dify: 返回结果
    Dify->>API: 调用UFP计算
    API->>Core: calculate_ufp()
    Core-->>API: 返回UFP
    Dify->>Dify: GSC评估
    Dify->>API: 调用TCF计算
    API->>Core: calculate_tcf()
    Core-->>API: 返回TCF
    Dify->>API: 调用工作量计算
    API->>Core: calculate_effort()
    Core-->>API: 返回工作量
    Dify->>Dify: 生成报告
    Dify-->>User: 返回分析报告
```

## 三、设计模式应用

### 3.1 策略模式（Strategy Pattern）

**应用场景**：复杂度评估

```mermaid
classDiagram
    class ComplexityStrategy {
        <<interface>>
        +evaluate(det, param) ComplexityLevel
    }
    
    class DataComplexityStrategy {
        +evaluate(det, ret) ComplexityLevel
    }
    
    class TransactionComplexityStrategy {
        +evaluate(det, ftr) ComplexityLevel
    }
    
    class ComplexityEvaluator {
        -strategy: ComplexityStrategy
        +evaluate(function_point) ComplexityLevel
    }
    
    ComplexityStrategy <|.. DataComplexityStrategy
    ComplexityStrategy <|.. TransactionComplexityStrategy
    ComplexityEvaluator --> ComplexityStrategy
```

**实现说明**：
- `ComplexityEvaluator`作为上下文，根据功能点类型选择不同的评估策略
- 数据功能使用`evaluate_data_complexity`
- 交易功能使用`evaluate_transaction_complexity`

### 3.2 单例模式（Singleton Pattern）

**应用场景**：功能点计算器

```python
# FunctionPointCalculator使用单例模式确保全局唯一实例
calculator = FunctionPointCalculator()
```

### 3.3 工厂模式（Factory Pattern）

**应用场景**：功能点对象创建

通过Pydantic模型自动验证和创建功能点对象，确保数据有效性。

## 四、关键算法

### 4.1 复杂度评估算法

```mermaid
flowchart TD
    A[输入功能点] --> B{功能点类型}
    B -->|数据功能| C[获取DET和RET]
    B -->|交易功能| D[获取DET和FTR]
    C --> E[查找RET范围]
    E --> F[查找DET范围]
    F --> G[匹配复杂度矩阵]
    D --> H[查找FTR范围]
    H --> I[查找DET范围]
    I --> J[匹配复杂度矩阵]
    G --> K[返回复杂度等级]
    J --> K
    
    style A fill:#e1f5ff
    style K fill:#c8e6c9
```

### 4.2 功能点计算流程

```mermaid
flowchart LR
    A[功能点列表] --> B[遍历功能点]
    B --> C{是否已评估复杂度}
    C -->|否| D[评估复杂度]
    C -->|是| E[获取加权值]
    D --> E
    E --> F[累加加权值]
    F --> G{是否还有功能点}
    G -->|是| B
    G -->|否| H[返回UFP]
    
    style A fill:#e1f5ff
    style H fill:#c8e6c9
```

## 五、扩展性设计

### 5.1 插件化设计

系统支持通过插件扩展：
- 自定义复杂度评估规则
- 自定义加权值表
- 自定义工作量转换公式

### 5.2 数据持久化

未来可扩展：
- 数据库存储（SQLite/PostgreSQL）
- 历史数据分析
- 生产定额自动校准

### 5.3 多算法支持

支持扩展：
- COCOMO模型
- 专家判断法
- 类比估算法

## 六、性能优化

1. **缓存机制**：复杂度评估结果缓存
2. **批量处理**：支持批量功能点评估
3. **异步处理**：API支持异步请求

## 七、安全性设计

1. **输入验证**：Pydantic模型自动验证
2. **参数范围检查**：DET、RET、FTR范围验证
3. **错误处理**：完善的异常处理机制
