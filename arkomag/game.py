"""
game.py - Игровая логика и состояние доски

Здесь происходит вся магия: ходы игроков, сражения, проверка победы.
Этот класс — как дирижёр оркестра: он управляет всеми процессами игры.

Пример использования:
    game = Game(num_players=2)
    game.start_turn()
    game.move_unit(0, 0, 1, 0)  # Переместить юнита
"""

import logging
from typing import Optional, List, Tuple, Dict
from datetime import datetime

from config import (
    BOARD_SIZE, MAX_PLAYERS, MAX_TURNS, LOG_FILE,
    UNIT_STATS, COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW
)
from unit import Unit, resolve_combat, get_valid_moves, get_valid_targets


# Настройка логирования (как дневник разработчика)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Game:
    """
    Класс Игры — управляет всем игровым процессом.
    
    Атрибуты:
        board (list): двумерный массив 8x8 с юнитами или None
        players (list): список игроков {id, color, is_ai, ai_level}
        current_player (int): номер текущего игрока (1-4)
        turn_number (int): номер текущего хода
        game_state (str): "playing", "finished"
        winner (int): номер победителя (если игра окончена)
        event_log (list): список событий для отображения
    
    Пример:
        >>> game = Game(num_players=2)
        >>> game.setup_board()
        >>> print(f"Ход игрока {game.current_player}")
    """
    
    def __init__(self, num_players: int = 2, ai_players: List[int] = None):
        """
        Инициализирует новую игру.
        
        Args:
            num_players: количество игроков (2-4)
            ai_players: список номеров игроков-ИИ (например, [2, 3])
        """
        if not (2 <= num_players <= MAX_PLAYERS):
            raise ValueError(f"Количество игроков должно быть от 2 до {MAX_PLAYERS}")
        
        self.num_players = num_players
        self.ai_players = ai_players or []  # Список ИИ-игроков
        self.board: List[List[Optional[Unit]]] = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        
        # Настраиваем игроков с цветами
        player_colors = [COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW]
        self.players = []
        for i in range(num_players):
            self.players.append({
                "id": i + 1,
                "color": player_colors[i],
                "is_ai": (i + 1) in self.ai_players,
                "ai_level": "beginner" if (i + 1) in self.ai_players else None
            })
        
        self.current_player = 1  # Начинает первый игрок
        self.turn_number = 1
        self.game_state = "setup"  # "setup", "playing", "finished"
        self.winner: Optional[int] = None
        self.event_log: List[str] = []  # История событий
        
        logger.info(f"Игра создана: {num_players} игроков, ИИ: {self.ai_players}")
    
    def setup_board(self):
        """
        Расставляет юнитов на доске для начала игры.
        
        Правила размещения:
        - Каждый игрок получает Флаг в своём углу
        - По 2 Рыцаря и 1 Лучник рядом с флагом
        - Игроки размещаются по углам: 1-верх-лев, 2-верх-прав, 3-низ-лев, 4-низ-прав
        
        Это как расстановка фигур перед шахматной партией!
        """
        logger.info("Настройка доски...")
        self.event_log.append("=== Новая игра началась! ===")
        
        # Конфигурация стартовых позиций для каждого игрока
        # Формат: (флаг_x, флаг_y, направление_размещения)
        setups = {
            1: {"flag": (0, 0), "units": [(1, 0, "knight"), (2, 0, "knight"), (0, 1, "archer")]},
            2: {"flag": (7, 0), "units": [(6, 0, "knight"), (5, 0, "knight"), (7, 1, "archer")]},
            3: {"flag": (0, 7), "units": [(1, 7, "knight"), (2, 7, "knight"), (0, 6, "archer")]},
            4: {"flag": (7, 7), "units": [(6, 7, "knight"), (5, 7, "knight"), (7, 6, "archer")]}
        }
        
        # Размещаем юнитов для каждого игрока
        for player_id in range(1, self.num_players + 1):
            setup = setups[player_id]
            
            # Ставим флаг (главная цель!)
            flag_x, flag_y = setup["flag"]
            self.board[flag_y][flag_x] = Unit("flag", player_id, flag_x, flag_y)
            self.event_log.append(f"Игрок {player_id} разместил Флаг на ({flag_x}, {flag_y})")
            
            # Ставим остальные юниты
            for ux, uy, unit_type in setup["units"]:
                self.board[uy][ux] = Unit(unit_type, player_id, ux, uy)
                self.event_log.append(f"Игрок {player_id} разместил {UNIT_STATS[unit_type]['name']} на ({ux}, {uy})")
        
        self.game_state = "playing"
        logger.info("Доска настроена, игра начинается!")
        self.event_log.append("=== Игра началась! Ход игрока 1 ===")
    
    def start_turn(self):
        """
        Начинает ход текущего игрока.
        
        Сбрасывает флаги действий у всех юнитов игрока
        и проверяет условия победы.
        """
        if self.game_state != "playing":
            return
        
        logger.info(f"Начало хода {self.turn_number}, игрок {self.current_player}")
        
        # Сбрасываем действия у всех юнитов текущего игрока
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit = self.board[y][x]
                if unit and unit.player_id == self.current_player:
                    unit.reset_actions()
        
        # Проверяем, не остался ли игрок без флага (проверка после прошлого хода)
        self.check_defeat_conditions()
        
        if self.game_state == "playing":
            self.event_log.append(f"--- Ход {self.turn_number}: Игрок {self.current_player} ---")
    
    def get_unit_at(self, x: int, y: int) -> Optional[Unit]:
        """Возвращает юнита на указанных координатах."""
        if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
            return self.board[y][x]
        return None
    
    def move_unit(self, from_x: int, from_y: int, to_x: int, to_y: int) -> Tuple[bool, str]:
        """
        Перемещает юнита из одной клетки в другую.
        
        Правила:
        - Можно ходить только на соседние свободные клетки
        - Нельзя ходить, если юнит уже ходил в этот ход
        - Некоторые юниты не могут двигаться (Флаг, Башня)
        
        Args:
            from_x, from_y: текущие координаты
            to_x, to_y: целевые координаты
            
        Returns:
            tuple: (успех, сообщение)
        """
        unit = self.get_unit_at(from_x, from_y)
        
        if not unit:
            return False, "Здесь нет юнита!"
        
        if unit.player_id != self.current_player:
            return False, "Это не ваш юнит!"
        
        if unit.has_moved:
            return False, f"{unit.name} уже ходил в этом ходу!"
        
        if not unit.movable:
            return False, f"{unit.name} не может двигаться!"
        
        # Проверяем корректность хода
        valid_moves = get_valid_moves(unit, self.board)
        if (to_x, to_y) not in valid_moves:
            return False, f"Недопустимый ход для {unit.name}!"
        
        # Выполняем перемещение
        self.board[to_y][to_x] = unit
        self.board[from_y][from_x] = None
        unit.x = to_x
        unit.y = to_y
        unit.has_moved = True
        
        msg = f"{unit.name} переместился на ({to_x}, {to_y})"
        logger.info(msg)
        self.event_log.append(msg)
        
        return True, msg
    
    def attack_unit(self, from_x: int, from_y: int, target_x: int, target_y: int) -> Tuple[bool, str]:
        """
        Атакует вражеского юнита.
        
        Механика боя описана в функции resolve_combat().
        
        Args:
            from_x, from_y: координаты атакующего
            target_x, target_y: координаты цели
            
        Returns:
            tuple: (успех, сообщение)
        """
        attacker = self.get_unit_at(from_x, from_y)
        defender = self.get_unit_at(target_x, target_y)
        
        if not attacker:
            return False, "Атакующий не найден!"
        
        if attacker.player_id != self.current_player:
            return False, "Это не ваш юнит!"
        
        if not defender:
            return False, "Цель не найдена!"
        
        if defender.player_id == self.current_player:
            return False, "Нельзя атаковать своих!"
        
        if attacker.has_attacked:
            return False, f"{attacker.name} уже атаковал в этом ходу!"
        
        # Проверяем, можно ли атаковать эту цель
        valid_targets = get_valid_targets(attacker, self.board)
        if (target_x, target_y) not in valid_targets:
            return False, f"{attacker.name} не может атаковать эту цель!"
        
        # Разрешаем бой!
        result, description = resolve_combat(attacker, defender)
        
        if result == "attacker_wins":
            # Защитник погибает
            self.board[target_y][target_x] = None
            msg = f"⚔️ {description}"
            logger.info(msg)
            self.event_log.append(msg)
            
            # Проверяем, не был ли это флаг
            if defender.unit_type == "flag":
                self.event_log.append(f"🚩 Флаг игрока {defender.player_id} уничтожен!")
                self.check_victory_conditions()
        else:
            # Атакующий погибает при контратаке
            self.board[from_y][from_x] = None
            msg = f"🛡️ {description} Атакующий погиб!"
            logger.info(msg)
            self.event_log.append(msg)
        
        attacker.has_attacked = True
        
        return True, msg
    
    def check_defeat_conditions(self):
        """Проверяет, не потерял ли текущий игрок флаг."""
        flag_found = False
        
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit = self.board[y][x]
                if unit and unit.unit_type == "flag" and unit.player_id == self.current_player:
                    flag_found = True
                    break
            if flag_found:
                break
        
        if not flag_found:
            self.event_log.append(f"💀 Игрок {self.current_player} потерял флаг и проиграл!")
            logger.warning(f"Игрок {self.current_player} проиграл (нет флага)")
            # В простой версии просто заканчиваем ход
            # В полной можно сразу объявлять поражение
    
    def check_victory_conditions(self):
        """
        Проверяет условия победы.
        
        Победа наступает, если:
        1. У противников не осталось флагов
        2. Закончились ходы (побеждает тот, у кого больше очков)
        """
        # Считаем флаги каждого игрока
        flags_count = {i: 0 for i in range(1, self.num_players + 1)}
        
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit = self.board[y][x]
                if unit and unit.unit_type == "flag":
                    flags_count[unit.player_id] += 1
        
        # Проверяем, есть ли игроки без флагов
        active_players = [pid for pid, count in flags_count.items() if count > 0]
        
        if len(active_players) == 1:
            self.winner = active_players[0]
            self.game_state = "finished"
            msg = f"🏆 Игрок {self.winner} победил! Все остальные флаги уничтожены!"
            self.event_log.append(msg)
            logger.info(msg)
        elif self.turn_number >= MAX_TURNS:
            # Победа по очкам (пока просто по количеству флагов)
            self.winner = max(flags_count, key=flags_count.get)
            self.game_state = "finished"
            msg = f"⏰ Время вышло! Победитель: Игрок {self.winner}"
            self.event_log.append(msg)
            logger.info(msg)
    
    def end_turn(self):
        """
        Завершает ход текущего игрока и передаёт ход следующему.
        """
        if self.game_state != "playing":
            return
        
        logger.info(f"Конец хода игрока {self.current_player}")
        self.event_log.append(f"--- Конец хода {self.current_player} ---")
        
        # Передаём ход следующему игроку
        self.current_player = (self.current_player % self.num_players) + 1
        
        # Если вернулись к первому игроку, увеличиваем номер хода
        if self.current_player == 1:
            self.turn_number += 1
        
        # Начинаем новый ход
        self.start_turn()
    
    def get_all_units_for_player(self, player_id: int) -> List[Unit]:
        """Возвращает список всех юнитов игрока."""
        units = []
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit = self.board[y][x]
                if unit and unit.player_id == player_id:
                    units.append(unit)
        return units
    
    def get_enemy_units_nearby(self, player_id: int, range_limit: int = 2) -> List[Unit]:
        """
        Возвращает вражеских юнитов поблизости.
        Полезно для ИИ при оценке угроз.
        """
        enemies = []
        my_units = self.get_all_units_for_player(player_id)
        
        for unit in my_units:
            for y in range(BOARD_SIZE):
                for x in range(BOARD_SIZE):
                    other = self.board[y][x]
                    if other and other.player_id != player_id:
                        distance = abs(unit.x - x) + abs(unit.y - y)
                        if distance <= range_limit and other not in enemies:
                            enemies.append(other)
        
        return enemies
    
    def to_dict(self) -> dict:
        """Преобразует состояние игры в словарь для сохранения."""
        board_data = []
        for y in range(BOARD_SIZE):
            row = []
            for x in range(BOARD_SIZE):
                unit = self.board[y][x]
                row.append(unit.to_dict() if unit else None)
            board_data.append(row)
        
        return {
            "num_players": self.num_players,
            "ai_players": self.ai_players,
            "current_player": self.current_player,
            "turn_number": self.turn_number,
            "game_state": self.game_state,
            "winner": self.winner,
            "board": board_data,
            "event_log": self.event_log[-50:]  # Последние 50 событий
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Game':
        """Создаёт игру из словаря (загрузка сохранения)."""
        game = cls(
            num_players=data["num_players"],
            ai_players=data["ai_players"]
        )
        game.current_player = data["current_player"]
        game.turn_number = data["turn_number"]
        game.game_state = data["game_state"]
        game.winner = data["winner"]
        game.event_log = data.get("event_log", [])
        
        # Восстанавливаем доску
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit_data = data["board"][y][x]
                if unit_data:
                    game.board[y][x] = Unit.from_dict(unit_data)
        
        return game
