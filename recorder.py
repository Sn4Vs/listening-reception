"""
Захват звука с микрофона.
Пишет аудио чанками по 5 минут в папку audio/.
"""

import sounddevice as sd
import numpy as np
import wave
import datetime
import os
import yaml
import time
import threading

# Загружаем конфиг
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

SAMPLE_RATE = config["audio"]["sample_rate"]
CHANNELS = config["audio"]["channels"]
CHUNK_MINUTES = config["audio"]["chunk_minutes"]
OUTPUT_DIR = config["audio"]["output_dir"]
DEVICE = config["audio"]["device"]

os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"🎤 Запись звука запущена")
print(f"   Частота: {SAMPLE_RATE} Гц")
print(f"   Чанки по: {CHUNK_MINUTES} мин")
print(f"   Папка: {OUTPUT_DIR}")
print(f"   Нажми Ctrl+C чтобы остановить\n")

def save_chunk(audio_data, filename):
    """Сохраняет массив numpy в WAV-файл"""
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)  # 16 бит
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_data.tobytes())
    print(f"💾 Сохранён: {filename}")

def record_loop():
    """Бесконечный цикл записи"""
    while True:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(OUTPUT_DIR, f"chunk_{timestamp}.wav")
        
        print(f"🔴 Запись чанка: {timestamp} ({CHUNK_MINUTES} мин)...")
        
        # Записываем чанк
        chunk_samples = int(SAMPLE_RATE * 60 * CHUNK_MINUTES)
        audio = sd.rec(chunk_samples, samplerate=SAMPLE_RATE, 
                       channels=CHANNELS, dtype='int16', device=DEVICE)
        sd.wait()  # Ждём пока запишется
        
        # Сохраняем в отдельном потоке чтобы не задерживать запись
        threading.Thread(target=save_chunk, args=(audio, filename)).start()

if __name__ == "__main__":
    try:
        record_loop()
    except KeyboardInterrupt:
        print("\n⏹ Запись остановлена")