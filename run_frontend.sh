#!/bin/bash

# MemeFusion Frontend 실행 스크립트

echo "🎨 Starting MemeFusion Frontend..."
echo ""

# Ensure we run from the script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Port configuration (arg1 or $PORT, default 8501)
PORT="${1:-${PORT:-8501}}"

# 가상환경 활성화
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "⚠ Virtual environment not found. Run setup.sh first."
    exit 1
fi

# 프론트엔드 실행
echo "✓ Starting Streamlit app on port $PORT..."
streamlit run app/app.py --server.address 0.0.0.0 --server.port "$PORT"

