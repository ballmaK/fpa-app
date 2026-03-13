"""
FastAPI接口端点
提供功能点分析的RESTful API
"""

from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ..models.fpa_models import (
    FunctionPoint,
    FunctionPointType,
    ComplexityLevel,
    GSCAssessment,
    ProjectAnalysis,
)
from ..fpa_core.function_point import FunctionPointCalculator
from ..fpa_core.complexity import ComplexityEvaluator

app = FastAPI(
    title="功能点分析API",
    description="基于IFPUG标准的功能点分析API",
    version="1.0.0"
)

calculator = FunctionPointCalculator()
evaluator = ComplexityEvaluator()


class FunctionPointCreate(BaseModel):
    """创建功能点请求"""
    type: FunctionPointType
    name: str
    description: str
    det: int
    ret: Optional[int] = None
    ftr: Optional[int] = None


class ProjectAnalysisCreate(BaseModel):
    """创建项目分析请求"""
    project_name: str
    function_points: List[FunctionPointCreate]
    gsc_assessment: Optional[GSCAssessment] = None
    productivity_rate: float = 0.5


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "功能点分析API",
        "version": "1.0.0"
    }


@app.post("/function-points/evaluate", response_model=FunctionPoint)
async def evaluate_function_point(fp: FunctionPointCreate):
    """
    评估单个功能点的复杂度
    
    Args:
        fp: 功能点创建请求
        
    Returns:
        评估后的功能点（包含复杂度和加权值）
    """
    try:
        function_point = FunctionPoint(**fp.dict())
        complexity = evaluator.evaluate(function_point)
        function_point.complexity = complexity
        
        weight = calculator.calculate_weight(function_point.type, complexity)
        function_point.weight = weight
        
        return function_point
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/projects/analyze", response_model=ProjectAnalysis)
async def analyze_project(project: ProjectAnalysisCreate):
    """
    分析项目并计算工作量
    
    Args:
        project: 项目分析请求
        
    Returns:
        项目分析结果
    """
    try:
        # 转换功能点
        function_points = [
            FunctionPoint(**fp.dict())
            for fp in project.function_points
        ]
        
        # 创建项目分析对象
        project_analysis = ProjectAnalysis(
            project_name=project.project_name,
            function_points=function_points,
            gsc_assessment=project.gsc_assessment,
            productivity_rate=project.productivity_rate
        )
        
        # 执行分析
        result = calculator.analyze_project(project_analysis)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ufp/calculate")
async def calculate_ufp(function_points: List[FunctionPoint]):
    """
    计算未调整功能点（UFP）
    
    Args:
        function_points: 功能点列表
        
    Returns:
        UFP值
    """
    try:
        ufp = calculator.calculate_ufp(function_points)
        return {"ufp": ufp}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/tcf/calculate")
async def calculate_tcf(gsc_assessment: GSCAssessment):
    """
    计算技术复杂度调整因子（TCF）
    
    Args:
        gsc_assessment: GSC评估对象
        
    Returns:
        TCF值
    """
    try:
        tcf = calculator.calculate_tcf(gsc_assessment)
        return {"tcf": tcf}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/effort/calculate")
async def calculate_effort(
    afp: float,
    productivity_rate: float = 0.5
):
    """
    计算预估工作量
    
    Args:
        afp: 调整后功能点
        productivity_rate: 生产定额（FP/人日）
        
    Returns:
        工作量（人日）
    """
    try:
        effort = calculator.calculate_effort(afp, productivity_rate)
        return {
            "afp": afp,
            "productivity_rate": productivity_rate,
            "estimated_effort": effort
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
