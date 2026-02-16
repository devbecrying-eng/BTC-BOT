@echo off
echo ========================================
echo Installing Analysis Bot Dependencies
echo ========================================
echo.
echo Installing Anthropic SDK...
pip install anthropic --break-system-packages
echo.
echo Installing other requirements...
pip install -r requirements_modern.txt --break-system-packages
echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Get your Claude API key from console.anthropic.com
echo 2. Run: streamlit run btc_detector_modern.py
echo 3. Scroll to bottom for Analysis Bot section
echo 4. Upload screenshots and analyze!
echo.
pause
