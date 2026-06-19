from __future__ import annotations

from uuid import uuid4

from casepilot.config import Settings
from casepilot.feishu.documents import DocumentService
from casepilot.graph.workflow import build_workflow
from casepilot.llm import LLM
from casepilot.models import PipelineResult


class CaseGenerationService:
    def __init__(self, llm: LLM, docs: DocumentService, settings: Settings) -> None:
        self._workflow = build_workflow(llm, docs, settings)

    def run(self, prd_url: str, chat_id: str = "") -> PipelineResult:
        state = self._workflow.invoke(
            {
                "task_id": str(uuid4()),
                "chat_id": chat_id,
                "prd_url": prd_url,
                "errors": [],
            }
        )
        review = state["global_review"]
        if not review.passed:
            raise RuntimeError("global review failed: " + "；".join(review.issues))
        return PipelineResult(
            result_doc_url=state["result_doc_url"],
            feature_count=len(state["features"]),
            coverage_count=len(state["coverage_items"]),
            case_count=len(state["test_cases"]),
            global_review=review,
        )

