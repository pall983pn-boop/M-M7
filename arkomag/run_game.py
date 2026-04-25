#!/usr/bin/env python3
"""
Быстрый старт игры "Аркомаг"

Запустите этот скрипт для немедленного начала игры!
"""

import subprocess
import sys
import os

def check_pygame():
    """Проверяет, установлен ли pygame."""
    try:
        import pygame
        return True
    except ImportError:
        return False

def install_pygame():
    """Устанавливает pygame."""
    print("📦 Установка pygame...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame", "--quiet"])
    print("✅ Pygame установлен!\n")

def main():
    # Проверяем pygame
    if not check_pygame():
        print("⚠️  Pygame не найден!")
        install_pygame()
    
    # Запускаем игру
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_py = os.path.join(script_dir, "main.py")
    
    print("🏰 Запуск игры 'Аркомаг'...\n")
    print("=" * 50)
    
    try:
        subprocess.run([sys.executable, main_py], check=True)
    except KeyboardInterrupt:
        print("\n\n👋 Игра завершена пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
