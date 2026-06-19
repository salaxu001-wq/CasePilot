from typing import TypedDict

from casepilot.models import BatchReview, CoverageItem, Feature, GlobalReview, TestCase


class CaseGenState(TypedDict, total=False):
    task_id: str
    chat_id: str
    prd_url: str
    prd_text: str
    features: list[Feature]
    coverage_items: list[CoverageItem]
    test_cases: list[TestCase]
    batch_reviews: list[BatchReview]
    global_review: GlobalReview
    final_markdown: str
    result_doc_url: str
    errors: list[str]

