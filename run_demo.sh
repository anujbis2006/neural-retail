#!/bin/bash
# NeuralRetail — Quick demo launcher
# Run this after pasting all source code files

echo "=== NeuralRetail Demo Launcher ==="

# Option 1: Just the dashboard (no Docker needed)
echo ""
echo "1. Dashboard only (runs on demo/synthetic data):"
echo "   streamlit run src/dashboard/app.py"
echo ""

# Option 2: API only
echo "2. API only:"
echo "   uvicorn src.serving.api:app --host 0.0.0.0 --port 8000 --reload"
echo ""

# Option 3: Full stack
echo "3. Full stack (requires Docker):"
echo "   docker compose up -d"
echo ""

# Check which Python packages are available
echo "=== Checking dependencies ==="
python -c "import streamlit; print('streamlit ✅')" 2>/dev/null || echo "streamlit ❌ (pip install streamlit)"
python -c "import fastapi; print('fastapi ✅')" 2>/dev/null || echo "fastapi ❌ (pip install fastapi uvicorn)"
python -c "import plotly; print('plotly ✅')" 2>/dev/null || echo "plotly ❌ (pip install plotly)"
python -c "import sklearn; print('scikit-learn ✅')" 2>/dev/null || echo "scikit-learn ❌"
python -c "import xgboost; print('xgboost ✅')" 2>/dev/null || echo "xgboost ❌"
python -c "import lightgbm; print('lightgbm ✅')" 2>/dev/null || echo "lightgbm ❌"
python -c "import mlflow; print('mlflow ✅')" 2>/dev/null || echo "mlflow ❌"
