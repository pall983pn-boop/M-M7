"""
ai.py - Искусственный интеллект для игры "Аркомаг"

Здесь живут мозги компьютерных противников! Три уровня сложности:
- Новичок: ходит случайно, как слепой котёнок
- Опытный: использует простые правила (защити флаг, атакуй врага)
- Мастер: оценивает угрозы и возможности (почти как гроссмейстер!)

Пример использования:
    ai = AIController(game, player_id=2, level="beginner")
    ai.make_turn()  # ИИ делает ход
"""

import random
from typing import List, Tuple, Optional
from config import BOARD_SIZE, UNIT_STATS
from unit import Unit, get_valid_moves, get_valid_targets


class AIController:
    """
    Контроллер ИИ — управляет поведением компьютерного игрока.
    
    Атрибуты:
        game: ссылка на объект игры
        player_id: номер игрока, которым управляет ИИ
        level: уровень сложности ("beginner", "experienced", "master")
    
    Пример:
        >>> ai = AIController(game, player_id=2, level="experienced")
        >>> ai.make_turn()
    """
    
    def __init__(self, game, player_id: int, level: str = "beginner"):
        """
        Создаёт нового ИИ-контроллера.
        
        Args:
            game: объект игры Game
            player_id: номер игрока (1-4)
            level: уровень сложности
        """
        self.game = game
        self.player_id = player_id
        self.level = level
        
        # Словарь уровней для понятности
        level_names = {
            "beginner": "🐣 Новичок",
            "experienced": "🦊 Опытный",
            "master": "🧙 Мастер"
        }
        print(f"ИИ активирован: Игрок {player_id} ({level_names.get(level, level)})")
    
    def make_turn(self):
        """
        Выполняет полный ход ИИ.
        
        Алгоритм зависит от уровня сложности:
        - Новичок: случайные действия
        - Опытный: приоритет защиты и атаки
        - Мастер: оценка всех вариантов
        
        Это как если бы компьютер играл сам с собой в уме!
        """
        if self.game.game_state != "playing":
            return
        
        print(f"\n🤖 ИИ (игрок {self.player_id}, {self.level}) думает...")
        
        if self.level == "beginner":
            self._beginner_turn()
        elif self.level == "experienced":
            self._experienced_turn()
        elif self.level == "master":
            self._master_turn()
        else:
            # По умолчанию используем новичка
            self._beginner_turn()
        
        # Завершаем ход
        self.game.end_turn()
        print(f"🤖 ИИ завершил ход\n")
    
    def _get_my_units(self) -> List[Unit]:
        """Возвращает список всех юнитов моего игрока."""
        return self.game.get_all_units_for_player(self.player_id)
    
    def _get_my_flag(self) -> Optional[Unit]:
        """Находит мой флаг на поле."""
        for unit in self._get_my_units():
            if unit.unit_type == "flag":
                return unit
        return None
    
    def _beginner_turn(self):
        """
        Ход уровня "Новичок" — полностью случайные действия.
        
        ИИ просто тыкает куда попало, как ребёнок, который впервые видит игру.
        Иногда получается хорошо, чаще — смешно!
        """
        my_units = self._get_my_units()
        
        # Перемешиваем юнитов для случайности
        random.shuffle(my_units)
        
        actions_made = 0
        max_actions = len(my_units)  # Максимум действий = количеству юнитов
        
        for unit in my_units:
            if actions_made >= max_actions:
                break
            
            # Случайно выбираем: двигаться или атаковать
            action = random.choice(["move", "attack", "skip"])
            
            if action == "move" and unit.movable and not unit.has_moved:
                # Пробуем пойти в случайном направлении
                valid_moves = get_valid_moves(unit, self.game.board)
                if valid_moves:
                    to_x, to_y = random.choice(valid_moves)
                    success, msg = self.game.move_unit(unit.x, unit.y, to_x, to_y)
                    if success:
                        actions_made += 1
                        print(f"  🚶 {msg}")
            
            elif action == "attack" and not unit.has_attacked:
                # Пробуем атаковать случайную цель
                valid_targets = get_valid_targets(unit, self.game.board)
                if valid_targets:
                    to_x, to_y = random.choice(valid_targets)
                    success, msg = self.game.attack_unit(unit.x, unit.y, to_x, to_y)
                    if success:
                        actions_made += 1
                        print(f"  ⚔️ {msg}")
            
            # Если action == "skip", просто пропускаем этого юнита
    
    def _experienced_turn(self):
        """
        Ход уровня "Опытный" — использует простые эвристики.
        
        Правила ИИ:
        1. Сначала защищаем свой флаг (если враг рядом)
        2. Потом атакуем вражеских юнитов (особенно если можем убить)
        3. Потом двигаемся к вражеским флагов
        4. В конце — случайные действия
        
        Это как играть по инструкции, а не тыкать наугад!
        """
        my_units = self._get_my_units()
        my_flag = self._get_my_flag()
        
        if not my_flag:
            # Флага нет — паникуем и атакуем всё подряд!
            self._beginner_turn()
            return
        
        # === ПРИОРИТЕТ 1: Защита флага ===
        # Проверяем, есть ли враги рядом с флагом
        for unit in my_units:
            if unit.unit_type == "flag":
                continue
            
            # Ищем врагов в пределах досягаемости
            valid_targets = get_valid_targets(unit, self.game.board)
            for tx, ty in valid_targets:
                target = self.game.get_unit_at(tx, ty)
                if target:
                    # Вычисляем расстояние до флага
                    dist_to_flag = abs(target.x - my_flag.x) + abs(target.y - my_flag.y)
                    
                    # Если враг близко к флагу — срочно атакуем!
                    if dist_to_flag <= 2 and not unit.has_attacked:
                        success, msg = self.game.attack_unit(unit.x, unit.y, tx, ty)
                        if success:
                            print(f"  🛡️ ЗАЩИТА: {msg}")
        
        # === ПРИОРИТЕТ 2: Атака слабых врагов ===
        for unit in my_units:
            if unit.has_attacked or unit.unit_type == "flag":
                continue
            
            valid_targets = get_valid_targets(unit, self.game.board)
            for tx, ty in valid_targets:
                target = self.game.get_unit_at(tx, ty)
                if target:
                    # Оцениваем, можем ли победить
                    my_attack = unit.get_effective_attack(target)
                    if my_attack > target.defense:
                        # Мы сильнее — атакуем!
                        success, msg = self.game.attack_unit(unit.x, unit.y, tx, ty)
                        if success:
                            print(f"  ⚔️ АТАКА: {msg}")
                        break  # Один юнит — одна атака
        
        # === ПРИОРИТЕТ 3: Движение к вражескому флагу ===
        # Находим ближайший вражеский флаг
        enemy_flag = None
        min_dist = 999
        
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                u = self.game.board[y][x]
                if u and u.unit_type == "flag" and u.player_id != self.player_id:
                    dist = abs(x - my_flag.x) + abs(y - my_flag.y)
                    if dist < min_dist:
                        min_dist = dist
                        enemy_flag = u
        
        if enemy_flag:
            # Двигаем подвижных юнитов к вражескому флагу
            for unit in my_units:
                if not unit.movable or unit.has_moved or unit.unit_type == "flag":
                    continue
                
                valid_moves_list = get_valid_moves(unit, self.game.board)
                if valid_moves_list:
                    # Выбираем ход, который приближает к флагу
                    best_move = None
                    best_dist = abs(unit.x - enemy_flag.x) + abs(unit.y - enemy_flag.y)
                    
                    for mx, my in valid_moves_list:
                        new_dist = abs(mx - enemy_flag.x) + abs(my - enemy_flag.y)
                        if new_dist < best_dist:
                            best_dist = new_dist
                            best_move = (mx, my)
                    
                    if best_move:
                        success, msg = self.game.move_unit(unit.x, unit.y, best_move[0], best_move[1])
                        if success:
                            print(f"  🎯 ДВИЖЕНИЕ: {msg}")
        
        # === ПРИОРИТЕТ 4: Случайные действия для оставшихся ===
        remaining_units = [u for u in my_units if not u.has_moved and not u.has_attacked and u.unit_type != "flag"]
        random.shuffle(remaining_units)
        
        for unit in remaining_units[:2]:  # Максимум 2 случайных действия
            action = random.choice(["move", "attack"])
            
            if action == "move" and not unit.has_moved:
                valid_moves_list = get_valid_moves(unit, self.game.board)
                if valid_moves_list:
                    to_x, to_y = random.choice(valid_moves_list)
                    success, msg = self.game.move_unit(unit.x, unit.y, to_x, to_y)
                    if success:
                        print(f"  🚶 {msg}")
            
            elif action == "attack" and not unit.has_attacked:
                valid_targets = get_valid_targets(unit, self.game.board)
                if valid_targets:
                    to_x, to_y = random.choice(valid_targets)
                    success, msg = self.game.attack_unit(unit.x, unit.y, to_x, to_y)
                    if success:
                        print(f"  ⚔️ {msg}")
    
    def _master_turn(self):
        """
        Ход уровня "Мастер" — полная оценка ситуации.
        
        ИИ анализирует:
        1. Угрозы моему флагу
        2. Возможности атаки вражеских флагов
        3. Баланс сил на поле
        4. Позиционные преимущества
        
        Это как шахматный движок, только проще!
        """
        # Для прототипа используем улучшенную версию "Опытного"
        # В полной версии здесь был бы алгоритм с оценкой позиций
        
        my_units = self._get_my_units()
        my_flag = self._get_my_flag()
        
        if not my_flag:
            self._beginner_turn()
            return
        
        # === Оценка угроз ===
        threats = []
        opportunities = []
        
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                enemy = self.game.board[y][x]
                if enemy and enemy.player_id != self.player_id:
                    # Расстояние до моего флага
                    dist_to_my_flag = abs(x - my_flag.x) + abs(y - my_flag.y)
                    if dist_to_my_flag <= 3:
                        threats.append((enemy, dist_to_my_flag))
                    
                    # Расстояние до вражеского флага (если это флаг)
                    if enemy.unit_type == "flag":
                        dist_from_my_units = min(
                            abs(x - u.x) + abs(y - u.y)
                            for u in my_units if u.movable
                        )
                        opportunities.append((enemy, dist_from_my_units))
        
        # === Приоритет: Устранение угроз ===
        for threat, dist in sorted(threats, key=lambda t: t[1]):
            for unit in my_units:
                if unit.has_attacked or unit.unit_type == "flag":
                    continue
                
                valid_targets = get_valid_targets(unit, self.game.board)
                if (threat.x, threat.y) in valid_targets:
                    success, msg = self.game.attack_unit(unit.x, unit.y, threat.x, threat.y)
                    if success:
                        print(f"  🛡️ ЛИКВИДАЦИЯ УГРОЗЫ: {msg}")
                    break
        
        # === Приоритет: Атака возможностей ===
        for opportunity, dist in sorted(opportunities, key=lambda o: o[1]):
            # Двигаем юнитов к вражескому флагу
            for unit in my_units:
                if not unit.movable or unit.has_moved or unit.unit_type == "flag":
                    continue
                
                valid_moves_list = get_valid_moves(unit, self.game.board)
                if valid_moves_list:
                    best_move = None
                    best_dist = abs(unit.x - opportunity.x) + abs(unit.y - opportunity.y)
                    
                    for mx, my in valid_moves_list:
                        new_dist = abs(mx - opportunity.x) + abs(my - opportunity.y)
                        if new_dist < best_dist:
                            best_dist = new_dist
                            best_move = (mx, my)
                    
                    if best_move:
                        success, msg = self.game.move_unit(unit.x, unit.y, best_move[0], best_move[1])
                        if success:
                            print(f"  🎯 НАСТУПЛЕНИЕ: {msg}")
        
        # === Стандартные действия ===
        self._experienced_turn()
    
    def evaluate_position(self) -> float:
        """
        Оценивает текущую позицию для ИИ.
        
        Возвращает число:
        - Положительное: позиция хорошая
        - Отрицательное: позиция плохая
        - 0: нейтрально
        
        Используется уровнем "Мастер" для принятия решений.
        """
        score = 0.0
        
        my_units = self._get_my_units()
        my_flag = self._get_my_flag()
        
        if not my_flag:
            return -1000.0  # Флаг потерян — катастрофа!
        
        # +Очки за каждого живого юнита
        for unit in my_units:
            if unit.unit_type == "flag":
                score += 100  # Флаг очень ценен!
            elif unit.unit_type == "tower":
                score += 15
            elif unit.unit_type == "knight":
                score += 10
            elif unit.unit_type == "archer":
                score += 8
            elif unit.unit_type == "infantry":
                score += 9
        
        # +Очки за близость к вражеским флагам
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                enemy = self.game.board[y][x]
                if enemy and enemy.unit_type == "flag" and enemy.player_id != self.player_id:
                    for unit in my_units:
                        if unit.movable:
                            dist = abs(unit.x - x) + abs(unit.y - y)
                            score += max(0, 10 - dist)  # Чем ближе, тем лучше
        
        # -Очки за врагов рядом с моим флагом
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                enemy = self.game.board[y][x]
                if enemy and enemy.player_id != self.player_id:
                    dist_to_my_flag = abs(x - my_flag.x) + abs(y - my_flag.y)
                    if dist_to_my_flag <= 2:
                        score -= 20  # Враг рядом с флагом — плохо!
        
        return score
