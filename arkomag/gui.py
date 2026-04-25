"""
gui.py - Графический интерфейс и меню

Здесь рисуется всё, что вокруг доски: панель информации, кнопки, лог событий.
Представь, что это как рамка для картины — без неё тоже хорошо, но с ней красивее!

Пример использования:
    gui = GUI(screen, game)
    gui.draw()
    gui.show_message("Ваш ход!")
"""

import pygame
from typing import List, Optional

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BOARD_SIZE, CELL_SIZE,
    BOARD_OFFSET_X, BOARD_OFFSET_Y,
    COLOR_WHITE, COLOR_BLACK, COLOR_GRAY, COLOR_LIGHT_GRAY,
    COLOR_RED, COLOR_GREEN, COLOR_BLUE, COLOR_YELLOW,
    FONT_SIZE_LARGE, FONT_SIZE_MEDIUM, FONT_SIZE_SMALL
)


class GUI:
    """
    Графический интерфейс — рисует панель управления и информацию.
    
    Атрибуты:
        screen: поверхность Pygame
        game: объект игры
        message: временное сообщение для отображения
        button_rects: словари с прямоугольниками кнопок
    
    Пример:
        >>> gui = GUI(screen, game)
        >>> gui.draw()
        >>> clicked = gui.handle_click(mouse_pos)
    """
    
    def __init__(self, screen: pygame.Surface, game):
        """
        Создаёт графический интерфейс.
        
        Args:
            screen: поверхность Pygame
            game: объект игры Game
        """
        self.screen = screen
        self.game = game
        self.message = ""
        self.message_timer = 0
        
        # Панель информации (справа от доски)
        self.panel_x = BOARD_OFFSET_X + BOARD_SIZE * CELL_SIZE + 20
        self.panel_width = SCREEN_WIDTH - self.panel_x - 20
        
        # Цвета игроков
        self.player_colors = {
            1: ("Красный", COLOR_RED),
            2: ("Зелёный", COLOR_GREEN),
            3: ("Синий", COLOR_BLUE),
            4: ("Жёлтый", COLOR_YELLOW)
        }
        
        # Прямоугольники кнопок
        self.button_rects = {}
        
        # Лог событий (последние 10 записей)
        self.event_log_visible = 10
    
    def draw(self):
        """
        Рисует весь интерфейс.
        
        Порядок отрисовки:
        1. Фон панели
        2. Информация о ходе
        3. Список юнитов игрока
        4. Лог событий
        5. Кнопки управления
        6. Временное сообщение
        
        Это как газета: сверху заголовок, потом статьи, внизу объявления!
        """
        # === Шаг 1: Фон панели ===
        panel_rect = pygame.Rect(self.panel_x, BOARD_OFFSET_Y, 
                                self.panel_width, BOARD_SIZE * CELL_SIZE)
        pygame.draw.rect(self.screen, COLOR_LIGHT_GRAY, panel_rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, panel_rect, 2)
        
        # === Шаг 2: Информация о ходе ===
        self._draw_turn_info()
        
        # === Шаг 3: Юниты игрока ===
        self._draw_player_units()
        
        # === Шаг 4: Лог событий ===
        self._draw_event_log()
        
        # === Шаг 5: Кнопки ===
        self._draw_buttons()
        
        # === Шаг 6: Временное сообщение ===
        if self.message and self.message_timer > 0:
            self._draw_message()
            self.message_timer -= 1
    
    def _draw_turn_info(self):
        """Рисует информацию о текущем ходе."""
        y = BOARD_OFFSET_Y + 10
        
        # Заголовок
        font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        title = font_large.render("АРКОМАГ", True, COLOR_BLACK)
        self.screen.blit(title, (self.panel_x + 10, y))
        y += FONT_SIZE_LARGE + 5
        
        # Номер хода
        font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
        turn_text = font_medium.render(f"Ход: {self.game.turn_number}", True, COLOR_BLACK)
        self.screen.blit(turn_text, (self.panel_x + 10, y))
        y += FONT_SIZE_MEDIUM + 5
        
        # Текущий игрок
        player_name, player_color = self.player_colors.get(
            self.game.current_player, ("Неизвестно", COLOR_WHITE)
        )
        
        # Цветной прямоугольник игрока
        pygame.draw.rect(self.screen, player_color, 
                        (self.panel_x + 10, y + 5, 20, 20))
        
        player_text = font_medium.render(f"Игрок {self.game.current_player} ({player_name})", 
                                         True, COLOR_BLACK)
        self.screen.blit(player_text, (self.panel_x + 40, y))
        y += FONT_SIZE_MEDIUM + 10
        
        # Статус игры
        if self.game.game_state == "finished":
            status_font = pygame.font.Font(None, FONT_SIZE_LARGE)
            if self.game.winner:
                winner_name, _ = self.player_colors.get(self.game.winner, ("?", COLOR_WHITE))
                status = status_font.render(f"ПОБЕДА: Игрок {self.game.winner}!", True, COLOR_RED)
            else:
                status = status_font.render("НИЧЬЯ!", True, COLOR_GRAY)
            self.screen.blit(status, (self.panel_x + 10, y))
        elif self.game.current_player in self.game.ai_players:
            ai_font = pygame.font.Font(None, FONT_SIZE_MEDIUM)
            ai_text = ai_font.render("🤖 Ход ИИ...", True, COLOR_GRAY)
            self.screen.blit(ai_text, (self.panel_x + 10, y))
    
    def _draw_player_units(self):
        """Рисует список юнитов текущего игрока."""
        y = BOARD_OFFSET_Y + 180
        
        font_small = pygame.font.Font(None, FONT_SIZE_SMALL)
        title = font_small.render("Ваши юниты:", True, COLOR_BLACK)
        self.screen.blit(title, (self.panel_x + 10, y))
        y += FONT_SIZE_SMALL + 5
        
        # Считаем юнитов по типам
        unit_counts = {}
        for unit in self.game.get_all_units_for_player(self.game.current_player):
            unit_counts[unit.unit_type] = unit_counts.get(unit.unit_type, 0) + 1
        
        # Рисуем счётчики
        from config import UNIT_STATS
        for unit_type, count in unit_counts.items():
            stats = UNIT_STATS.get(unit_type, {})
            name = stats.get("name", unit_type)
            symbol = stats.get("symbol", "?")
            
            unit_text = font_small.render(f"  {symbol} {name}: {count}", True, COLOR_BLACK)
            self.screen.blit(unit_text, (self.panel_x + 10, y))
            y += FONT_SIZE_SMALL
    
    def _draw_event_log(self):
        """Рисует последние события из лога."""
        y = BOARD_OFFSET_Y + 320
        
        font_small = pygame.font.Font(None, FONT_SIZE_SMALL)
        title = font_small.render("События:", True, COLOR_BLACK)
        self.screen.blit(title, (self.panel_x + 10, y))
        y += FONT_SIZE_SMALL + 5
        
        # Берём последние N событий
        recent_events = self.game.event_log[-self.event_log_visible:]
        
        for event in reversed(recent_events):
            # Обрезаем длинные сообщения
            display_text = event[:45] + "..." if len(event) > 45 else event
            
            event_surface = font_small.render(display_text, True, COLOR_BLACK)
            self.screen.blit(event_surface, (self.panel_x + 10, y))
            y += FONT_SIZE_SMALL
            
            # Ограничиваем высоту
            if y > BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE - 100:
                break
    
    def _draw_buttons(self):
        """Рисует кнопки управления."""
        y = BOARD_OFFSET_Y + BOARD_SIZE * CELL_SIZE - 80
        
        font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
        
        # Кнопка "Завершить ход"
        btn_end_rect = pygame.Rect(self.panel_x + 10, y, 180, 40)
        pygame.draw.rect(self.screen, COLOR_RED, btn_end_rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, btn_end_rect, 2)
        
        end_text = font_medium.render("Завершить ход", True, COLOR_WHITE)
        text_rect = end_text.get_rect(center=btn_end_rect.center)
        self.screen.blit(end_text, text_rect)
        
        self.button_rects["end_turn"] = btn_end_rect
        
        # Кнопка "Сохранить"
        y += 50
        btn_save_rect = pygame.Rect(self.panel_x + 10, y, 120, 30)
        pygame.draw.rect(self.screen, COLOR_GREEN, btn_save_rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, btn_save_rect, 2)
        
        save_text = font_medium.render("Сохранить", True, COLOR_WHITE)
        text_rect = save_text.get_rect(center=btn_save_rect.center)
        self.screen.blit(save_text, text_rect)
        
        self.button_rects["save"] = btn_save_rect
        
        # Кнопка "Загрузить"
        btn_load_rect = pygame.Rect(self.panel_x + 140, y, 120, 30)
        pygame.draw.rect(self.screen, COLOR_BLUE, btn_load_rect)
        pygame.draw.rect(self.screen, COLOR_BLACK, btn_load_rect, 2)
        
        load_text = font_medium.render("Загрузить", True, COLOR_WHITE)
        text_rect = load_text.get_rect(center=btn_load_rect.center)
        self.screen.blit(load_text, text_rect)
        
        self.button_rects["load"] = btn_load_rect
    
    def _draw_message(self):
        """Рисует временное сообщение."""
        if not self.message:
            return
        
        # Рисуем полупрозрачный фон
        overlay = pygame.Surface((SCREEN_WIDTH, 100))
        overlay.set_alpha(200)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, SCREEN_HEIGHT - 100))
        
        # Рисуем текст
        font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        text = font_large.render(self.message, True, COLOR_WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(text, text_rect)
    
    def show_message(self, text: str, duration: int = 120):
        """
        Показывает временное сообщение.
        
        Args:
            text: текст сообщения
            duration: сколько кадров показывать (120 = 2 секунды при 60 FPS)
        """
        self.message = text
        self.message_timer = duration
    
    def handle_click(self, mouse_pos: tuple) -> Optional[str]:
        """
        Обрабатывает клик по кнопкам интерфейса.
        
        Args:
            mouse_pos: координаты клика
            
        Returns:
            str: название кнопки или None
        """
        mx, my = mouse_pos
        
        for btn_name, rect in self.button_rects.items():
            if rect.collidepoint(mx, my):
                return btn_name
        
        return None
    
    def draw_game_over(self):
        """Рисует экран конца игры."""
        # Затемнение фона
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Текст победы
        font_huge = pygame.font.Font(None, 72)
        font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        
        if self.game.winner:
            winner_name, _ = self.player_colors.get(self.game.winner, ("?", COLOR_WHITE))
            victory_text = font_huge.render(f"ИГРОК {self.game.winner} ПОБЕДИЛ!", True, COLOR_GOLD if 'COLOR_GOLD' in globals() else COLOR_YELLOW)
        else:
            victory_text = font_huge.render("НИЧЬЯ!", True, COLOR_GRAY)
        
        text_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(victory_text, text_rect)
        
        # Подсказка
        hint_text = font_large.render("Нажмите R для новой игры или ESC для выхода", True, COLOR_WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)


class Menu:
    """
    Главное меню — выбор количества игроков и уровня ИИ.
    
    Простое меню с кнопками для настройки игры перед стартом.
    """
    
    def __init__(self, screen: pygame.Surface):
        """
        Создаёт главное меню.
        
        Args:
            screen: поверхность Pygame
        """
        self.screen = screen
        self.selected_players = 2
        self.ai_enabled = False
        self.ai_level = "beginner"
        
        self.button_rects = {}
    
    def draw(self):
        """Рисует меню."""
        # Фон
        self.screen.fill(COLOR_GRAY)
        
        font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
        font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
        
        # Заголовок
        title = font_large.render("АРКОМАГ", True, COLOR_BLACK)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        subtitle = font_medium.render("Стратегическая битва", True, COLOR_BLACK)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 140))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Количество игроков
        y = 220
        players_text = font_medium.render(f"Игроков: {self.selected_players}", True, COLOR_BLACK)
        players_rect = players_text.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(players_text, players_rect)
        
        # Кнопки +/- для игроков
        btn_minus = pygame.Rect(SCREEN_WIDTH // 2 - 100, y - 20, 40, 40)
        btn_plus = pygame.Rect(SCREEN_WIDTH // 2 + 60, y - 20, 40, 40)
        
        pygame.draw.rect(self.screen, COLOR_RED, btn_minus)
        pygame.draw.rect(self.screen, COLOR_GREEN, btn_plus)
        
        minus_text = font_medium.render("-", True, COLOR_WHITE)
        plus_text = font_medium.render("+", True, COLOR_WHITE)
        
        self.screen.blit(minus_text, minus_text.get_rect(center=btn_minus.center))
        self.screen.blit(plus_text, plus_text.get_rect(center=btn_plus.center))
        
        self.button_rects["players_minus"] = btn_minus
        self.button_rects["players_plus"] = btn_plus
        
        # Режим ИИ
        y += 80
        ai_text = font_medium.render(f"ИИ противник: {'ВКЛ' if self.ai_enabled else 'ВЫКЛ'}", True, COLOR_BLACK)
        ai_rect = ai_text.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(ai_text, ai_rect)
        
        btn_ai = pygame.Rect(SCREEN_WIDTH // 2 - 80, y - 20, 160, 40)
        pygame.draw.rect(self.screen, COLOR_BLUE if self.ai_enabled else COLOR_GRAY, btn_ai)
        
        ai_btn_text = font_medium.render("Включить/Выключить", True, COLOR_WHITE)
        self.screen.blit(ai_btn_text, ai_btn_text.get_rect(center=btn_ai.center))
        
        self.button_rects["ai_toggle"] = btn_ai
        
        # Уровень ИИ (если включен)
        if self.ai_enabled:
            y += 60
            level_names = {"beginner": "Новичок", "experienced": "Опытный", "master": "Мастер"}
            level_text = font_medium.render(f"Уровень ИИ: {level_names.get(self.ai_level, self.ai_level)}", True, COLOR_BLACK)
            level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(level_text, level_rect)
            
            btn_level = pygame.Rect(SCREEN_WIDTH // 2 - 80, y - 20, 160, 40)
            pygame.draw.rect(self.screen, COLOR_YELLOW, btn_level)
            
            level_btn_text = font_medium.render("Сменить уровень", True, COLOR_BLACK)
            self.screen.blit(level_btn_text, level_btn_text.get_rect(center=btn_level.center))
            
            self.button_rects["ai_level"] = btn_level
        
        # Кнопка старта
        y += 100
        btn_start = pygame.Rect(SCREEN_WIDTH // 2 - 100, y, 200, 50)
        pygame.draw.rect(self.screen, COLOR_GREEN, btn_start)
        pygame.draw.rect(self.screen, COLOR_BLACK, btn_start, 3)
        
        start_text = font_large.render("НАЧАТЬ ИГРУ", True, COLOR_WHITE)
        self.screen.blit(start_text, start_text.get_rect(center=btn_start.center))
        
        self.button_rects["start"] = btn_start
        
        # Выход
        y += 70
        btn_quit = pygame.Rect(SCREEN_WIDTH // 2 - 80, y, 160, 40)
        pygame.draw.rect(self.screen, COLOR_RED, btn_quit)
        
        quit_text = font_medium.render("Выход", True, COLOR_WHITE)
        self.screen.blit(quit_text, quit_text.get_rect(center=btn_quit.center))
        
        self.button_rects["quit"] = btn_quit
    
    def handle_click(self, mouse_pos: tuple) -> Optional[str]:
        """Обрабатывает клик по меню."""
        mx, my = mouse_pos
        
        for btn_name, rect in self.button_rects.items():
            if rect.collidepoint(mx, my):
                return btn_name
        
        return None
    
    def get_game_settings(self) -> dict:
        """Возвращает настройки для новой игры."""
        return {
            "num_players": self.selected_players,
            "ai_enabled": self.ai_enabled,
            "ai_level": self.ai_level
        }
