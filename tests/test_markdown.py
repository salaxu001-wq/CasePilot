from casepilot.models import CoverageItem, Feature, TestCase
from casepilot.render.markdown import render_markdown


def test_render_splits_cases() -> None:
    features = [Feature(feature_id="F001", name="申请上麦", module="语聊房")]
    coverage = [
        CoverageItem(
            coverage_id="C001",
            feature_id="F001",
            title="正常申请上麦",
            method="场景法",
            source="PRD",
        )
    ]
    cases = [
        TestCase(
            case_id=f"TC{i:04d}",
            feature_id="F001",
            coverage_id="C001",
            module="语聊房",
            feature="申请上麦",
            title=f"用例 {i}",
            precondition="房间进行中",
            steps=["进入房间", "点击申请上麦"],
            expected=["申请成功"],
            method="场景法",
            source="PRD",
            android="同预期",
            ios="同预期",
        )
        for i in range(1, 4)
    ]

    markdown = render_markdown(features, coverage, cases, cases_per_section=2)

    assert "## 用例 1-2" in markdown
    assert "## 用例 3-3" in markdown
    assert "| 序号 | 用例 ID | 功能点 ID |" in markdown


def test_escape_table_pipe() -> None:
    features = [Feature(feature_id="F001", name="A|B")]
    markdown = render_markdown(features, [], [], cases_per_section=200)
    assert "A\\|B" in markdown

