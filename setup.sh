#!/bin/bash

set -e

echo "🎨 Setting up Genga Studio..."

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check Node.js version
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

# Setup Backend
echo ""
echo "📦 Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Installing Playwright browsers..."
playwright install chromium

echo "Creating storage directories..."
mkdir -p storage/inputs/logos
mkdir -p storage/inputs/products
mkdir -p storage/outputs
mkdir -p storage/assets

echo "Initializing database..."
python migrate_db.py

cd ..

# Setup Frontend
echo ""
echo "🎨 Setting up frontend..."
cd frontend

echo "Installing Node.js dependencies..."
npm install

cd ..

# Create .env template if it doesn't exist
if [ ! -f "backend/.env" ]; then
    echo ""
    echo "📝 Creating .env template..."
    cat > backend/.env << EOF
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

EOF
    echo "⚠️  Please edit backend/.env and add your OpenAI API key"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "  1. Backend:  cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "  2. Frontend: cd frontend && npm run dev"
echo ""
echo "Don't forget to set your OPENAI_API_KEY in backend/.env"

