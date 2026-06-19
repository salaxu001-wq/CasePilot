from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from typing import Protocol


class DocumentService(Protocol):
    def fetch_markdown(self, doc_url: str) -> str:
        raise NotImplementedError

    def create_markdown_doc(self, title: str, markdown: str) -> str:
        raise NotImplementedError


@dataclass
class LarkCliDocumentService:
    timeout_seconds: int = 180

    def fetch_markdown(self, doc_url: str) -> str:
        result = self._run(
            [
                "lark-cli",
                "docs",
                "+fetch",
                "--api-version",
                "v2",
                "--doc",
                doc_url,
                "--doc-format",
                "markdown",
                "--format",
                "json",
            ]
        )
        return result["data"]["document"]["content"]

    def create_markdown_doc(self, title: str, markdown: str) -> str:
        content = f"# {title}\n\n{markdown}"
        result = self._run(
            [
                "lark-cli",
                "docs",
                "+create",
                "--api-version",
                "v2",
                "--doc-format",
                "markdown",
                "--content",
                "-",
                "--format",
                "json",
            ],
            stdin=content,
        )
        document = result.get("data", {}).get("document", {})
        url = document.get("url") or result.get("data", {}).get("url")
        if not url:
            raise RuntimeError(f"create doc succeeded but url is missing: {result}")
        return url

    def _run(self, argv: list[str], stdin: str | None = None) -> dict:
        proc = subprocess.run(
            argv,
            input=stdin,
            text=True,
            capture_output=True,
            timeout=self.timeout_seconds,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"invalid lark-cli json output: {proc.stdout}") from exc


def build_document_service(backend: str) -> DocumentService:
    if backend == "lark_cli":
        return LarkCliDocumentService()
    raise ValueError(f"unsupported document backend: {backend}")

