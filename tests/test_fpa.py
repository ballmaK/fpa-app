"""
功能点分析测试用例
包含10个测试案例
"""

import pytest
from src.models.fpa_models import (
    FunctionPoint,
    FunctionPointType,
    ComplexityLevel,
    GSCAssessment,
    ProjectAnalysis,
)
from src.fpa_core.complexity import ComplexityEvaluator
from src.fpa_core.function_point import FunctionPointCalculator


class TestComplexityEvaluator:
    """复杂度评估器测试"""
    
    def test_data_function_low_complexity(self):
        """测试数据功能低复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.ILF,
            name="用户表",
            description="用户基本信息表",
            det=10,
            ret=1
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.LOW
    
    def test_data_function_medium_complexity(self):
        """测试数据功能中复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.ILF,
            name="订单表",
            description="订单信息表",
            det=30,
            ret=3
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.MEDIUM
    
    def test_data_function_high_complexity(self):
        """测试数据功能高复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.ILF,
            name="复杂业务表",
            description="包含多个子表的复杂业务表",
            det=60,
            ret=8
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.HIGH
    
    def test_transaction_function_low_complexity(self):
        """测试交易功能低复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.EI,
            name="用户注册",
            description="用户注册功能",
            det=8,
            ftr=1
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.LOW
    
    def test_transaction_function_medium_complexity(self):
        """测试交易功能中复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.EO,
            name="报表生成",
            description="生成统计报表",
            det=18,
            ftr=2
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.MEDIUM
    
    def test_transaction_function_high_complexity(self):
        """测试交易功能高复杂度"""
        fp = FunctionPoint(
            type=FunctionPointType.EO,
            name="复杂报表",
            description="包含多表关联的复杂报表",
            det=25,
            ftr=4
        )
        complexity = ComplexityEvaluator.evaluate(fp)
        assert complexity == ComplexityLevel.HIGH


class TestFunctionPointCalculator:
    """功能点计算器测试"""
    
    def test_calculate_ufp_simple_project(self):
        """测试案例1：简单项目（用户管理系统）"""
        calculator = FunctionPointCalculator()
        
        function_points = [
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="用户表",
                description="用户基本信息",
                det=8,
                ret=1
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="用户注册",
                description="用户注册功能",
                det=6,
                ftr=1
            ),
            FunctionPoint(
                type=FunctionPointType.EQ,
                name="用户查询",
                description="查询用户信息",
                det=5,
                ftr=1
            ),
        ]
        
        ufp = calculator.calculate_ufp(function_points)
        assert ufp == 13.0  # 7 + 3 + 3
    
    def test_calculate_ufp_medium_project(self):
        """测试案例2：中等项目（电商系统核心功能）"""
        calculator = FunctionPointCalculator()
        
        function_points = [
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="商品表",
                description="商品信息表",
                det=25,
                ret=2
            ),
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="订单表",
                description="订单信息表",
                det=30,
                ret=3
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="下单",
                description="创建订单",
                det=15,
                ftr=2
            ),
            FunctionPoint(
                type=FunctionPointType.EO,
                name="订单报表",
                description="订单统计报表",
                det=18,
                ftr=2
            ),
            FunctionPoint(
                type=FunctionPointType.EQ,
                name="商品查询",
                description="查询商品信息",
                det=10,
                ftr=1
            ),
        ]
        
        ufp = calculator.calculate_ufp(function_points)
        # ILF(中) + ILF(中) + EI(低) + EO(中) + EQ(低)
        # 10 + 10 + 3 + 5 + 3 = 31
        assert ufp == 31.0
    
    def test_calculate_tcf(self):
        """测试案例3：TCF计算"""
        calculator = FunctionPointCalculator()
        
        gsc = GSCAssessment(
            data_communications=3,
            distributed_data=2,
            performance=4,
            heavily_used_config=2,
            transaction_rate=3,
            online_data_entry=4,
            end_user_efficiency=3,
            online_update=3,
            complex_processing=2,
            reusability=1,
            installation_ease=2,
            operational_ease=2,
            multiple_sites=1,
            facilitate_change=2
        )
        
        tcf = calculator.calculate_tcf(gsc)
        # TCF = 0.65 + 0.01 * 34 = 0.99
        assert tcf == 0.99
    
    def test_calculate_afp(self):
        """测试案例4：AFP计算"""
        calculator = FunctionPointCalculator()
        
        ufp = 45.0
        tcf = 1.15
        
        afp = calculator.calculate_afp(ufp, tcf)
        assert afp == 51.75
    
    def test_calculate_effort(self):
        """测试案例5：工作量计算"""
        calculator = FunctionPointCalculator()
        
        afp = 51.75
        productivity_rate = 0.5
        
        effort = calculator.calculate_effort(afp, productivity_rate)
        assert effort == 103.5
    
    def test_full_analysis_small_project(self):
        """测试案例6：完整分析-小型项目"""
        calculator = FunctionPointCalculator()
        
        function_points = [
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="客户表",
                description="客户信息表",
                det=12,
                ret=1
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="客户录入",
                description="录入客户信息",
                det=8,
                ftr=1
            ),
        ]
        
        gsc = GSCAssessment(
            data_communications=1,
            distributed_data=0,
            performance=2,
            heavily_used_config=1,
            transaction_rate=1,
            online_data_entry=2,
            end_user_efficiency=2,
            online_update=1,
            complex_processing=1,
            reusability=0,
            installation_ease=1,
            operational_ease=1,
            multiple_sites=0,
            facilitate_change=1
        )
        
        project = ProjectAnalysis(
            project_name="小型CRM系统",
            function_points=function_points,
            gsc_assessment=gsc,
            productivity_rate=0.5
        )
        
        result = calculator.analyze_project(project)
        
        assert result.ufp == 10.0  # 7 + 3
        assert result.tcf == 0.79  # 0.65 + 0.01 * 14
        assert result.afp == 7.9
        assert result.estimated_effort == 15.8
    
    def test_full_analysis_medium_project(self):
        """测试案例7：完整分析-中型项目"""
        calculator = FunctionPointCalculator()
        
        function_points = [
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="用户表",
                description="用户信息",
                det=20,
                ret=2
            ),
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="订单表",
                description="订单信息",
                det=25,
                ret=3
            ),
            FunctionPoint(
                type=FunctionPointType.EIF,
                name="支付接口",
                description="第三方支付接口",
                det=15,
                ret=1
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="下单",
                description="创建订单",
                det=12,
                ftr=2
            ),
            FunctionPoint(
                type=FunctionPointType.EO,
                name="订单报表",
                description="订单统计",
                det=16,
                ftr=2
            ),
            FunctionPoint(
                type=FunctionPointType.EQ,
                name="订单查询",
                description="查询订单",
                det=10,
                ftr=1
            ),
        ]
        
        gsc = GSCAssessment(
            data_communications=3,
            distributed_data=2,
            performance=3,
            heavily_used_config=2,
            transaction_rate=3,
            online_data_entry=3,
            end_user_efficiency=3,
            online_update=3,
            complex_processing=2,
            reusability=2,
            installation_ease=2,
            operational_ease=2,
            multiple_sites=1,
            facilitate_change=2
        )
        
        project = ProjectAnalysis(
            project_name="中型电商系统",
            function_points=function_points,
            gsc_assessment=gsc,
            productivity_rate=0.4
        )
        
        result = calculator.analyze_project(project)
        
        # ILF(低) + ILF(中) + EIF(低) + EI(低) + EO(中) + EQ(低)
        # 7 + 10 + 5 + 3 + 5 + 3 = 33
        assert result.ufp == 33.0
        assert result.tcf == 0.99  # 0.65 + 0.01 * 34
        assert result.afp == 32.67
        assert result.estimated_effort == 81.68
    
    def test_full_analysis_large_project(self):
        """测试案例8：完整分析-大型项目"""
        calculator = FunctionPointCalculator()
        
        function_points = [
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="用户表",
                description="用户信息",
                det=35,
                ret=4
            ),
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="商品表",
                description="商品信息",
                det=40,
                ret=5
            ),
            FunctionPoint(
                type=FunctionPointType.ILF,
                name="订单表",
                description="订单信息",
                det=50,
                ret=6
            ),
            FunctionPoint(
                type=FunctionPointType.EIF,
                name="库存接口",
                description="库存系统接口",
                det=20,
                ret=2
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="商品管理",
                description="商品CRUD",
                det=18,
                ftr=2
            ),
            FunctionPoint(
                type=FunctionPointType.EI,
                name="订单管理",
                description="订单CRUD",
                det=20,
                ftr=3
            ),
            FunctionPoint(
                type=FunctionPointType.EO,
                name="销售报表",
                description="销售统计报表",
                det=25,
                ftr=4
            ),
            FunctionPoint(
                type=FunctionPointType.EO,
                name="库存报表",
                description="库存统计报表",
                det=22,
                ftr=3
            ),
            FunctionPoint(
                type=FunctionPointType.EQ,
                name="商品查询",
                description="商品查询",
                det=12,
                ftr=1
            ),
            FunctionPoint(
                type=FunctionPointType.EQ,
                name="订单查询",
                description="订单查询",
                det=15,
                ftr=2
            ),
        ]
        
        gsc = GSCAssessment(
            data_communications=4,
            distributed_data=3,
            performance=4,
            heavily_used_config=3,
            transaction_rate=4,
            online_data_entry=4,
            end_user_efficiency=4,
            online_update=4,
            complex_processing=3,
            reusability=3,
            installation_ease=2,
            operational_ease=3,
            multiple_sites=2,
            facilitate_change=3
        )
        
        project = ProjectAnalysis(
            project_name="大型电商平台",
            function_points=function_points,
            gsc_assessment=gsc,
            productivity_rate=0.3
        )
        
        result = calculator.analyze_project(project)
        
        # ILF(中) + ILF(中) + ILF(高) + EIF(中) + EI(中) + EI(高) + EO(高) + EO(高) + EQ(低) + EQ(中)
        # 10 + 10 + 15 + 7 + 4 + 6 + 7 + 7 + 3 + 4 = 73
        assert result.ufp == 73.0
        assert result.tcf == 1.08  # 0.65 + 0.01 * 43
        assert result.afp == 78.84
        assert result.estimated_effort == 262.8
    
    def test_complexity_edge_cases(self):
        """测试案例9：边界情况测试"""
        calculator = FunctionPointCalculator()
        
        # 边界值测试
        fp1 = FunctionPoint(
            type=FunctionPointType.ILF,
            name="边界测试1",
            description="DET=19, RET=1",
            det=19,
            ret=1
        )
        complexity1 = ComplexityEvaluator.evaluate(fp1)
        assert complexity1 == ComplexityLevel.LOW
        
        fp2 = FunctionPoint(
            type=FunctionPointType.ILF,
            name="边界测试2",
            description="DET=20, RET=1",
            det=20,
            ret=1
        )
        complexity2 = ComplexityEvaluator.evaluate(fp2)
        assert complexity2 == ComplexityLevel.LOW
        
        fp3 = FunctionPoint(
            type=FunctionPointType.EI,
            name="边界测试3",
            description="DET=15, FTR=1",
            det=15,
            ftr=1
        )
        complexity3 = ComplexityEvaluator.evaluate(fp3)
        assert complexity3 == ComplexityLevel.LOW
    
    def test_weight_calculation(self):
        """测试案例10：加权值计算验证"""
        calculator = FunctionPointCalculator()
        
        # 验证所有类型和复杂度的加权值
        assert calculator.calculate_weight(FunctionPointType.ILF, ComplexityLevel.LOW) == 7
        assert calculator.calculate_weight(FunctionPointType.ILF, ComplexityLevel.MEDIUM) == 10
        assert calculator.calculate_weight(FunctionPointType.ILF, ComplexityLevel.HIGH) == 15
        
        assert calculator.calculate_weight(FunctionPointType.EIF, ComplexityLevel.LOW) == 5
        assert calculator.calculate_weight(FunctionPointType.EIF, ComplexityLevel.MEDIUM) == 7
        assert calculator.calculate_weight(FunctionPointType.EIF, ComplexityLevel.HIGH) == 10
        
        assert calculator.calculate_weight(FunctionPointType.EI, ComplexityLevel.LOW) == 3
        assert calculator.calculate_weight(FunctionPointType.EI, ComplexityLevel.MEDIUM) == 4
        assert calculator.calculate_weight(FunctionPointType.EI, ComplexityLevel.HIGH) == 6
        
        assert calculator.calculate_weight(FunctionPointType.EO, ComplexityLevel.LOW) == 4
        assert calculator.calculate_weight(FunctionPointType.EO, ComplexityLevel.MEDIUM) == 5
        assert calculator.calculate_weight(FunctionPointType.EO, ComplexityLevel.HIGH) == 7
        
        assert calculator.calculate_weight(FunctionPointType.EQ, ComplexityLevel.LOW) == 3
        assert calculator.calculate_weight(FunctionPointType.EQ, ComplexityLevel.MEDIUM) == 4
        assert calculator.calculate_weight(FunctionPointType.EQ, ComplexityLevel.HIGH) == 6
