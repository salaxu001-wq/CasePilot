import re


DOC_URL_PATTERN = re.compile(
    r"https://[^\s)>\]]+/(?:docx|wiki)/[A-Za-z0-9]+",
    re.IGNORECASE,
)


def extract_prd_url(text: str) -> str | None:
    match = DOC_URL_PATTERN.search(text or "")
    if not match:
        return None
    return match.group(0).rstrip("。.,，)")

