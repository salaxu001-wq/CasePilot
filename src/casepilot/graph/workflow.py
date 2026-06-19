from __future__ import annotations

from langgraph.graph import END, StateGraph

from casepilot.agents.case_generator import generate_cases
from casepilot.agents.coverage_builder import build_coverage
from casepilot.agents.domain_enhancer import enhance_domain
from casepilot.agents.requirement_parser import parse_requirements
from casepilot.agents.reviewer import review_batch, review_global
from casepilot.config import Settings
from casepilot.feishu.documents import DocumentService
from casepilot.graph.state import CaseGenState
from casepilot.llm import LLM
from casepilot.render.markdown import render_markdown


def build_workflow(llm: LLM, docs: DocumentService, settings: Settings):
    graph = StateGraph(CaseGenState)

    def read_prd(state: CaseGenState) -> CaseGenState:
        return {"prd_text": docs.fetch_markdown(state["prd_url"])}

    def parse(state: CaseGenState) -> CaseGenState:
        return {"features": parse_requirements(llm, state["prd_text"])}

    def coverage(state: CaseGenState) -> CaseGenState:
        base = build_coverage(llm, state["features"])
        domain = enhance_domain(llm, state["features"], base)
        return {"coverage_items": base + domain}

    def generate(state: CaseGenState) -> CaseGenState:
        test_cases = []
        start_index = 1
        grouped = _group_coverage_by_feature(state["coverage_items"])
        for feature in state["features"]:
            items = grouped.get(feature.feature_id, [])
            if not items:
                continue
            batch = generate_cases(llm, [feature], items, start_index=start_index)
            test_cases.extend(batch)
            start_index += len(batch)
        return {"test_cases": test_cases}

    def batch_review(state: CaseGenState) -> CaseGenState:
        reviews = []
        for start in range(0, len(state["test_cases"]), settings.cases_per_section):
            batch = state["test_cases"][start : start + settings.cases_per_section]
            reviews.append(review_batch(llm, state["features"], state["coverage_items"], batch))
        return {"batch_reviews": reviews}

    def global_review_node(state: CaseGenState) -> CaseGenState:
        return {
            "global_review": review_global(
                llm,
                state["features"],
                state["coverage_items"],
                state["test_cases"],
            )
        }

    def render(state: CaseGenState) -> CaseGenState:
        return {
            "final_markdown": render_markdown(
                state["features"],
                state["coverage_items"],
                state["test_cases"],
                settings.cases_per_section,
            )
        }

    def write_doc(state: CaseGenState) -> CaseGenState:
        url = docs.create_markdown_doc("测试用例文档", state["final_markdown"])
        return {"result_doc_url": url}

    graph.add_node("read_prd", read_prd)
    graph.add_node("parse_requirements", parse)
    graph.add_node("build_coverage", coverage)
    graph.add_node("generate_cases", generate)
    graph.add_node("batch_review", batch_review)
    graph.add_node("global_review", global_review_node)
    graph.add_node("render_markdown", render)
    graph.add_node("write_result_doc", write_doc)

    graph.set_entry_point("read_prd")
    graph.add_edge("read_prd", "parse_requirements")
    graph.add_edge("parse_requirements", "build_coverage")
    graph.add_edge("build_coverage", "generate_cases")
    graph.add_edge("generate_cases", "batch_review")
    graph.add_edge("batch_review", "global_review")
    graph.add_edge("global_review", "render_markdown")
    graph.add_edge("render_markdown", "write_result_doc")
    graph.add_edge("write_result_doc", END)

    return graph.compile()


def _group_coverage_by_feature(items):
    grouped = {}
    for item in items:
        grouped.setdefault(item.feature_id, []).append(item)
    return grouped

