from pydantic import BaseModel, Field

from casepilot.llm import LLM
from casepilot.models import Feature


class RequirementParseResult(BaseModel):
    features: list[Feature] = Field(default_factory=list)


SYSTEM = """你是资深测试工程师。你的任务是从 PRD 原文抽取结构化需求，不生成测试用例。
硬规则：
1. 只提取 PRD 明确写到或可以直接推导的内容。
2. PRD 没写清楚的，放入 unclear_points，不要当事实。
3. 每个功能点必须有稳定 feature_id，格式 F001、F002。
4. source_text 放该功能点最关键的 PRD 原文片段，保持简短。
"""


def parse_requirements(llm: LLM, prd_text: str) -> list[Feature]:
    user = f"请从下面 PRD 中抽取功能点：\n\n{prd_text}"
    return llm.complete_json(SYSTEM, user, RequirementParseResult).features

