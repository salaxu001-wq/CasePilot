# Repository Guidelines

## Project Structure & Module Organization

CasePilot is a Python 3.11+ package using a `src/` layout. Main application code lives in `src/casepilot/`.

- `src/casepilot/cli.py`: Typer command entry points, including `casepilot listen` and `casepilot generate`.
- `src/casepilot/agents/`: LLM-driven requirement parsing, coverage building, case generation, enhancement, and review.
- `src/casepilot/feishu/`: Feishu/Lark document, message, listener, and URL utilities.
- `src/casepilot/graph/`: LangGraph workflow state and orchestration.
- `src/casepilot/render/`: Markdown rendering for generated test cases.
- `src/casepilot/services/`: Pipeline-level coordination.
- `tests/`: Pytest tests. Current tests cover Markdown rendering and PRD URL parsing.
- `prompts/`: Prompt assets used by the application.

## Build, Test, and Development Commands

Set up a local editable environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Run lint checks with Ruff:

```bash
ruff check .
```

Start the Feishu long-connection listener:

```bash
casepilot listen
```

Run one PRD link manually:

```bash
casepilot generate --prd-url "https://my.feishu.cn/wiki/xxx"
```

## Coding Style & Naming Conventions

Use Python 3.11 syntax and keep code compatible with the settings in `pyproject.toml`. Ruff is configured with a 100-character line length and `py311` target. Prefer typed functions, explicit Pydantic models, and small modules that match the existing package boundaries. Use `snake_case` for functions, variables, and modules; use `PascalCase` for classes and Pydantic models.

## Testing Guidelines

Use Pytest. Place tests under `tests/` and name files `test_*.py`. Test functions should be named `test_<behavior>`. Add focused tests for parser, renderer, workflow, and Feishu utility changes. Run `pytest` before submitting changes; run `ruff check .` when touching Python code.

## Commit & Pull Request Guidelines

This repository currently has no Git commit history to infer a project-specific convention from. Until one is established, use short imperative commit messages such as `Add URL parser tests` or `Fix markdown table escaping`.

Pull requests should include a clear summary, the commands run for verification, linked issue or task context when available, and screenshots or sample generated Markdown when output formatting changes.

## Security & Configuration Tips

Do not commit app secrets, Feishu credentials, OpenAI keys, or `.env` files. Configure secrets through `.env` or deployment environment variables. For local document access through `lark-cli`, set:

```bash
CASEPILOT_DOC_BACKEND=lark_cli
```
