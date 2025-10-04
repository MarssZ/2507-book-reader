# Repository Guidelines

## Project Structure & Module Organization
- `main.py` offers a minimal CLI entrypoint; extend it when exposing new automation flows.
- `src/pdf_splitter.py` houses the `PDFSplitter` class; keep additional modules in `src/` and mirror their public helpers under clear class or function boundaries.
- `books/` stores source PDFs used during development, while `output/` is created automatically for chapter exports; avoid committing large binaries from either folder.
- `tests/` contains runnable examples such as `test_split.py` that double as smoke tests—use this folder for any reproducible scenarios or fixtures.
- Knowledge assets (`docs/`, `cards/`, `trees/`, etc.) document research notes; update them only when changes influence developer workflows.

## Build, Test, and Development Commands
- `uv sync` installs dependencies in the pinned environment.
- `uv run python main.py` exercises the CLI stub to confirm packaging still works.
- `uv run python tests/test_split.py` runs the principal split workflow; adapt chapter tuples inside before executing.
- `uv run python -m pytest` is the recommended entry point once you add formal pytest suites; configure temporary files under `output/` so runs stay idempotent.

## Coding Style & Naming Conventions
- Target Python 3.12, use four-space indentation, and include type hin
- ts on all public call sites.
- Name modules and functions in `snake_case`, classes in `PascalCase`, and keep filenames descriptive (e.g., `pdf_splitter.py`).
- Prefer concise docstrings and inline f-strings for user-facing status messages; keep logs bilingual only when the runtime output requires it.
- Before opening a PR, run `uv run python -m compileall src` to catch syntax issues, and ensure files remain UTF-8 encoded.

## Testing Guidelines
- Favor scenario-based scripts in `tests/` for now; ensure each script exposes a `main()` entry so it can be driven with `uv run python <script>`.
- When introducing automated tests, co-locate fixtures under `tests/resources/` and clean up any generated PDFs in `output/`.
- Document the chapter boundaries used in custom runs so others can reproduce your outputs and compare page counts.

## Commit & Pull Request Guidelines
- Follow the existing convention `type: summary` (e.g., `feat: 支持章节批量导出`) and scope components with parentheses when necessary (`feat(splitter): ...`).
- Reference related issues or discussion threads in the PR description, list manual verification steps, and attach screenshots or sample filenames when output formats change.
- Keep PRs focused: isolate refactors from behavior changes, and flag any large PDF assets for reviewer download rather than committing them.
