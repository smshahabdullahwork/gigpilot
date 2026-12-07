param([Parameter(Position = 0)][ValidateSet("install", "dev", "test", "lint", "fmt")][string]$Task = "dev")

Push-Location (Join-Path $PSScriptRoot "backend")
try {
    switch ($Task) {
        "install" { uv sync --extra dev }
        "dev"     { uv run uvicorn app.main:app --reload --port 8000 }
        "test"    { uv run pytest }
        "lint"    { uv run ruff check .; uv run ruff format --check . }
        "fmt"     { uv run ruff check . --fix; uv run ruff format . }
    }
}
finally {
    Pop-Location
}
