# Repository Guidelines

This document provides guidelines for contributing to Freefall-Voyager, a monorepo project combining Python and Rust components for building a native desktop automation agent.

## Project Structure & Module Organization

The repository uses a monorepo layout with distinct directories:

| Directory | Purpose |
|-----------|---------|
| src/ | Python brain code, core logic, providers, deciders |
| clients/ | Rust clients (Windows/macOS/Linux backends), Tauri app |
| protocol/ | Protocol schemas and message formats |
| 	ests/ | Comprehensive test suite for all modules |
| scripts/ | Build automation, utilities, CI configuration |

Source code is primarily in Python 3.12+ (with Rust clients), tests follow a pytest-based structure, and assets/builds are kept separate from source to avoid git bloat.

## Build, Test, and Development Commands

`ash
# Setup development environment (Python or uv)
py -3.12 -m venv .venv          # Windows
uv venv --python 3.12 .venv     # Cross-platform

# Install dependencies with dev extras
.venv/bin/python -m pip install -e ".[dev]"
# Or: uv pip install --python .venv/bin/python -e ".[dev]"

# Run tests (offline only, no real screen access)
.venv/bin/python -m pytest -p no:cacheprovider
# Windows: .\.venv\Scripts\python.exe -m pytest

# Build/release the desktop app
make app               # macOS/Linux stable build with signing
make app-adhoc         # Ad-hoc signature, requires re-authorization
`

For Rust clients: cargo test (requires ustup) and Windows backends need x86_64-pc-windows-msvc target added.

## Coding Style & Naming Conventions

- **Python:** Use 4-space indentation with uff format. Type hints required; follow PEP 8 naming (snake_case for functions/vars, PascalCase for classes).
- **Rust:** Use cargo fmt and clippy. Naming follows Rust conventions (snake_case for modules/functions).
- **General:** One-word entry points for CLI commands (e.g., reefall serve, reefall run). No trailing whitespace; use UTF-8 everywhere.
- **Linting Tools:** Ruff (Python) + Clippy (Rust) for formatting and linting checks; pin versions in .tools/.

## Testing Guidelines

All tests must be offline by default—use mocks (providers/fake.py, decide/fake.py, httpx.MockTransport) rather than real screen access. Line coverage targets =80% for core modules.

**Test naming pattern:** 	est_<scope>_<case>.py (e.g., 	est_voice_e2e.py, 	est_windows_input.py). Run full suite with pytest -p no:cacheprovider. CI runs all tests plus lint and schema validation before merge.

## Commit & Pull Request Guidelines

**Commit message format:** Follow conventional commits with a short title + description:

`	ext
fix: resolve crash when voice input exceeds buffer size

Add padding logic to prevent overflow. Related: #123
`

- **Title:** <50 chars, imperative mood, one word action verb.
- **Body:** Explain why the change and how it was tested; link related issues/PRs.

**Pull Request Requirements:**
1. CI passes (make ci): lint, all tests with coverage =80%, Rust clippy check.
2. Security scan clears (gitleaks, pip-audit, cargo-deny).
3. Describe changes, test strategy, and link any relevant issues.
4. Include screenshots/demos only if the change is UI/UX related.

## Additional Guidelines

- **Tests stay offline:** No network or real screen injection; use synthetic frames.
- **Dry-run default:** Any input modification requires safety gate (via ct/executor.py).
- **No secrets in code:** Store API keys in Windows Credential Manager/macOS Keychain; never commit credentials.
- **Pin dependencies:** Specify exact versions for new packages with rationale.

For more details, see [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).