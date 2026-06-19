from __future__ import annotations

import typer
from rich.console import Console

from casepilot.config import get_settings
from casepilot.feishu.documents import build_document_service
from casepilot.feishu.listener import FeishuLongConnectionListener
from casepilot.feishu.messenger import FeishuMessenger
from casepilot.llm import OpenAILLM
from casepilot.services.pipeline import CaseGenerationService

app = typer.Typer(help="CasePilot Feishu test case generator.")
console = Console()


def _build_service() -> CaseGenerationService:
    settings = get_settings()
    docs = build_document_service(settings.doc_backend)
    llm = OpenAILLM(settings)
    return CaseGenerationService(llm=llm, docs=docs, settings=settings)


@app.command()
def generate(prd_url: str = typer.Option(..., help="Feishu docx/wiki PRD URL")) -> None:
    """Run generation once from a PRD URL."""
    result = _build_service().run(prd_url)
    console.print("[green]生成完成[/green]")
    console.print(f"功能点：{result.feature_count}")
    console.print(f"覆盖项：{result.coverage_count}")
    console.print(f"测试用例：{result.case_count}")
    console.print(f"结果文档：{result.result_doc_url}")


@app.command()
def listen() -> None:
    """Start Feishu long-connection listener."""
    settings = get_settings()
    service = _build_service()
    messenger = FeishuMessenger(settings)

    def handle(chat_id: str, sender_id: str, prd_url: str) -> None:
        _ = sender_id
        messenger.send_text(chat_id, f"已收到 PRD，开始生成测试用例：{prd_url}")
        try:
            result = service.run(prd_url, chat_id=chat_id)
        except Exception as exc:  # noqa: BLE001
            messenger.send_text(chat_id, f"生成失败：{exc}")
            return
        messenger.send_text(
            chat_id,
            "测试用例已生成完成：\n"
            f"功能点：{result.feature_count}\n"
            f"覆盖项：{result.coverage_count}\n"
            f"测试用例：{result.case_count}\n"
            f"结果文档：{result.result_doc_url}",
        )

    console.print("[green]CasePilot 长连接监听启动中...[/green]")
    FeishuLongConnectionListener(settings, handle).start()


if __name__ == "__main__":
    app()

