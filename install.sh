#!/bin/bash

echo "Setting up Shorty URL Shortener..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required but not installed."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "pip3 is required but not installed."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install the package
echo "Installing shorty..."
pip install -e .

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your database and Redis settings."
fi

# Initialize database
echo "Initializing database..."
python database.py

echo ""
echo "Installation complete!"
echo ""
echo "To use shorty:"
echo "1. Make sure MySQL and Redis are running"
echo "2. Activate the virtual environment: source venv/bin/activate"
echo "3. Run: shorty <url>"
echo ""
echo "Example: shorty https://www.google.com"