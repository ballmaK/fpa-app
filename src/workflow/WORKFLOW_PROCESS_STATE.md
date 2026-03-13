# 工作流过程状态输出说明

评估流程较长时，可在关键节点完成后立即向用户输出当前过程状态，避免长时间无反馈。

---

## 一、过程状态结构约定

各关键节点统一输出（或由「过程状态输出」节点生成）以下结构，便于回复节点展示或最终报告汇总。

| 字段 | 类型 | 说明 |
|------|------|------|
| `process_state` | object | 当前步骤状态：`step_name`、`status`、`summary`、可选 `timestamp` |
| `status_message` | string | 可直接用于「回复」节点展示的一句说明文案 |

**`process_state` 示例：**

```json
{
  "step_name": "复杂度评估",
  "status": "done",
  "summary": {
    "ufp": 28,
    "function_point_count": 8,
    "errors_count": 0
  }
}
```

**`status_message` 示例：**

```
[复杂度评估] 已完成。识别功能点 8 个，当前 UFP = 28。
```

---

## 二、已支持过程状态的节点

以下节点在输出中**已自带** `status_message` 与 `process_state`，无需额外代码节点即可做中间回复：

| 节点 | 输出变量 | 可用的过程状态字段 |
|------|----------|--------------------|
| 复杂度评估 | 整节点输出 | `status_message`、`process_state` |
| UFP计算 | 整节点输出 | `status_message`、`process_state` |

下游「回复」节点可直接引用：`{{#复杂度评估.status_message#}}`、`{{#UFP计算.status_message#}}`。

---

## 三、在流程中插入“中间回复”的两种方式

### 方式 A：直接使用业务节点的 status_message（推荐）

在 **复杂度评估**、**UFP计算** 等节点后各接一个 **回复** 节点，回复内容引用该节点的 `status_message`。

```mermaid
flowchart LR
    subgraph 迭代
        A[功能点解析]
        B[结果处理]
    end
    C[复杂度评估]
    R1[回复：过程状态]
    D[UFP计算]
    R2[回复：过程状态]
    E[后续节点...]
    A --> B --> C
    C --> R1
    R1 --> D
    D --> R2
    R2 --> E
    style R1 fill:#c8e6c9
    style R2 fill:#c8e6c9
```

**操作步骤：**

1. 在「复杂度评估」后增加一个 **回复** 节点。
2. 回复内容填写：`{{#复杂度评估.status_message#}}`（或按你平台语法引用上一节点输出的 `status_message`）。
3. 在「UFP计算」后同样增加一个 **回复** 节点，内容：`{{#UFP计算.status_message#}}`。
4. 连接：复杂度评估 → 回复1 → UFP计算 → 回复2 → 后续节点。

这样每个关键步骤完成后会先发一条过程状态，再继续执行。

### 方式 B：使用统一的「过程状态输出」代码节点

若希望所有中间状态由同一逻辑格式化（例如统一加时间戳、统一文案风格），可在每个关键节点后先接一个 **代码节点** 再接 **回复** 节点。

1. **过程状态输出** 代码节点（内嵌代码见 `process_state_node_code.py`）  
   - 输入：`arg1` = 步骤名称（如 `"复杂度评估"`），`arg2` = 上一步输出（如 `复杂度评估` 的整节点输出）。  
   - 输出：`process_state`、`status_message`。

2. **回复** 节点内容引用：`{{#过程状态输出.status_message#}}`。

```mermaid
flowchart LR
    C[复杂度评估]
    P1[过程状态输出]
    R1[回复]
    D[UFP计算]
    P2[过程状态输出]
    R2[回复]
    C --> P1 --> R1 --> D --> P2 --> R2
    style P1 fill:#fff9c4
    style P2 fill:#fff9c4
```

---

## 四、建议的关键节点与回复时机

| 顺序 | 关键节点 | 建议在此节点后输出过程状态 |
|------|----------|----------------------------|
| 1 | 迭代（功能点解析 + 结果处理） | 可选：迭代结束后可加一条“功能点解析完成”的回复（若该节点有可读输出可接回复） |
| 2 | **复杂度评估** | 建议：回复「复杂度评估」的 `status_message` |
| 3 | **UFP计算** | 建议：回复「UFP计算」的 `status_message` |
| 4 | TCF/工作量计算 | 可选：若有类似节点，可同样增加 `status_message` 并在其后接回复 |
| 5 | 报告生成 / 结束 | 最终回复为完整报告 |

---

## 五、Dify 回复节点配置要点

- **回复** 节点需在「下一步」中仍连接后续业务节点（如 UFP计算、报告等），这样才会先发当前回复，再继续执行。
- 若平台限制「一个流程只能有一条回复」，则只能采用**在最终报告前汇总过程状态**：在各节点中把 `process_state` 写入一个累积变量，最后在报告节点或结束前用 LLM/代码节点拼成一段“过程状态”文字，与最终报告一起输出。

---

## 六、文件索引

| 文件 | 用途 |
|------|------|
| `complexity_evaluate_node_code.py` | 复杂度评估节点；已输出 `status_message`、`process_state` |
| `ufp_calculate_node_code.py` | UFP 计算节点；已输出 `status_message`、`process_state` |
| `process_state_node_code.py` | 通用「过程状态输出」代码节点；按步骤名和上一步输出生成 `process_state`、`status_message` |
