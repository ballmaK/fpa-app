"""
功能点分析数据模型
基于IFPUG标准定义的数据结构
"""

from enum import Enum
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class FunctionPointType(str, Enum):
    """功能点类型"""
    ILF = "ILF"  # 内部逻辑文件
    EIF = "EIF"  # 外部接口文件
    EI = "EI"    # 外部输入
    EO = "EO"    # 外部输出
    EQ = "EQ"    # 外部查询


class ComplexityLevel(str, Enum):
    """复杂度等级"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class FunctionPoint(BaseModel):
    """功能点实体"""
    id: Optional[str] = None
    type: FunctionPointType
    name: str = Field(..., description="功能点名称")
    description: str = Field(..., description="功能点描述")
    det: int = Field(..., ge=1, description="数据元素类型数")
    ret: Optional[int] = Field(None, ge=1, description="记录元素类型数（仅数据功能）")
    ftr: Optional[int] = Field(None, ge=0, description="文件引用类型数（仅交易功能）")
    complexity: Optional[ComplexityLevel] = None
    weight: Optional[int] = None

    @field_validator('ret', 'ftr')
    @classmethod
    def validate_ret_ftr(cls, v, info):
        """根据功能点类型验证ret和ftr"""
        if info.data.get('type') in [FunctionPointType.ILF, FunctionPointType.EIF]:
            # 数据功能必须有ret
            if v is None:
                raise ValueError(f"{info.data.get('type')}类型必须提供ret参数")
        elif info.data.get('type') in [FunctionPointType.EI, FunctionPointType.EO, FunctionPointType.EQ]:
            # 交易功能必须有ftr
            if v is None:
                raise ValueError(f"{info.data.get('type')}类型必须提供ftr参数")
        return v


class GSCAssessment(BaseModel):
    """通用系统特征评估"""
    id: Optional[str] = None
    project_id: Optional[str] = None
    
    # 14项GSC评分（0-5分）
    data_communications: int = Field(0, ge=0, le=5, description="数据通信")
    distributed_data: int = Field(0, ge=0, le=5, description="分布式数据处理")
    performance: int = Field(0, ge=0, le=5, description="性能")
    heavily_used_config: int = Field(0, ge=0, le=5, description="重度使用的配置")
    transaction_rate: int = Field(0, ge=0, le=5, description="事务率")
    online_data_entry: int = Field(0, ge=0, le=5, description="在线数据输入")
    end_user_efficiency: int = Field(0, ge=0, le=5, description="最终用户效率")
    online_update: int = Field(0, ge=0, le=5, description="在线更新")
    complex_processing: int = Field(0, ge=0, le=5, description="复杂处理")
    reusability: int = Field(0, ge=0, le=5, description="可重用性")
    installation_ease: int = Field(0, ge=0, le=5, description="安装便利性")
    operational_ease: int = Field(0, ge=0, le=5, description="操作便利性")
    multiple_sites: int = Field(0, ge=0, le=5, description="多站点")
    facilitate_change: int = Field(0, ge=0, le=5, description="易变更性")

    @property
    def total_score(self) -> int:
        """计算GSC总分"""
        return (
            self.data_communications +
            self.distributed_data +
            self.performance +
            self.heavily_used_config +
            self.transaction_rate +
            self.online_data_entry +
            self.end_user_efficiency +
            self.online_update +
            self.complex_processing +
            self.reusability +
            self.installation_ease +
            self.operational_ease +
            self.multiple_sites +
            self.facilitate_change
        )


class ProjectAnalysis(BaseModel):
    """项目分析结果"""
    id: Optional[str] = None
    project_name: str
    function_points: List[FunctionPoint] = Field(default_factory=list)
    ufp: float = Field(0.0, description="未调整功能点")
    gsc_assessment: Optional[GSCAssessment] = None
    tcf: float = Field(1.0, description="技术复杂度调整因子")
    afp: float = Field(0.0, description="调整后功能点")
    productivity_rate: float = Field(0.5, description="生产定额（FP/人日）")
    estimated_effort: float = Field(0.0, description="预估工作量（人日）")
    created_at: datetime = Field(default_factory=datetime.now)
