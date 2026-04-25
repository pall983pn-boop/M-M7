"""
unit.py - Классы юнитов и боевая механика

Здесь описаны все типы юнитов: их характеристики, движение и сражения.
Каждый юнит — это как персонаж в RPG: у него есть имя, сила, защита и особенности.

Пример использования:
    knight = Unit("knight", player_id=1)
    print(f"{knight.name} готов к бою!")
"""

from typing import Optional, Tuple, List
from config import UNIT_STATS, BOARD_SIZE


class Unit:
    """
    Класс Юнита — базовый класс для всех существ на поле.
    
    Атрибуты:
        unit_type (str): тип юнита ("knight", "archer", etc.)
        player_id (int): номер игрока (1-4), которому принадлежит юнит
        x, y (int): координаты на доске (0-7)
        has_moved (bool): ходил ли юнит в этот ход
        has_attacked (bool): атаковал ли юнит в этот ход
    
    Пример:
        >>> knight = Unit("knight", player_id=1, x=3, y=4)
        >>> print(knight)
        Рыцарь (игрок 1) на (3, 4)
    """
    
    def __init__(self, unit_type: str, player_id: int, x: int = 0, y: int = 0):
        """
        Создаёт нового юнита.
        
        Args:
            unit_type: тип юнита из UNIT_STATS
            player_id: номер игрока (1-4)
            x, y: начальные координаты
        """
        if unit_type not in UNIT_STATS:
            raise ValueError(f"Неизвестный тип юнита: {unit_type}")
        
        self.unit_type = unit_type
        self.player_id = player_id
        self.x = x
        self.y = y
        self.has_moved = False  # Сбрасывается в начале хода игрока
        self.has_attacked = False
        
        # Копируем характеристики из конфига
        stats = UNIT_STATS[unit_type]
        self.name = stats["name"]
        self.attack = stats["attack"]
        self.defense = stats["defense"]
        self.range = stats["range"]
        self.symbol = stats["symbol"]
        self.description = stats["description"]
        self.movable = stats.get("movable", True)
        self.bonus_vs = stats.get("bonus_vs", None)  # Бонус против определённого типа
    
    def __str__(self) -> str:
        """Возвращает красивое представление юнита для логов."""
        return f"{self.name} (игрок {self.player_id}) на ({self.x}, {self.y})"
    
    def __repr__(self) -> str:
        """Техническое представление для отладки."""
        return f"Unit({self.unit_type}, p{self.player_id}, {self.x},{self.y})"
    
    def get_effective_attack(self, target: 'Unit') -> int:
        """
        Вычисляет эффективную атаку с учётом бонусов.
        
        Некоторые юниты имеют преимущество против других (как камень-ножницы-бумага).
        Например, Пехотинец бьёт Рыцарей сильнее обычного.
        
        Args:
            target: цель атаки
            
        Returns:
            int: модифицированная сила атаки
        """
        effective_atk = self.attack
        
        # Проверяем бонус против конкретного типа
        if self.bonus_vs and target.unit_type == self.bonus_vs:
            effective_atk += 2  # +2 к атаке против уязвимого типа
            # Можно добавить сообщение в лог: "Пехотинец чувствует слабость Рыцаря!"
        
        return effective_atk
    
    def can_move_to(self, new_x: int, new_y: int) -> bool:
        """
        Проверяет, может ли юнит переместиться в указанную клетку.
        
        Правила:
        - Нельзя выходить за пределы поля
        - Некоторые юниты не могут двигаться (Флаг, Башня)
        
        Args:
            new_x, new_y: целевые координаты
            
        Returns:
            bool: можно ли переместиться
        """
        # Проверяем границы поля
        if not (0 <= new_x < BOARD_SIZE and 0 <= new_y < BOARD_SIZE):
            return False
        
        # Проверяем, может ли этот тип юнита двигаться
        if not self.movable:
            return False
        
        return True
    
    def can_attack_target(self, target_x: int, target_y: int) -> bool:
        """
        Проверяет, может ли юнит атаковать цель на указанных координатах.
        
        Учитывает дальность атаки (у Лучника и Башни она больше).
        
        Args:
            target_x, target_y: координаты цели
            
        Returns:
            bool: можно ли атаковать
        """
        # Расстояние по манхэттенской метрике (только горизонтали и вертикали)
        distance = abs(self.x - target_x) + abs(self.y - target_y)
        
        # Для дальнобойных юнитов проверяем дальность
        if distance <= self.range and distance > 0:
            return True
        
        return False
    
    def reset_actions(self):
        """
        Сбрасывает флаги действия для нового хода.
        Вызывается в начале хода игрока.
        """
        self.has_moved = False
        self.has_attacked = False
    
    def to_dict(self) -> dict:
        """
        Преобразует юнита в словарь для сохранения.
        
        Returns:
            dict: данные юнита в формате JSON
        """
        return {
            "unit_type": self.unit_type,
            "player_id": self.player_id,
            "x": self.x,
            "y": self.y,
            "has_moved": self.has_moved,
            "has_attacked": self.has_attacked
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Unit':
        """
        Создаёт юнита из словаря (для загрузки сохранения).
        
        Args:
            data: словарь с данными юнита
            
        Returns:
            Unit: новый объект юнита
        """
        unit = cls(
            unit_type=data["unit_type"],
            player_id=data["player_id"],
            x=data["x"],
            y=data["y"]
        )
        unit.has_moved = data.get("has_moved", False)
        unit.has_attacked = data.get("has_attacked", False)
        return unit


def resolve_combat(attacker: Unit, defender: Unit) -> Tuple[str, str]:
    """
    Разрешает бой между атакующим и защитником.
    
    Правила боя:
    1. Сравниваем силу атаки атакующего и защиту защитника
    2. Если атака > защиты — защитник погибает
    3. Если атака < защиты — атакующий отступает (погибает в ближнем бою)
    4. При равенстве — побеждает атакующий (преимущество первого удара)
    
    Это как в старых RPG: кто сильнее, тот и выживает!
    
    Args:
        attacker: атакующий юнит
        defender: защищающийся юнит
        
    Returns:
        tuple: (результат, описание)
            результат: "attacker_wins", "defender_wins", "both_die"
            описание: текстовое пояснение для лога
    """
    # Получаем эффективную атаку с учётом бонусов
    effective_attack = attacker.get_effective_attack(defender)
    
    # Логируем процесс (можно представить как комментатор кричит!)
    log_msg = f"{attacker.name} (атака {effective_attack}) vs {defender.name} (защита {defender.defense})"
    
    if effective_attack > defender.defense:
        # Атакующий пробивает защиту!
        return "attacker_wins", f"{log_msg} -> {attacker.name} победил!"
    elif effective_attack < defender.defense:
        # Защита слишком крепка! Атакующий погибает при контратаке
        return "defender_wins", f"{log_msg} -> {defender.name} отразил атаку!"
    else:
        # Равенство — преимущество у атакующего (первый удар)
        return "attacker_wins", f"{log_msg} -> Ничья, но {attacker.name} бил первым!"


def get_valid_moves(unit: Unit, board: List[List[Optional[Unit]]]) -> List[Tuple[int, int]]:
    """
    Возвращает список всех допустимых ходов для юнита.
    
    Юнит может ходить только на соседние клетки (по горизонтали и вертикали),
    если они свободны. Диагонали не учитываем (упрощение для начала).
    
    Args:
        unit: юнит, для которого ищем ходы
        board: игровое поле (двумерный массив)
        
    Returns:
        list: список кортежей (x, y) доступных клеток
    """
    if not unit.movable or unit.has_moved:
        return []
    
    valid_moves = []
    
    # Проверяем 4 направления: вверх, вниз, влево, вправо
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    
    for dx, dy in directions:
        new_x = unit.x + dx
        new_y = unit.y + dy
        
        # Проверяем, можно ли туда пойти
        if unit.can_move_to(new_x, new_y):
            # Проверяем, свободна ли клетка
            if board[new_y][new_x] is None:
                valid_moves.append((new_x, new_y))
    
    return valid_moves


def get_valid_targets(unit: Unit, board: List[List[Optional[Unit]]]) -> List[Tuple[int, int]]:
    """
    Возвращает список всех допустимых целей для атаки.
    
    Ищем вражеских юнитов в пределах досягаемости атаки.
    
    Args:
        unit: атакующий юнит
        board: игровое поле
        
    Returns:
        list: список кортежей (x, y) целей
    """
    if unit.has_attacked:
        return []
    
    valid_targets = []
    
    # Проходим по всему полю в поисках врагов
    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            target = board[y][x]
            
            # Проверяем, есть ли там враг
            if target and target.player_id != unit.player_id:
                # Проверяем, можем ли достать до этой цели
                if unit.can_attack_target(x, y):
                    valid_targets.append((x, y))
    
    return valid_targets
