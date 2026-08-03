# Backend

FastAPI backend for Journal Converter 3.0.

## Prerequisites

- Python 3.12+
- `pip`

## Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
copy .env.example .env
```

## Run

```powershell
uvicorn app.main:app --reload
```

## Test

```powershell
pytest
```

## Lint

```powershell
ruff check .
```

## Format

```powershell
ruff format .
```

