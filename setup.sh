#!/bin/bash

# MemeFusion Setup Script
# macOS/Linux용 설치 스크립트

echo "=========================================="
echo "🎭 MemeFusion Setup"
echo "=========================================="
echo ""

# 1. Python 버전 확인
echo "📌 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"
echo ""

# 2. 가상환경 생성
echo "📌 Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "⚠ Virtual environment already exists. Skipping..."
else
    python3 -m venv .venv
    echo "✓ Virtual environment created"
fi
echo ""

# 3. 가상환경 활성화
echo "📌 Activating virtual environment..."
source .venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# 4. pip 업그레이드
echo "📌 Upgrading pip..."
pip install --upgrade pip
echo ""

# 5. 패키지 설치
echo "📌 Installing required packages..."
pip install -r requirements.txt
echo "✓ Packages installed"
echo ""

# 6. 디렉토리 구조 확인
echo "📌 Checking directory structure..."
mkdir -p data/templates
mkdir -p outputs
mkdir -p docs
echo "✓ Directories created"
echo ""

# 7. .env 파일 생성 (없을 경우)
if [ ! -f ".env" ]; then
    echo "📌 Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created (please edit it with your API keys)"
else
    echo "⚠ .env file already exists"
fi
echo ""

# 8. 완료
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Add meme template images to data/templates/"
echo "   - See data/templates/README.md for instructions"
echo ""
echo "2. Start the backend server:"
echo "   uvicorn backend.main:app --reload --port 8000"
echo ""
echo "3. In another terminal, start the frontend:"
echo "   streamlit run app/app.py"
echo ""
echo "4. Open browser at:"
echo "   Frontend: http://localhost:8501"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "⚠ Note: First run will download ~500MB of AI models"
echo "=========================================="

