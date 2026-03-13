"""
功能点分析使用示例
演示如何使用功能点分析系统
"""

from src.models.fpa_models import (
    FunctionPoint,
    FunctionPointType,
    GSCAssessment,
    ProjectAnalysis,
)
from src.fpa_core.function_point import FunctionPointCalculator


def example_simple_project():
    """示例1：简单项目分析"""
    print("=" * 60)
    print("示例1：简单项目（用户管理系统）")
    print("=" * 60)
    
    calculator = FunctionPointCalculator()
    
    # 定义功能点
    function_points = [
        FunctionPoint(
            type=FunctionPointType.ILF,
            name="用户表",
            description="用户基本信息表",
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
    
    # GSC评估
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
    
    # 创建项目分析
    project = ProjectAnalysis(
        project_name="用户管理系统",
        function_points=function_points,
        gsc_assessment=gsc,
        productivity_rate=0.5
    )
    
    # 执行分析
    result = calculator.analyze_project(project)
    
    # 输出结果
    print(f"\n项目名称：{result.project_name}")
    print(f"\n功能点清单：")
    for fp in result.function_points:
        print(f"  - {fp.name} ({fp.type.value}): "
              f"复杂度={fp.complexity.value}, 加权值={fp.weight}")
    
    print(f"\n未调整功能点（UFP）：{result.ufp}")
    print(f"GSC总分：{result.gsc_assessment.total_score}")
    print(f"技术复杂度调整因子（TCF）：{result.tcf}")
    print(f"调整后功能点（AFP）：{result.afp}")
    print(f"生产定额：{result.productivity_rate} FP/人日")
    print(f"预估工作量：{result.estimated_effort} 人日")
    print(f"预估工作量（人月）：{result.estimated_effort / 22:.2f} 人月")


def example_medium_project():
    """示例2：中等项目分析"""
    print("\n" + "=" * 60)
    print("示例2：中等项目（电商系统核心功能）")
    print("=" * 60)
    
    calculator = FunctionPointCalculator()
    
    # 定义功能点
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
    
    # GSC评估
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
    
    # 创建项目分析
    project = ProjectAnalysis(
        project_name="电商系统核心功能",
        function_points=function_points,
        gsc_assessment=gsc,
        productivity_rate=0.4
    )
    
    # 执行分析
    result = calculator.analyze_project(project)
    
    # 输出结果
    print(f"\n项目名称：{result.project_name}")
    print(f"\n功能点清单：")
    for fp in result.function_points:
        print(f"  - {fp.name} ({fp.type.value}): "
              f"复杂度={fp.complexity.value}, 加权值={fp.weight}")
    
    print(f"\n未调整功能点（UFP）：{result.ufp}")
    print(f"GSC总分：{result.gsc_assessment.total_score}")
    print(f"技术复杂度调整因子（TCF）：{result.tcf}")
    print(f"调整后功能点（AFP）：{result.afp}")
    print(f"生产定额：{result.productivity_rate} FP/人日")
    print(f"预估工作量：{result.estimated_effort} 人日")
    print(f"预估工作量（人月）：{result.estimated_effort / 22:.2f} 人月")


def example_large_project():
    """示例3：大型项目分析"""
    print("\n" + "=" * 60)
    print("示例3：大型项目（电商平台）")
    print("=" * 60)
    
    calculator = FunctionPointCalculator()
    
    # 定义功能点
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
    
    # GSC评估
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
    
    # 创建项目分析
    project = ProjectAnalysis(
        project_name="大型电商平台",
        function_points=function_points,
        gsc_assessment=gsc,
        productivity_rate=0.3
    )
    
    # 执行分析
    result = calculator.analyze_project(project)
    
    # 输出结果
    print(f"\n项目名称：{result.project_name}")
    print(f"\n功能点清单：")
    for fp in result.function_points:
        print(f"  - {fp.name} ({fp.type.value}): "
              f"复杂度={fp.complexity.value}, 加权值={fp.weight}")
    
    print(f"\n未调整功能点（UFP）：{result.ufp}")
    print(f"GSC总分：{result.gsc_assessment.total_score}")
    print(f"技术复杂度调整因子（TCF）：{result.tcf}")
    print(f"调整后功能点（AFP）：{result.afp}")
    print(f"生产定额：{result.productivity_rate} FP/人日")
    print(f"预估工作量：{result.estimated_effort} 人日")
    print(f"预估工作量（人月）：{result.estimated_effort / 22:.2f} 人月")


if __name__ == "__main__":
    example_simple_project()
    example_medium_project()
    example_large_project()
