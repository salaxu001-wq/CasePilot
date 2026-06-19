from pydantic import BaseModel, Field

from casepilot.llm import LLM, dump_json
from casepilot.models import CoverageItem, Feature


class CoverageBuildResult(BaseModel):
    coverage_items: list[CoverageItem] = Field(default_factory=list)


SYSTEM = """你是测试设计专家。你的任务是根据功能点生成覆盖项，不写完整用例。
必须使用这些设计方法：
1. 等价类划分
2. 边界值分析
3. 场景法
4. 正交试验法
5. 异常测试
6. 兼容性测试
规则：
1. 每个覆盖项绑定 feature_id。
2. coverage_id 格式 C001、C002。
3. source 只能是 PRD、假设、待确认。
4. PRD 未说明但必须确认的，不要当事实，标成待确认。
"""


def build_coverage(llm: LLM, features: list[Feature]) -> list[CoverageItem]:
    user = "请基于这些功能点生成测试覆盖项：\n\n" + dump_json(features)
    return llm.complete_json(SYSTEM, user, CoverageBuildResult).coverage_items

