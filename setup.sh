#!/bin/bash

echo "Setting up Sales Analytics System..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p logs
mkdir -p cache

# Set permissions
chmod +x scripts/*.py

# Create .env file if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Please edit .env file with your database credentials"
fi

echo "Setup complete!"
echo "Next steps:"
echo "1. Edit .env file with your database credentials"
echo "2. Run: python scripts/setup_analytics_db.py"
echo "3. Run: python scripts/full_etl.py --type=full"
echo "4. Run: python app.py"