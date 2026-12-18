#!/bin/bash
# Launch the Ifá Binary Prototype (backend + frontend)

cd "$(dirname "$0")"

echo "Installing dependencies if needed..."
pip install -q -r requirements.txt

echo ""
echo "Starting Ifá Binary Prototype on http://0.0.0.0:8000"
echo "Open http://localhost:8000 in your browser"
echo "Press Ctrl+C to stop"
echo ""

cd backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
