@echo off
chcp 65001 >nul
set HF_HOME=D:\.cache\huggingface
set PIP_CACHE_DIR=D:\.cache\pip
set TORCH_HOME=D:\.cache\torch
set TRANSFORMERS_OFFLINE=1
set HF_OFFLINE=1
set DEEPSEEK_API_KEY=sk-49e032ea2d434a7191875b5f25e06d84
cd /d "D:\AI Agent Intern"
call venv\Scripts\activate
streamlit run src\app.py
pause
