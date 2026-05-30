#!/bin/bash
# 學生學習成效 Dashboard — 一鍵啟動腳本
# 使用方式：在終端機執行 bash run.sh

echo "================================================"
echo "  學生學習成效 Dashboard"
echo "  Student Performance & Placement Analysis"
echo "================================================"

# 確認 Python 可用
if ! command -v python3 &> /dev/null; then
    echo "❌ 找不到 python3，請先安裝 Python 3.9+"
    exit 1
fi

# 安裝依賴套件
echo ""
echo "🔧 安裝所需套件..."
pip install -r requirements.txt -q

# 確認資料集存在
if [ ! -f "../student_dataset_10000_rows.csv" ] && [ ! -f "student_dataset_10000_rows.csv" ]; then
    echo "⚠️  找不到 student_dataset_10000_rows.csv"
    echo "   請將 CSV 檔案放在 student_dashboard 資料夾內或上一層資料夾"
    exit 1
fi

echo ""
echo "✅ 啟動 Dashboard..."
echo "   瀏覽器將自動開啟 http://localhost:8501"
echo ""
streamlit run app.py
