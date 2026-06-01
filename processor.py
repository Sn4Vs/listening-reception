"""
Обработчик аудиочанков.
Находит новые файлы, транскрибирует через WhisperX, сохраняет в БД.
"""

import os
import time
import sqlite3
import yaml
import json
import datetime
import warnings
warnings.filterwarnings("ignore")

# Загружаем конфиг
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

AUDIO_DIR = config["audio"]["output_dir"]
DB_PATH = config["database"]["path"]
WHISPER_MODEL = config["whisper"]["model"]
WHISPER_DEVICE = config["whisper"]["device"]

# Инициализация БД
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chunk_name TEXT,
            full_text TEXT,
            segments TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dialogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chunk_name TEXT,
            speaker TEXT,
            text TEXT,
            start_time REAL,
            end_time REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    return conn

# Загружаем WhisperX один раз
print("⏳ Загружаю модель WhisperX...")
import whisperx

model = whisperx.load_model(WHISPER_MODEL, WHISPER_DEVICE, language="ru")
print(f"✅ Модель {WHISPER_MODEL} загружена\n")

# Уже обработанные файлы
processed_files = set()

def process_file(filepath, conn):
    """Транскрибирует один аудиофайл"""
    filename = os.path.basename(filepath)
    
    if filename in processed_files:
        return
    
    print(f"📝 Обрабатываю: {filename}")
    
    try:
        # Загружаем аудио
        audio = whisperx.load_audio(filepath)
        
        # Транскрибация
        result = model.transcribe(audio, batch_size=8)
        
        # Сохраняем полный текст
        full_text = " ".join([seg["text"] for seg in result["segments"]])
        
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transcripts (chunk_name, full_text, segments) VALUES (?, ?, ?)",
            (filename, full_text, json.dumps(result["segments"], ensure_ascii=False))
        )
        
        # Сохраняем сегменты с говорящим (диаризацию)
        for seg in result["segments"]:
            cursor.execute(
                "INSERT INTO dialogs (chunk_name, speaker, text, start_time, end_time) VALUES (?, ?, ?, ?, ?)",
                (filename, "speaker_unknown", seg["text"], seg["start"], seg["end"])
            )
        
        conn.commit()
        processed_files.add(filename)
        print(f"✅ Готово: {filename} — {len(full_text)} символов\n")
        
    except Exception as e:
        print(f"❌ Ошибка обработки {filename}: {e}\n")

def main():
    conn = init_db()
    print(f"🔍 Слежу за папкой: {AUDIO_DIR}")
    print(f"   Нажми Ctrl+C чтобы остановить\n")
    
    try:
        while True:
            # Ищем WAV-файлы
            if os.path.exists(AUDIO_DIR):
                files = sorted([f for f in os.listdir(AUDIO_DIR) if f.endswith('.wav')])
                
                for f in files:
                    filepath = os.path.join(AUDIO_DIR, f)
                    process_file(filepath, conn)
            
            time.sleep(10)  # Проверяем каждые 10 секунд
            
    except KeyboardInterrupt:
        print("\n⏹ Обработчик остановлен")
        conn.close()

if __name__ == "__main__":
    main()