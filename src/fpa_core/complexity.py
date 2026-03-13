"""
复杂度评估模块
根据IFPUG标准评估功能点的复杂度
"""

from typing import Optional
from ..models.fpa_models import FunctionPointType, ComplexityLevel, FunctionPoint


class ComplexityEvaluator:
    """复杂度评估器（策略模式）"""
    
    # 数据功能复杂度矩阵（ILF/EIF）
    # 矩阵索引：[RET范围][DET范围]
    DATA_COMPLEXITY_MATRIX = {
        (1, 1): {  # RET = 1
            (1, 19): ComplexityLevel.LOW,
            (20, 50): ComplexityLevel.LOW,
            (51, float('inf')): ComplexityLevel.MEDIUM,
        },
        (2, 5): {  # RET = 2-5
            (1, 19): ComplexityLevel.LOW,
            (20, 50): ComplexityLevel.MEDIUM,
            (51, float('inf')): ComplexityLevel.HIGH,
        },
        (6, float('inf')): {  # RET >= 6
            (1, 19): ComplexityLevel.MEDIUM,
            (20, 50): ComplexityLevel.HIGH,
            (51, float('inf')): ComplexityLevel.HIGH,
        },
    }
    
    # 交易功能复杂度矩阵（EI/EO/EQ）
    # 矩阵索引：[FTR范围][DET范围]
    TRANSACTION_COMPLEXITY_MATRIX = {
        (0, 1): {  # FTR = 0-1
            (1, 15): ComplexityLevel.LOW,
            (16, 19): ComplexityLevel.LOW,
            (20, float('inf')): ComplexityLevel.MEDIUM,
        },
        (2, 2): {  # FTR = 2
            (1, 15): ComplexityLevel.LOW,
            (16, 19): ComplexityLevel.MEDIUM,
            (20, float('inf')): ComplexityLevel.HIGH,
        },
        (3, float('inf')): {  # FTR >= 3
            (1, 15): ComplexityLevel.MEDIUM,
            (16, 19): ComplexityLevel.HIGH,
            (20, float('inf')): ComplexityLevel.HIGH,
        },
    }
    
    
    @classmethod
    def evaluate_data_complexity(cls, det: int, ret: int) -> ComplexityLevel:
        """
        评估数据功能复杂度（ILF/EIF）
        
        Args:
            det: 数据元素类型数
            ret: 记录元素类型数
            
        Returns:
            复杂度等级
        """
        # 查找RET范围
        ret_range = None
        for (start, end) in cls.DATA_COMPLEXITY_MATRIX.keys():
            if end == float('inf'):
                if start <= ret:
                    ret_range = (start, end)
                    break
            else:
                if start <= ret <= end:
                    ret_range = (start, end)
                    break
        
        if not ret_range:
            raise ValueError(f"无效的RET值: {ret}")
        
        # 获取复杂度
        complexity_map = cls.DATA_COMPLEXITY_MATRIX[ret_range]
        
        # 查找DET范围并获取复杂度
        complexity = None
        for (start, end), comp in complexity_map.items():
            if end == float('inf'):
                if start <= det:
                    complexity = comp
                    break
            else:
                if start <= det <= end:
                    complexity = comp
                    break
        
        return complexity or ComplexityLevel.MEDIUM
    
    @classmethod
    def evaluate_transaction_complexity(cls, det: int, ftr: int) -> ComplexityLevel:
        """
        评估交易功能复杂度（EI/EO/EQ）
        
        Args:
            det: 数据元素类型数
            ftr: 文件引用类型数
            
        Returns:
            复杂度等级
        """
        # 查找FTR范围
        ftr_range = None
        for (start, end) in cls.TRANSACTION_COMPLEXITY_MATRIX.keys():
            if end == float('inf'):
                if start <= ftr:
                    ftr_range = (start, end)
                    break
            else:
                if start <= ftr <= end:
                    ftr_range = (start, end)
                    break
        
        if not ftr_range:
            raise ValueError(f"无效的FTR值: {ftr}")
        
        # 获取复杂度
        complexity_map = cls.TRANSACTION_COMPLEXITY_MATRIX[ftr_range]
        
        # 查找DET范围并获取复杂度
        complexity = None
        for (start, end), comp in complexity_map.items():
            if end == float('inf'):
                if start <= det:
                    complexity = comp
                    break
            else:
                if start <= det <= end:
                    complexity = comp
                    break
        
        return complexity or ComplexityLevel.MEDIUM
    
    @classmethod
    def evaluate(cls, function_point: FunctionPoint) -> ComplexityLevel:
        """
        评估功能点复杂度
        
        Args:
            function_point: 功能点对象
            
        Returns:
            复杂度等级
        """
        fp_type = function_point.type
        
        if fp_type in [FunctionPointType.ILF, FunctionPointType.EIF]:
            # 数据功能
            if function_point.ret is None:
                raise ValueError(f"{fp_type}类型必须提供ret参数")
            return cls.evaluate_data_complexity(function_point.det, function_point.ret)
        
        elif fp_type in [FunctionPointType.EI, FunctionPointType.EO, FunctionPointType.EQ]:
            # 交易功能
            if function_point.ftr is None:
                raise ValueError(f"{fp_type}类型必须提供ftr参数")
            return cls.evaluate_transaction_complexity(function_point.det, function_point.ftr)
        
        else:
            raise ValueError(f"未知的功能点类型: {fp_type}")
