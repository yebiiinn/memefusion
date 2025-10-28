#!/bin/bash

# MemeFusion Backend 실행 스크립트

echo "🚀 Starting MemeFusion Backend..."
echo ""

# Ensure we run from the script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Port configuration (arg1 or $PORT, default 8000)
PORT="${1:-${PORT:-8000}}"

# 가상환경 활성화
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "⚠ Virtual environment not found. Run setup.sh first."
    exit 1
fi

# 백엔드 실행
echo "✓ Starting FastAPI server on port $PORT..."
"$SCRIPT_DIR/.venv/bin/python" -m uvicorn backend.main:app --reload --host 0.0.0.0 --port "$PORT"

