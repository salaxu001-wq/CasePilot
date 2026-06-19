from pydantic import BaseModel, Field

from casepilot.llm import LLM, dump_json
from casepilot.models import BatchReview, CoverageItem, Feature, GlobalReview, TestCase


class GlobalReviewInput(BaseModel):
    features: list[Feature]
    coverage_items: list[CoverageItem]
    test_cases: list[TestCase]


SYSTEM_BATCH = """你是测试用例审核员。只审核当前批次。
审核标准：
1. 用例必须绑定 feature_id 和 coverage_id。
2. 步骤必须可执行，预期必须可判断。
3. PRD 没写的核心规则不能写成事实。
4. 领域扩展必须标记为领域扩展。
5. 重复、空泛、缺字段都要指出。
输出 passed=false 时，issues 必须说明具体问题。
"""

SYSTEM_GLOBAL = """你是测试用例全局审核员。审核整份结果。
审核标准：
1. 所有功能点必须有覆盖。
2. 覆盖矩阵中的关键覆盖项必须有用例。
3. 用例不能大面积重复。
4. source 标记必须清楚。
5. 序号和字段必须完整。
"""


def review_batch(
    llm: LLM,
    features: list[Feature],
    coverage_items: list[CoverageItem],
    test_cases: list[TestCase],
) -> BatchReview:
    user = (
        f"功能点：{dump_json(features)}\n\n"
        f"覆盖项：{dump_json(coverage_items)}\n\n"
        f"待审核用例：{dump_json(test_cases)}"
    )
    return llm.complete_json(SYSTEM_BATCH, user, BatchReview)


def review_global(
    llm: LLM,
    features: list[Feature],
    coverage_items: list[CoverageItem],
    test_cases: list[TestCase],
) -> GlobalReview:
    payload = GlobalReviewInput(
        features=features,
        coverage_items=coverage_items,
        test_cases=test_cases,
    )
    result = llm.complete_json(SYSTEM_GLOBAL, dump_json(payload), GlobalReview)
    result.feature_count = len(features)
    result.coverage_count = len(coverage_items)
    result.case_count = len(test_cases)
    return result

