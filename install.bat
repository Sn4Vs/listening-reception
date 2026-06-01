@echo off
echo ============================================
echo  Установка "Слушающий ресепшн"
echo ============================================
echo.

echo [1/3] Устанавливаю зависимости Python...
pip install -r requirements.txt

echo.
echo [2/3] Проверяю установку...
python -c "import sounddevice; print('sounddevice OK')"
python -c "import whisperx; print('whisperx OK')"
python -c "import streamlit; print('streamlit OK')"

echo.
echo [3/3] Создаю папки...
mkdir audio 2>nul
mkdir transcripts 2>nul
mkdir logs 2>nul

echo.
echo ============================================
echo  Установка завершена!
echo.
echo  Для запуска:
echo    1. python recorder.py   (захват звука)
echo    2. python processor.py  (транскрибация)
echo    3. streamlit run app.py (веб-интерфейс)
echo ============================================
pause