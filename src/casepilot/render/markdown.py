from collections import defaultdict

from casepilot.models import CoverageItem, Feature, TestCase


def _escape_cell(value: object) -> str:
    text = str(value or "")
    text = text.replace("\\", "\\\\")
    text = text.replace("|", "\\|")
    return text.replace("\n", "<br>")


def _join_lines(lines: list[str]) -> str:
    return "<br>".join(f"{idx}. {line}" for idx, line in enumerate(lines, start=1))


def render_markdown(
    features: list[Feature],
    coverage_items: list[CoverageItem],
    test_cases: list[TestCase],
    cases_per_section: int = 200,
) -> str:
    parts: list[str] = ["# 测试用例文档", ""]
    parts.extend(_render_features(features))
    parts.extend(_render_coverage(coverage_items))
    parts.extend(_render_cases(test_cases, cases_per_section))
    return "\n".join(parts).strip() + "\n"


def _render_features(features: list[Feature]) -> list[str]:
    rows = [
        "## 需求功能点拆解",
        "",
        "| 功能点 ID | 模块 | 功能点 | 业务规则 | 角色 | 状态 | PRD 来源 | 未说明事项 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in features:
        rows.append(
            "| "
            + " | ".join(
                [
                    _escape_cell(item.feature_id),
                    _escape_cell(item.module),
                    _escape_cell(item.name),
                    _escape_cell("；".join(item.rules)),
                    _escape_cell("；".join(item.roles)),
                    _escape_cell("；".join(item.states)),
                    _escape_cell(item.source_text),
                    _escape_cell("；".join(item.unclear_points)),
                ]
            )
            + " |"
        )
    rows.extend([""])
    return rows


def _render_coverage(coverage_items: list[CoverageItem]) -> list[str]:
    rows = [
        "## 覆盖矩阵",
        "",
        "| 覆盖项 ID | 功能点 ID | 覆盖项 | 设计方法 | 来源 | 原因 |",
        "|---|---|---|---|---|---|",
    ]
    for item in coverage_items:
        rows.append(
            "| "
            + " | ".join(
                [
                    _escape_cell(item.coverage_id),
                    _escape_cell(item.feature_id),
                    _escape_cell(item.title),
                    _escape_cell(item.method),
                    _escape_cell(item.source),
                    _escape_cell(item.reason),
                ]
            )
            + " |"
        )
    rows.extend([""])
    return rows


def _render_cases(test_cases: list[TestCase], cases_per_section: int) -> list[str]:
    rows: list[str] = []
    if not test_cases:
        return ["## 测试用例", "", "暂无测试用例。", ""]

    for start in range(0, len(test_cases), cases_per_section):
        section = test_cases[start : start + cases_per_section]
        start_no = start + 1
        end_no = start + len(section)
        rows.extend(
            [
                f"## 用例 {start_no}-{end_no}",
                "",
                "| 序号 | 用例 ID | 功能点 ID | 覆盖项 ID | 模块 | 功能点 | 标题 | 前置 | 步骤 | 预期 | 设计方法 | 来源 | Android | iOS | 备注 |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
            ]
        )
        for idx, item in enumerate(section, start=start_no):
            rows.append(
                "| "
                + " | ".join(
                    [
                        _escape_cell(idx),
                        _escape_cell(item.case_id),
                        _escape_cell(item.feature_id),
                        _escape_cell(item.coverage_id),
                        _escape_cell(item.module),
                        _escape_cell(item.feature),
                        _escape_cell(item.title),
                        _escape_cell(item.precondition),
                        _escape_cell(_join_lines(item.steps)),
                        _escape_cell(_join_lines(item.expected)),
                        _escape_cell(item.method),
                        _escape_cell(item.source),
                        _escape_cell(item.android),
                        _escape_cell(item.ios),
                        _escape_cell(item.remark),
                    ]
                )
                + " |"
            )
        rows.extend([""])
    return rows


def group_cases_by_feature(test_cases: list[TestCase]) -> dict[str, list[TestCase]]:
    grouped: dict[str, list[TestCase]] = defaultdict(list)
    for item in test_cases:
        grouped[item.feature_id].append(item)
    return dict(grouped)

