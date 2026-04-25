"""
board.py - Отрисовка игрового поля и обработка кликов

Здесь рисуется доска 8x8 и обрабатываются клики мыши.
Представь, что это как интерактивная шахматная доска, только с магией!

Пример использования:
    board_renderer = BoardRenderer(screen, game)
    board_renderer.draw()
    clicked_cell = board_renderer.handle_click(mouse_pos)
"""

import pygame
from typing import Optional, Tuple, List

from config import (
    BOARD_SIZE, CELL_SIZE, BOARD_OFFSET_X, BOARD_OFFSET_Y,
    COLOR_CELL_LIGHT, COLOR_CELL_DARK,
    COLOR_HIGHLIGHT_MOVE, COLOR_HIGHLIGHT_ATTACK, COLOR_HIGHLIGHT_SELECTED,
    COLOR_WHITE, COLOR_BLACK, COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW
)
from unit import Unit


class BoardRenderer:
    """
    Рендерер доски — рисует поле и обрабатывает взаимодействие.
    
    Атрибуты:
        screen: поверхность Pygame для отрисовки
        game: объект игры
        selected_unit: выбранный юнит (или None)
        highlighted_cells: клетки для подсветки (список координат)
    
    Пример:
        >>> renderer = BoardRenderer(screen, game)
        >>> renderer.draw()
        >>> x, y = renderer.get_cell_from_mouse((100, 150))
    """
    
    def __init__(self, screen: pygame.Surface, game):
        """
        Создаёт рендерер доски.
        
        Args:
            screen: поверхность Pygame
            game: объект игры Game
        """
        self.screen = screen
        self.game = game
        self.selected_unit: Optional[Unit] = None
        self.highlighted_cells: List[Tuple[int, int]] = []
        self.highlight_type: str = "move"  # "move" или "attack"
        
        # Цвета игроков для отображения
        self.player_colors = {
            1: COLOR_RED,
            2: COLOR_GREEN,
            3: COLOR_BLUE,
            4: COLOR_YELLOW
        }
    
    def draw(self):
        """
        Рисует всю доску с юнитами и подсветкой.
        
        Порядок отрисовки:
        1. Клетки поля (шахматный порядок)
        2. Подсветка выбранных клеток
        3. Юниты на клетках
        4. Рамка выделения выбранного юнита
        
        Это как слоёный пирог: каждый слой поверх предыдущего!
        """
        # === Шаг 1: Рисуем клетки ===
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                # Вычисляем позицию на экране
                screen_x = BOARD_OFFSET_X + x * CELL_SIZE
                screen_y = BOARD_OFFSET_Y + y * CELL_SIZE
                
                # Выбираем цвет клетки (шахматный порядок)
                if (x + y) % 2 == 0:
                    color = COLOR_CELL_LIGHT
                else:
                    color = COLOR_CELL_DARK
                
                # Рисуем прямоугольник клетки
                pygame.draw.rect(self.screen, color, 
                               (screen_x, screen_y, CELL_SIZE, CELL_SIZE))
                
                # Рисуем рамку клетки
                pygame.draw.rect(self.screen, COLOR_BLACK,
                               (screen_x, screen_y, CELL_SIZE, CELL_SIZE), 1)
        
        # === Шаг 2: Подсветка ===
        self._draw_highlights()
        
        # === Шаг 3: Рисуем юнитов ===
        self._draw_units()
        
        # === Шаг 4: Рамка выбранного юнита ===
        if self.selected_unit:
            self._draw_selection_frame()
    
    def _draw_highlights(self):
        """Рисует подсветку для доступных ходов/атак."""
        for x, y in self.highlighted_cells:
            screen_x = BOARD_OFFSET_X + x * CELL_SIZE
            screen_y = BOARD_OFFSET_Y + y * CELL_SIZE
            
            # Выбираем цвет подсветки
            if self.highlight_type == "move":
                color = COLOR_HIGHLIGHT_MOVE
            elif self.highlight_type == "attack":
                color = COLOR_HIGHLIGHT_ATTACK
            else:
                color = COLOR_HIGHLIGHT_SELECTED
            
            # Рисуем полупрозрачный прямоугольник
            highlight_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
            highlight_surface.set_alpha(128)  # 50% прозрачность
            highlight_surface.fill(color)
            self.screen.blit(highlight_surface, (screen_x, screen_y))
    
    def _draw_units(self):
        """Рисует всех юнитов на доске."""
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                unit = self.game.board[y][x]
                if unit:
                    self._draw_single_unit(unit, x, y)
    
    def _draw_single_unit(self, unit: Unit, x: int, y: int):
        """
        Рисует одного юнита на указанной клетке.
        
        Используем простые геометрические фигуры:
        - Круг: Рыцарь
        - Треугольник: Лучник  
        - Квадрат: Пехотинец
        - Прямоугольник: Башня
        - Звезда: Флаг
        
        Это как пиксель-арт, но из примитивов!
        """
        screen_x = BOARD_OFFSET_X + x * CELL_SIZE
        screen_y = BOARD_OFFSET_Y + y * CELL_SIZE
        
        # Центр клетки
        center_x = screen_x + CELL_SIZE // 2
        center_y = screen_y + CELL_SIZE // 2
        
        # Размер фигуры (40% от клетки)
        size = CELL_SIZE * 2 // 5
        
        # Цвет игрока
        color = self.player_colors.get(unit.player_id, COLOR_WHITE)
        
        # Рисуем в зависимости от типа юнита
        if unit.unit_type == "flag":
            # Флаг — звезда (пятиконечная)
            self._draw_star(center_x, center_y, size, COLOR_YELLOW)
            # Буква F
            self._draw_letter(center_x, center_y, "F", COLOR_BLACK)
        
        elif unit.unit_type == "knight":
            # Рыцарь — круг
            pygame.draw.circle(self.screen, color, (center_x, center_y), size // 2)
            pygame.draw.circle(self.screen, COLOR_BLACK, (center_x, center_y), size // 2, 2)
            self._draw_letter(center_x, center_y, "K", COLOR_BLACK)
        
        elif unit.unit_type == "archer":
            # Лучник — треугольник
            self._draw_triangle(center_x, center_y, size // 2, color)
            self._draw_letter(center_x, center_y - 5, "A", COLOR_BLACK)
        
        elif unit.unit_type == "infantry":
            # Пехотинец — квадрат
            pygame.draw.rect(self.screen, color,
                           (center_x - size // 2, center_y - size // 2, size, size))
            pygame.draw.rect(self.screen, COLOR_BLACK,
                           (center_x - size // 2, center_y - size // 2, size, size), 2)
            self._draw_letter(center_x, center_y, "I", COLOR_BLACK)
        
        elif unit.unit_type == "tower":
            # Башня — прямоугольник (высокий)
            pygame.draw.rect(self.screen, color,
                           (center_x - size // 3, center_y - size // 2, size * 2 // 3, size))
            pygame.draw.rect(self.screen, COLOR_BLACK,
                           (center_x - size // 3, center_y - size // 2, size * 2 // 3, size), 2)
            self._draw_letter(center_x, center_y, "T", COLOR_BLACK)
        
        else:
            # Неизвестный тип — просто кружок
            pygame.draw.circle(self.screen, color, (center_x, center_y), size // 3)
    
    def _draw_triangle(self, cx: int, cy: int, radius: int, color: Tuple[int, int, int]):
        """Рисует равносторонний треугольник."""
        import math
        
        points = []
        for i in range(3):
            angle = math.radians(90 + i * 120)  # Начинаем с вершины вверх
            px = cx + int(radius * math.cos(angle))
            py = cy - int(radius * math.sin(angle))
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, color, points)
        pygame.draw.polygon(self.screen, COLOR_BLACK, points, 2)
    
    def _draw_star(self, cx: int, cy: int, radius: int, color: Tuple[int, int, int]):
        """Рисует пятиконечную звезду."""
        import math
        
        points = []
        for i in range(10):
            angle = math.radians(90 + i * 36)
            r = radius if i % 2 == 0 else radius // 2
            px = cx + int(r * math.cos(angle))
            py = cy - int(r * math.sin(angle))
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, color, points)
        pygame.draw.polygon(self.screen, COLOR_BLACK, points, 2)
    
    def _draw_letter(self, cx: int, cy: int, letter: str, color: Tuple[int, int, int]):
        """Рисует букву в центре."""
        font = pygame.font.Font(None, CELL_SIZE // 2)
        text = font.render(letter, True, color)
        text_rect = text.get_rect(center=(cx, cy))
        self.screen.blit(text, text_rect)
    
    def _draw_selection_frame(self):
        """Рисует рамку вокруг выбранного юнита."""
        if not self.selected_unit:
            return
        
        x = self.selected_unit.x
        y = self.selected_unit.y
        
        screen_x = BOARD_OFFSET_X + x * CELL_SIZE
        screen_y = BOARD_OFFSET_Y + y * CELL_SIZE
        
        # Рисуем жёлтую рамку
        pygame.draw.rect(self.screen, COLOR_HIGHLIGHT_SELECTED,
                        (screen_x, screen_y, CELL_SIZE, CELL_SIZE), 3)
    
    def get_cell_from_mouse(self, mouse_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """
        Преобразует координаты мыши в координаты клетки.
        
        Args:
            mouse_pos: (x, y) координаты мыши
            
        Returns:
            tuple: (x, y) клетки или None если вне доски
        """
        mx, my = mouse_pos
        
        # Проверяем, находится ли клик в области доски
        if mx < BOARD_OFFSET_X or my < BOARD_OFFSET_Y:
            return None
        
        # Вычисляем номер клетки
        x = (mx - BOARD_OFFSET_X) // CELL_SIZE
        y = (my - BOARD_OFFSET_Y) // CELL_SIZE
        
        # Проверяем границы
        if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
            return (x, y)
        
        return None
    
    def handle_click(self, mouse_pos: Tuple[int, int]) -> bool:
        """
        Обрабатывает клик мыши по доске.
        
        Логика:
        1. Если ничего не выбрано — выбираем юнита текущего игрока
        2. Если юнит выбран — двигаем или атакуем в зависимости от подсветки
        
        Args:
            mouse_pos: координаты клика
            
        Returns:
            bool: было ли действие успешным
        """
        cell = self.get_cell_from_mouse(mouse_pos)
        
        if not cell:
            return False
        
        x, y = cell
        clicked_unit = self.game.board[y][x]
        
        # === Случай 1: Ничего не выбрано ===
        if not self.selected_unit:
            if clicked_unit and clicked_unit.player_id == self.game.current_player:
                # Выбираем юнита
                self.selected_unit = clicked_unit
                self.highlighted_cells = []
                return True
            return False
        
        # === Случай 2: Юнит уже выбран ===
        # Проверяем, кликнули ли на ту же клетку
        if x == self.selected_unit.x and y == self.selected_unit.y:
            # Снимаем выделение
            self.selected_unit = None
            self.highlighted_cells = []
            return True
        
        # Проверяем, есть ли эта клетка в подсвеченных
        if (x, y) in self.highlighted_cells:
            if self.highlight_type == "move":
                # Выполняем перемещение
                success, msg = self.game.move_unit(
                    self.selected_unit.x, self.selected_unit.y, x, y
                )
                if success:
                    self.selected_unit = None
                    self.highlighted_cells = []
                    return True
            elif self.highlight_type == "attack":
                # Выполняем атаку
                success, msg = self.game.attack_unit(
                    self.selected_unit.x, self.selected_unit.y, x, y
                )
                if success:
                    self.selected_unit = None
                    self.highlighted_cells = []
                    return True
        
        # Клинули на другого своего юнита — перевыбираем
        if clicked_unit and clicked_unit.player_id == self.game.current_player:
            self.selected_unit = clicked_unit
            self.highlighted_cells = []
            return True
        
        # Клинули в пустоту или во врага без подсветки — снимаем выделение
        self.selected_unit = None
        self.highlighted_cells = []
        return False
    
    def show_valid_actions(self, unit: Unit, action_type: str = "move"):
        """
        Показывает доступные действия для юнита.
        
        Args:
            unit: юнит для которого показываем действия
            action_type: "move" или "attack"
        """
        self.selected_unit = unit
        self.highlight_type = action_type
        
        from unit import get_valid_moves, get_valid_targets
        
        if action_type == "move":
            self.highlighted_cells = get_valid_moves(unit, self.game.board)
        elif action_type == "attack":
            self.highlighted_cells = get_valid_targets(unit, self.game.board)
    
    def clear_selection(self):
        """Снимает выделение и очистает подсветку."""
        self.selected_unit = None
        self.highlighted_cells = []
        self.highlight_type = "move"
