"""
功能点计算模块
计算UFP、TCF、AFP和工作量
"""

from typing import List
from ..models.fpa_models import (
    FunctionPoint,
    FunctionPointType,
    ComplexityLevel,
    GSCAssessment,
    ProjectAnalysis,
)
from .complexity import ComplexityEvaluator


class FunctionPointCalculator:
    """功能点计算器（单例模式）"""
    
    # 加权值表
    WEIGHT_TABLE = {
        FunctionPointType.ILF: {
            ComplexityLevel.LOW: 7,
            ComplexityLevel.MEDIUM: 10,
            ComplexityLevel.HIGH: 15,
        },
        FunctionPointType.EIF: {
            ComplexityLevel.LOW: 5,
            ComplexityLevel.MEDIUM: 7,
            ComplexityLevel.HIGH: 10,
        },
        FunctionPointType.EI: {
            ComplexityLevel.LOW: 3,
            ComplexityLevel.MEDIUM: 4,
            ComplexityLevel.HIGH: 6,
        },
        FunctionPointType.EO: {
            ComplexityLevel.LOW: 4,
            ComplexityLevel.MEDIUM: 5,
            ComplexityLevel.HIGH: 7,
        },
        FunctionPointType.EQ: {
            ComplexityLevel.LOW: 3,
            ComplexityLevel.MEDIUM: 4,
            ComplexityLevel.HIGH: 6,
        },
    }
    
    def __init__(self):
        self.complexity_evaluator = ComplexityEvaluator()
    
    def calculate_weight(self, fp_type: FunctionPointType, complexity: ComplexityLevel) -> int:
        """
        根据功能点类型和复杂度获取加权值
        
        Args:
            fp_type: 功能点类型
            complexity: 复杂度等级
            
        Returns:
            加权值
        """
        return self.WEIGHT_TABLE[fp_type][complexity]
    
    def evaluate_and_calculate_weight(self, function_point: FunctionPoint) -> int:
        """
        评估复杂度并计算加权值
        
        Args:
            function_point: 功能点对象
            
        Returns:
            加权值
        """
        # 评估复杂度
        complexity = self.complexity_evaluator.evaluate(function_point)
        function_point.complexity = complexity
        
        # 计算加权值
        weight = self.calculate_weight(function_point.type, complexity)
        function_point.weight = weight
        
        return weight
    
    def calculate_ufp(self, function_points: List[FunctionPoint]) -> float:
        """
        计算未调整功能点（UFP）
        
        Args:
            function_points: 功能点列表
            
        Returns:
            UFP值
        """
        total_ufp = 0.0
        
        for fp in function_points:
            # 如果还没有评估复杂度，先评估
            if fp.complexity is None or fp.weight is None:
                self.evaluate_and_calculate_weight(fp)
            
            total_ufp += fp.weight
        
        return total_ufp
    
    def calculate_tcf(self, gsc_assessment: GSCAssessment) -> float:
        """
        计算技术复杂度调整因子（TCF）
        
        TCF = 0.65 + (0.01 × ΣGSC)
        
        Args:
            gsc_assessment: GSC评估对象
            
        Returns:
            TCF值
        """
        total_gsc = gsc_assessment.total_score
        tcf = 0.65 + (0.01 * total_gsc)
        return round(tcf, 2)
    
    def calculate_afp(self, ufp: float, tcf: float) -> float:
        """
        计算调整后功能点（AFP）
        
        AFP = UFP × TCF
        
        Args:
            ufp: 未调整功能点
            tcf: 技术复杂度调整因子
            
        Returns:
            AFP值
        """
        return round(ufp * tcf, 2)
    
    def calculate_effort(
        self,
        afp: float,
        productivity_rate: float = 0.5
    ) -> float:
        """
        计算预估工作量（人日）
        
        工作量 = AFP ÷ 生产定额
        
        Args:
            afp: 调整后功能点
            productivity_rate: 生产定额（FP/人日），默认0.5
            
        Returns:
            工作量（人日）
        """
        if productivity_rate <= 0:
            raise ValueError("生产定额必须大于0")
        
        effort = afp / productivity_rate
        return round(effort, 2)
    
    def analyze_project(self, project_analysis: ProjectAnalysis) -> ProjectAnalysis:
        """
        完整分析项目
        
        Args:
            project_analysis: 项目分析对象
            
        Returns:
            更新后的项目分析对象
        """
        # 1. 计算UFP
        ufp = self.calculate_ufp(project_analysis.function_points)
        project_analysis.ufp = ufp
        
        # 2. 计算TCF（如果有GSC评估）
        if project_analysis.gsc_assessment:
            tcf = self.calculate_tcf(project_analysis.gsc_assessment)
            project_analysis.tcf = tcf
            
            # 3. 计算AFP
            afp = self.calculate_afp(ufp, tcf)
            project_analysis.afp = afp
            
            # 4. 计算工作量
            effort = self.calculate_effort(afp, project_analysis.productivity_rate)
            project_analysis.estimated_effort = effort
        else:
            # 如果没有GSC评估，只计算UFP
            project_analysis.afp = ufp
            effort = self.calculate_effort(ufp, project_analysis.productivity_rate)
            project_analysis.estimated_effort = effort
        
        return project_analysis
