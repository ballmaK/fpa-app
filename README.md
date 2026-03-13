# 功能点分析智能体（Function Point Analysis Agent）

基于IFPUG标准的功能点分析智能体，用于预估软件开发工作量。

## 项目概述

本项目是一个基于Dify平台的智能体系统，通过IFPUG（国际功能点用户组）标准的功能点分析方法，自动评估软件开发项目的规模和工作量。

## 核心功能

1. **功能点识别**：自动识别和分类5类基本功能点
2. **复杂度评估**：基于DET、RET、FTR参数评估复杂度
3. **工作量预估**：计算调整后功能点并转换为工作量
4. **报告生成**：生成详细的分析报告

## 技术架构

- **平台**：Dify
- **语言**：Python
- **标准**：IFPUG功能点分析方法

## 目录结构

```
FunctionPointAnalysisAgent/
├── README.md                 # 项目说明
├── DESIGN.md                 # 详细设计方案
├── ARCHITECTURE.md           # 架构设计文档
├── USAGE.md                  # 使用指南
├── SUMMARY.md                # 设计方案总结
├── requirements.txt          # Python依赖
├── main.py                   # 主程序入口
├── src/                      # 源代码目录
│   ├── __init__.py
│   ├── fpa_core/            # 核心功能点计算模块
│   │   ├── __init__.py
│   │   ├── function_point.py
│   │   └── complexity.py
│   ├── workflow/            # Dify工作流配置
│   │   ├── __init__.py
│   │   ├── workflow.json
│   │   ├── prompts.py       # Python格式提示词
│   │   ├── dify_prompts.md  # Dify界面提示词（Markdown格式）
│   │   └── dify_prompts.txt # Dify界面提示词（纯文本格式）
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   └── fpa_models.py
│   └── api/                 # API接口
│       ├── __init__.py
│       └── endpoints.py
├── tests/                   # 测试用例
│   ├── __init__.py
│   └── test_fpa.py
└── examples/                # 使用示例
    └── example_usage.py
```

## 快速开始

### 方式一：使用API

1. 安装依赖：`pip install -r requirements.txt`
2. 启动API服务：`python main.py`
3. 访问API文档：`http://localhost:8000/docs`

### 方式二：使用Dify工作流

1. 登录Dify平台
2. 创建工作流
3. 复制 `src/workflow/dify_prompts.md` 或 `dify_prompts.txt` 中的提示词到对应节点
4. 配置变量引用和节点连接
5. 运行工作流

**提示词文件说明**：
- `dify_prompts.md`：包含详细的配置指南和所有提示词
- `dify_prompts.txt`：纯文本格式，方便直接复制提示词内容

## 参考资料

- [IFPUG官方文档](https://www.ifpug.org/)
- [功能点分析方法指南](https://www.bscea.org/)
