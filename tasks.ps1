param([Parameter(Position = 0)][ValidateSet("install", "dev", "test", "lint", "fmt", "seed", "demo")][string]$Task = "dev")

if ($Task -eq "demo") {
    docker compose up --build
    return
}

Push-Location (Join-Path $PSScriptRoot "backend")
try {
    switch ($Task) {
        "install" { uv sync --extra dev }
        "dev"     { uv run uvicorn app.main:app --reload --port 8000 }
        "test"    { uv run pytest }
        "lint"    { uv run ruff check .; uv run ruff format --check .; uv run mypy }
        "fmt"     { uv run ruff check . --fix; uv run ruff format . }
        "seed"    { $env:DEMO_MODE = "true"; uv run python -m app.seed }
    }
}
finally {
    Pop-Location
}
