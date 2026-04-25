"""
main.py - Точка входа в игру "Аркомаг"

Это главный файл, который запускает всю игру!
Представь, что это как пульт управления: он включает экран, звук и начинает игру.

Запуск:
    python main.py

Управление:
    - ЛКМ: выбор юнита, перемещение, атака
    - Пробел: завершить ход
    - S: сохранить игру
    - L: загрузить игру
    - R: новая игра (в меню или после победы)
    - ESC: выход в меню / выход из игры
    - 1-4: переключение режима просмотра (для Hotseat)
"""

import sys
import json
import pygame

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, SAVE_FILE,
    COLOR_WHITE, COLOR_BLACK
)
from game import Game
from board import BoardRenderer
from gui import GUI, Menu
from ai import AIController


def save_game(game: Game, filename: str = SAVE_FILE):
    """
    Сохраняет текущую игру в файл.
    
    Args:
        game: объект игры
        filename: имя файла для сохранения
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(game.to_dict(), f, ensure_ascii=False, indent=2)
        print(f"💾 Игра сохранена в {filename}")
        return True
    except Exception as e:
        print(f"❌ Ошибка сохранения: {e}")
        return False


def load_game(filename: str = SAVE_FILE) -> Game:
    """
    Загружает игру из файла.
    
    Args:
        filename: имя файла с сохранением
        
    Returns:
        Game: загруженная игра или None
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        game = Game.from_dict(data)
        print(f"📂 Игра загружена из {filename}")
        return game
    except Exception as e:
        print(f"❌ Ошибка загрузки: {e}")
        return None


def run_menu(screen: pygame.Surface) -> dict:
    """
    Запускает главное меню и возвращает настройки игры.
    
    Args:
        screen: поверхность Pygame
        
    Returns:
        dict: настройки игры или None для выхода
    """
    menu = Menu(screen)
    clock = pygame.time.Clock()
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    clicked = menu.handle_click(event.pos)
                    
                    if clicked == "players_minus":
                        menu.selected_players = max(2, menu.selected_players - 1)
                    elif clicked == "players_plus":
                        menu.selected_players = min(4, menu.selected_players + 1)
                    elif clicked == "ai_toggle":
                        menu.ai_enabled = not menu.ai_enabled
                    elif clicked == "ai_level":
                        levels = ["beginner", "experienced", "master"]
                        current_idx = levels.index(menu.ai_level)
                        menu.ai_level = levels[(current_idx + 1) % len(levels)]
                    elif clicked == "start":
                        return menu.get_game_settings()
                    elif clicked == "quit":
                        return None
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
        
        # Отрисовка
        menu.draw()
        pygame.display.flip()
    
    return None


def run_game(screen: pygame.Surface, settings: dict):
    """
    Запускает основную игру.
    
    Args:
        screen: поверхность Pygame
        settings: настройки из меню
    """
    # Создаём игру
    num_players = settings["num_players"]
    ai_players = []
    
    if settings["ai_enabled"]:
        # Для простоты: все игроки кроме первого — ИИ
        ai_players = list(range(2, num_players + 1))
    
    game = Game(num_players=num_players, ai_players=ai_players)
    game.setup_board()
    
    # Настраиваем ИИ контроллеры
    ai_controllers = {}
    for player_id in ai_players:
        ai_controllers[player_id] = AIController(
            game, player_id, level=settings["ai_level"]
        )
    
    # Создаём рендереры
    board_renderer = BoardRenderer(screen, game)
    gui = GUI(screen, game)
    
    clock = pygame.time.Clock()
    running = True
    
    # Флаги состояния
    waiting_for_ai = False
    ai_think_timer = 0
    
    print("\n🎮 Игра началась!")
    print("Управление:")
    print("  - Клик: выбор/ход юнита")
    print("  - Пробел: завершить ход")
    print("  - S: сохранить, L: загрузить")
    print("  - ESC: в меню\n")
    
    while running:
        clock.tick(FPS)
        
        # === Обработка событий ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # ЛКМ
                    if waiting_for_ai:
                        continue
                    
                    # Проверяем клик по кнопкам интерфейса
                    btn = gui.handle_click(event.pos)
                    
                    if btn == "end_turn":
                        if not game.current_player in ai_players:
                            game.end_turn()
                            waiting_for_ai = True
                            ai_think_timer = 30  # Пауза перед ходом ИИ
                    elif btn == "save":
                        if save_game(game):
                            gui.show_message("Игра сохранена!", 60)
                    elif btn == "load":
                        loaded_game = load_game()
                        if loaded_game:
                            game = loaded_game
                            board_renderer.game = game
                            gui.game = game
                            gui.show_message("Игра загружена!", 60)
                    else:
                        # Клик по доске
                        board_renderer.handle_click(event.pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # Возврат в меню
                    running = False
                
                elif event.key == pygame.K_SPACE:
                    # Завершить ход
                    if not waiting_for_ai and not game.current_player in ai_players:
                        game.end_turn()
                        waiting_for_ai = True
                        ai_think_timer = 30
                
                elif event.key == pygame.K_s:
                    # Сохранить
                    if save_game(game):
                        gui.show_message("Игра сохранена!", 60)
                
                elif event.key == pygame.K_l:
                    # Загрузить
                    loaded_game = load_game()
                    if loaded_game:
                        game = loaded_game
                        board_renderer.game = game
                        gui.game = game
                        gui.show_message("Игра загружена!", 60)
                
                elif event.key == pygame.K_r:
                    # Новая игра (если закончена)
                    if game.game_state == "finished":
                        running = False
                
                elif event.key == pygame.K_1:
                    # Режим наблюдателя для игрока 1 (Hotseat)
                    if game.num_players > 1:
                        board_renderer.clear_selection()
                        gui.show_message(f"Режим игрока 1", 30)
                
                elif event.key == pygame.K_2:
                    if game.num_players >= 2:
                        board_renderer.clear_selection()
                        gui.show_message(f"Режим игрока 2", 30)
                
                elif event.key == pygame.K_3:
                    if game.num_players >= 3:
                        board_renderer.clear_selection()
                        gui.show_message(f"Режим игрока 3", 30)
                
                elif event.key == pygame.K_4:
                    if game.num_players >= 4:
                        board_renderer.clear_selection()
                        gui.show_message(f"Режим игрока 4", 30)
        
        # === Ход ИИ ===
        if waiting_for_ai and game.current_player in ai_players:
            ai_think_timer -= 1
            
            if ai_think_timer <= 0:
                ai_controller = ai_controllers.get(game.current_player)
                if ai_controller:
                    ai_controller.make_turn()
                
                waiting_for_ai = False
        
        # === Отрисовка ===
        screen.fill(COLOR_WHITE)
        
        # Рисуем доску
        board_renderer.draw()
        
        # Рисуем интерфейс
        gui.draw()
        
        # Если игра закончена — показываем экран победы
        if game.game_state == "finished":
            gui.draw_game_over()
        
        pygame.display.flip()
    
    return game.game_state == "finished"


def main():
    """
    Главная функция — запускает игру.
    
    Это как входная дверь: сначала меню, потом игра.
    """
    # Инициализация Pygame
    pygame.init()
    
    # Создаём окно
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("🏰 Аркомаг — Стратегическая Битва")
    
    # Основной цикл
    while True:
        # Показываем меню
        settings = run_menu(screen)
        
        if settings is None:
            # Игрок выбрал выход
            break
        
        # Запускаем игру
        run_game(screen, settings)
    
    # Завершение
    pygame.quit()
    print("\n👋 Спасибо за игру!")
    sys.exit()


if __name__ == "__main__":
    main()
