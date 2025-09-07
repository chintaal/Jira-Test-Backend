#!/bin/bash

# Environment setup script for Jira AI Chatbot
echo "🚀 Setting up Jira AI Chatbot environment..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed. Please install Python 3.8+ and try again."
    exit 1
fi

echo "✅ Python 3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env configuration file..."
    cat > .env << EOL
# Jira Configuration
JIRA_BASE_URL=https://spiked.atlassian.net
JIRA_EMAIL=chiragnagpal05@gmail.com
JIRA_API_TOKEN=ATATT3xFfGF0T75VQ_W9hLR0e5zKN2p3cFKnwZ8IFn-S2TqU8sQQzwFAaHfAzV6aZI3vV8CJBHNFJi6WKR2xGR5Iv-3YmvF-47oc0pNGXWFnBGKWM0VnNYLW1QFgIDhLUCwOGnGIjgPdvhZzM1YxPXFmDC4=E9B1A39B

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_PORT=9000
DEBUG=true
EOL
    echo "⚠️  Please update the .env file with your actual OpenAI API key!"
fi

echo ""
echo "🎉 Environment setup complete!"
echo ""
echo "🚀 To start the application:"
echo "   1. Backend: python app.py"
echo "   2. Frontend: cd frontend && npm install && npm run dev"
echo ""
echo "📝 Don't forget to:"
echo "   - Add your OpenAI API key to .env file"
echo "   - Verify your Jira credentials in .env file"
echo ""
