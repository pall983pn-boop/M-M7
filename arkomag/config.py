"""
config.py - Настройки игры "Аркомаг"

Здесь хранятся все константы: размеры окна, цвета, параметры юнитов.
Можно менять настройки здесь, не трогая основной код.

Пример использования:
    from config import SCREEN_WIDTH, UNIT_STATS
    print(f"Ширина экрана: {SCREEN_WIDTH}")
"""

from typing import Dict, Tuple

# === НАСТРОЙКИ ОКНА ===
SCREEN_WIDTH: int = 1024  # Ширина окна игры (пикселей)
SCREEN_HEIGHT: int = 768  # Высота окна игры (пикселей)
FPS: int = 60  # Кадров в секунду (чем больше, тем плавнее)

# === НАСТРОЙКИ ДОСКИ ===
BOARD_SIZE: int = 8  # Размер поля 8x8
CELL_SIZE: int = 80  # Размер одной клетки (пикселей)
BOARD_OFFSET_X: int = 50  # Отступ доски слева
BOARD_OFFSET_Y: int = 50  # Отступ доски сверху

# === ЦВЕТА (RGB формат) ===
# Представь палитру художника: каждый цвет - это смесь красного, зелёного и синего (0-255)
COLOR_WHITE: Tuple[int, int, int] = (255, 255, 255)
COLOR_BLACK: Tuple[int, int, int] = (0, 0, 0)
COLOR_RED: Tuple[int, int, int] = (200, 50, 50)
COLOR_GREEN: Tuple[int, int, int] = (50, 200, 50)
COLOR_BLUE: Tuple[int, int, int] = (50, 50, 200)
COLOR_YELLOW: Tuple[int, int, int] = (200, 200, 50)
COLOR_GRAY: Tuple[int, int, int] = (128, 128, 128)
COLOR_LIGHT_GRAY: Tuple[int, int, int] = (200, 200, 200)
COLOR_DARK_GRAY: Tuple[int, int, int] = (64, 64, 64)
COLOR_BROWN: Tuple[int, int, int] = (139, 69, 19)
COLOR_GOLD: Tuple[int, int, int] = (255, 215, 0)

# Цвета клеток (как шахматная доска)
COLOR_CELL_LIGHT: Tuple[int, int, int] = (240, 240, 240)
COLOR_CELL_DARK: Tuple[int, int, int] = (180, 180, 180)

# Цвета выделения
COLOR_HIGHLIGHT_MOVE: Tuple[int, int, int] = (100, 255, 100)  # Зелёный для хода
COLOR_HIGHLIGHT_ATTACK: Tuple[int, int, int] = (255, 100, 100)  # Красный для атаки
COLOR_HIGHLIGHT_SELECTED: Tuple[int, int, int] = (255, 255, 0)  # Жёлтый для выбранного

# === ПАРАМЕТРЫ ЮНИТОВ ===
# Формат: {название: {атака, защита, дальность, символ}}
# Символ - это буква для отображения (как в старых играх)
UNIT_STATS: Dict[str, Dict] = {
    "flag": {
        "name": "Флаг",
        "attack": 0,
        "defense": 0,
        "range": 0,
        "symbol": "F",
        "description": "Цель игры! Потерял флаг = проиграл",
        "movable": False  # Флаг нельзя двигать
    },
    "knight": {
        "name": "Рыцарь",
        "attack": 5,
        "defense": 5,
        "range": 1,  # Ближний бой (соседняя клетка)
        "symbol": "K",
        "description": "Как отличник: сбалансирован, но не гений. Бьет рядом.",
        "movable": True
    },
    "archer": {
        "name": "Лучник",
        "attack": 4,
        "defense": 2,
        "range": 2,  # Стреляет через клетку
        "symbol": "A",
        "description": "Хрупкий, но бьет издалека. Как снайпер в кустах.",
        "movable": True
    },
    "infantry": {
        "name": "Пехотинец",
        "attack": 3,
        "defense": 7,
        "range": 1,
        "symbol": "I",
        "description": "Танк среди юнитов. Особенно хорош против Рыцарей!",
        "movable": True,
        "bonus_vs": "knight"  # Бонус против рыцарей
    },
    "tower": {
        "name": "Башня",
        "attack": 6,
        "defense": 4,
        "range": 3,  # Бьёт далеко!
        "symbol": "T",
        "description": "Стоит как вкопанная, но стреляет больно. Стационарная турель.",
        "movable": False  # Башню нельзя двигать
    }
}

# === ИГРОВЫЕ ПАРАМЕТРЫ ===
MAX_PLAYERS: int = 4  # Максимум игроков
STARTING_GOLD: int = 10  # Стартовое золото (можно использовать для покупки юнитов)
MAX_TURNS: int = 50  # Максимальное количество ходов до конца игры

# Стоимость юнитов (если будем добавлять экономику)
UNIT_COSTS: Dict[str, int] = {
    "knight": 3,
    "archer": 2,
    "infantry": 2,
    "tower": 4
}

# === НАСТРОЙКИ ИИ ===
AI_LEVELS = {
    "beginner": "Новичок",  # Случайные ходы
    "experienced": "Опытный",  # Простые эвристики
    "master": "Мастер"  # Оценка угроз
}

# === ПУТИ К ФАЙЛАМ ===
LOG_FILE: str = "arkomag_log.txt"  # Файл для логов
SAVE_FILE: str = "savegame.json"  # Файл для сохранений

# === ШРИФТЫ ===
FONT_SIZE_LARGE: int = 36
FONT_SIZE_MEDIUM: int = 24
FONT_SIZE_SMALL: int = 18
