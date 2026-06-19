from typing import Literal

from pydantic import BaseModel, Field


SourceType = Literal["PRD", "领域扩展", "假设", "待确认"]


class Feature(BaseModel):
    feature_id: str
    name: str
    module: str = ""
    rules: list[str] = Field(default_factory=list)
    roles: list[str] = Field(default_factory=list)
    states: list[str] = Field(default_factory=list)
    source_text: str = ""
    unclear_points: list[str] = Field(default_factory=list)


class CoverageItem(BaseModel):
    coverage_id: str
    feature_id: str
    title: str
    method: str
    source: SourceType
    reason: str = ""


class TestCase(BaseModel):
    case_id: str
    feature_id: str
    coverage_id: str
    module: str = ""
    feature: str = ""
    title: str
    precondition: str
    steps: list[str]
    expected: list[str]
    method: str
    source: SourceType
    android: str
    ios: str
    remark: str = ""


class BatchReview(BaseModel):
    passed: bool
    issues: list[str] = Field(default_factory=list)
    missing_coverage_ids: list[str] = Field(default_factory=list)
    duplicate_case_ids: list[str] = Field(default_factory=list)


class GlobalReview(BaseModel):
    passed: bool
    issues: list[str] = Field(default_factory=list)
    feature_count: int = 0
    coverage_count: int = 0
    case_count: int = 0


class PipelineResult(BaseModel):
    result_doc_url: str
    feature_count: int
    coverage_count: int
    case_count: int
    global_review: GlobalReview

