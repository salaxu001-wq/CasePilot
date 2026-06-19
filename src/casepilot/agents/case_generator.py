from pydantic import BaseModel, Field

from casepilot.llm import LLM, dump_json
from casepilot.models import CoverageItem, Feature, TestCase


class CaseGenerateResult(BaseModel):
    test_cases: list[TestCase] = Field(default_factory=list)


SYSTEM = """你是资深测试工程师。你的任务是把覆盖项写成可执行测试用例。
硬规则：
1. 每条用例必须绑定 feature_id 和 coverage_id。
2. 每条用例必须有明确前置、步骤、预期。
3. 不要写“验证功能正常”“页面展示正确”这类空泛内容。
4. PRD 来源、领域扩展、假设、待确认必须准确标记。
5. Android 和 iOS 不要统一写“通过”，要写适用情况或端差异；没有差异写“同预期”。
6. case_id 格式 TC0001、TC0002。
"""


def generate_cases(
    llm: LLM,
    features: list[Feature],
    coverage_items: list[CoverageItem],
    start_index: int = 1,
) -> list[TestCase]:
    user = (
        f"请从编号 {start_index} 开始生成测试用例。\n\n"
        f"功能点：{dump_json(features)}\n\n覆盖项：{dump_json(coverage_items)}"
    )
    cases = llm.complete_json(SYSTEM, user, CaseGenerateResult).test_cases
    for offset, case in enumerate(cases, start=start_index):
        case.case_id = f"TC{offset:04d}"
    return cases

