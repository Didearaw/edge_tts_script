import asyncio
import edge_tts
import pyperclip
import os
import re
import time
import pygame
import sys
from datetime import datetime

# --- НАСТРОЙКИ ПУТЕЙ ---
BASE_DIR = r"C:\Users\Admin\Downloads\Voices"
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
VOICE = "ru-RU-SvetlanaNeural" 
SPEED = "+5%" 

# Создаем папку для аудио, если её нет
if not os.path.exists(AUDIO_DIR):
    os.makedirs(AUDIO_DIR)

def clean_text_final(text):
    """Очистка текста от мусора Obsidian и эмодзи."""
    # Убираем YAML-шапку
    text = re.sub(r"^---.*?---", "", text, flags=re.DOTALL)
    # Оставляем только буквы, цифры и базовые знаки (убираем эмодзи)
    text = re.sub(r'[^\w\s\d.,!?;:\-()\"\'«»]', ' ', text)
    # Убираем разметку списков и чекбоксов
    text = re.sub(r"-\s\[[ xX]\]", "", text)
    text = re.sub(r"#+\s", " ", text)
    # Ссылки Obsidian
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    
    # Исправление произношения
    replacements = {"Git": "Гит", "merge": "мёрдж", "conflict": "конфлИкт", "Obsidian": "Обсидиан"}
    for eng, rus in replacements.items():
        text = re.sub(eng, rus, text, flags=re.IGNORECASE)
    
    return " ".join(text.split()).strip()

def generate_filename(text):
    """Создает имя: Текст_ГГГГММДД_ЧЧММСС.mp3"""
    # Берем первые 40 символов для названия (чуть больше, чтобы было понятнее)
    header = text[:40].strip()
    # Чистим от запрещенных символов Windows
    header = re.sub(r'[\\/*?:"<>|.]', "", header)
    
    # Метка времени
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Склеиваем: Название + Дата
    return f"{header}_{timestamp}.mp3"

async def main():
    raw_text = pyperclip.paste()
    if not raw_text or len(raw_text.strip()) < 2:
        print("📋 Буфер обмена пуст!")
        return

    cleaned_text = clean_text_final(raw_text)
    
    # Генерируем имя (Текст в начале)
    filename = generate_filename(cleaned_text)
    full_path = os.path.join(AUDIO_DIR, filename)

    print(f"⏳ Светлана прогружает аудио: {filename}")

    try:
        # 1. Синтез
        communicate = edge_tts.Communicate(cleaned_text, VOICE, rate=SPEED)
        await communicate.save(full_path)

        # 2. Воспроизведение
        pygame.mixer.init()
        pygame.mixer.music.load(full_path)
        
        print(f"▶️ Читаю... (Файл сохранен: audio\\{filename})")
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.5)
            
        pygame.mixer.quit()
        print(f"\n✅ Готово.")

    except Exception as e:
        print(f"\n❌ Ошибка: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)