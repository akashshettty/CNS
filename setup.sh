#!/bin/bash

# Complete Setup and Installation Guide for IDS System

set -e

echo "=================================================="
echo "IDS System - Installation and Setup"
echo "=================================================="

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Backend Setup
echo -e "${BLUE}[1/5] Setting up Backend Environment...${NC}"
python -m venv venv
source venv/Scripts/activate  # For Windows: venv\Scripts\activate

echo -e "${BLUE}[2/5] Installing Backend Dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# Create directories
mkdir -p backend/ml
mkdir -p logs

echo -e "${GREEN}✓ Backend setup complete${NC}"

# Frontend Setup
echo -e "${BLUE}[3/5] Setting up Frontend Environment...${NC}"
cd frontend
npm install
cd ..

echo -e "${GREEN}✓ Frontend setup complete${NC}"

# Database Initialization
echo -e "${BLUE}[4/5] Initializing Database...${NC}"
python -c "
from backend.app import create_app
app = create_app('development')
with app.app_context():
    print('✓ Database initialized successfully')
"

echo -e "${GREEN}✓ Database setup complete${NC}"

# Create .env file
echo -e "${BLUE}[5/5] Creating Configuration Files...${NC}"
cat > .env << 'EOF'
# Flask Configuration
FLASK_ENV=development
FLASK_APP=backend.app
SECRET_KEY=dev-secret-key-change-in-production
JWT_SECRET_KEY=jwt-secret-key-change-in-production

# Database
DATABASE_URL=sqlite:///ids_system.db

# Encryption
ENCRYPTION_KEY=change-this-to-32-char-key!!!!!

# Model
MODEL_PATH=backend/ml/trained_model.pkl
FEATURE_COLUMNS=backend/ml/feature_columns.json

# Security
CONFIDENCE_THRESHOLD=0.6
EOF

echo -e "${GREEN}✓ Configuration file created${NC}"

echo ""
echo -e "${GREEN}=================================================="
echo "✓ Installation Complete!"
echo "==================================================${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo "1. Start the backend server:"
echo -e "   ${BLUE}python -m flask run${NC}"
echo ""
echo "2. In another terminal, start the frontend:"
echo -e "   ${BLUE}cd frontend && npm run dev${NC}"
echo ""
echo "3. Open your browser and navigate to:"
echo -e "   ${BLUE}http://localhost:5173${NC}"
echo ""
echo "4. Login with demo credentials:"
echo -e "   ${BLUE}Username: admin${NC}"
echo -e "   ${BLUE}Password: admin@123${NC}"
echo ""
echo -e "${YELLOW}Configuration:${NC}"
echo "- Backend API: http://localhost:5000"
echo "- Frontend: http://localhost:5173"
echo "- Database: SQLite (ids_system.db)"
echo ""
