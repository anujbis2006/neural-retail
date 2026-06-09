#!/bin/bash
# NeuralRetail — Quick demo launcher

set -e

echo "=== NeuralRetail Demo Launcher ==="

echo "1. Dashboard only (runs on demo/synthetic data):"
echo "   streamlit run src/dashboard/app.py"
echo ""
echo "2. API only:"
echo "   uvicorn src.serving.api:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "=== Checking dependencies ==="
python -c "import streamlit; print('streamlit ✅')" 2>/dev/null || echo "streamlit ❌ (pip install streamlit)"
python -c "import fastapi; print('fastapi ✅')" 2>/dev/null || echo "fastapi ❌ (pip install fastapi uvicorn)"
python -c "import plotly; print('plotly ✅')" 2>/dev/null || echo "plotly ❌ (pip install plotly)"
python -c "import sklearn; print('scikit-learn ✅')" 2>/dev/null || echo "scikit-learn ❌"
python -c "import xgboost; print('xgboost ✅')" 2>/dev/null || echo "xgboost ❌"
python -c "import lightgbm; print('lightgbm ✅')" 2>/dev/null || echo "lightgbm ❌"
