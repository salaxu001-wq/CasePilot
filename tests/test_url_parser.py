from casepilot.feishu.url_parser import extract_prd_url


def test_extract_docx_url() -> None:
    text = "请生成用例 https://my.feishu.cn/docx/ABC123 ，谢谢"
    assert extract_prd_url(text) == "https://my.feishu.cn/docx/ABC123"


def test_extract_wiki_url() -> None:
    text = "PRD：https://my.feishu.cn/wiki/H3tuwHjfGiOFjhkXgrhcxvzdn1g"
    assert extract_prd_url(text) == "https://my.feishu.cn/wiki/H3tuwHjfGiOFjhkXgrhcxvzdn1g"


def test_no_url() -> None:
    assert extract_prd_url("没有链接") is None

