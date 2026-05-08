# Project Service

## Test Cases

Run all commands from this folder:

```bash
cd backend/services/project
```

Install test dependencies:

```bash
uv sync --all-extras --dev
```

Run all tests:

```bash
uv run pytest
```

Run a single test file:

```bash
uv run pytest tests/test_<name>.py
```

Run tests with coverage:

```bash
uv run pytest --cov=app --cov-report=term-missing
```
