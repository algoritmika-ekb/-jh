import pygame
import random
import math

# Инициализация Pygame
pygame.init()

# Константы экрана
WIDTH, HEIGHT = 1000, 700
FPS = 60
WIN_SCORE = 5000  # Очки для победы

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
DARK_GREEN = (34, 139, 34)
PURPLE = (128, 0, 128)
GOLD = (255, 215, 0)

class Player:
    def __init__(self, x, y, radius=25, color=BLUE):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.health = 100
        self.max_health = 100
        self.speed = 5
        self.rect = pygame.Rect(x - radius, y - radius, radius*2, radius*2)
        self.attack_cooldown = 0
        self.attack_damage = 20
        self.attack_range = 60
        self.shoot_cooldown = 0
        self.shoot_delay = 8  # Задержка между выстрелами (кадры)
        self.last_mouse_pos = (x, y)
        
        # Патроны и перезарядка
        self.ammo = 150  # Максимум патронов в обойме (увеличено до 150)
        self.max_ammo = 150
        self.reload_cooldown = 0
        self.reload_time = 60  # Время перезарядки в кадрах (1 секунда при 60 FPS)

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        # Границы
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))

        self.rect.center = (self.x, self.y)

    def melee_attack(self, enemies):
        if self.attack_cooldown <= 0:
            for enemy in enemies[:]:
                # Проверка расстояния до врага
                distance = math.sqrt((self.x - enemy.x)**2 + (self.y - enemy.y)**2)
                if distance <= self.attack_range:
                    enemy.health -= self.attack_damage
                    if enemy.health <= 0:
                        enemies.remove(enemy)
                        return 10  # Возвращаем очки за убийство
            self.attack_cooldown = 20  # Задержка между атаками (в кадрах)
            return 0
        return 0

    def shoot(self, target_x, target_y, bullets):
        # Проверяем: есть ли патроны и не идет ли перезарядка
        if self.ammo > 0 and self.reload_cooldown <= 0 and self.shoot_cooldown <= 0:
            bullets.append(Bullet(self.x, self.y, target_x, target_y))
            self.ammo -= 1
            self.shoot_cooldown = self.shoot_delay
            return True
        return False
    
    def reload(self):
        # Перезарядка, если патроны не полные и не идет перезарядка
        if self.ammo < self.max_ammo and self.reload_cooldown <= 0 and self.shoot_cooldown <= 0:
            self.reload_cooldown = self.reload_time
            return True
        return False
    
    def update_reload(self):
        # Обновление перезарядки
        if self.reload_cooldown > 0:
            self.reload_cooldown -= 1
            # Когда перезарядка закончилась, восстанавливаем патроны
            if self.reload_cooldown == 0:
                self.ammo = self.max_ammo

    def update_cooldowns(self):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def draw(self, screen):
        # Рисуем игрока
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        # Рисуем глаза
        pygame.draw.circle(screen, WHITE, (int(self.x) - 10, int(self.y) - 8), 5)
        pygame.draw.circle(screen, WHITE, (int(self.x) + 10, int(self.y) - 8), 5)
        pygame.draw.circle(screen, BLACK, (int(self.x) - 10, int(self.y) - 8), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x) + 10, int(self.y) - 8), 2)
        
        # Полоска здоровья
        pygame.draw.rect(screen, RED, (self.x - 30, self.y - self.radius - 15, 60, 8))
        pygame.draw.rect(screen, GREEN, (self.x - 30, self.y - self.radius - 15, 60 * (self.health / self.max_health), 8))
        
        # Отображаем зону атаки при перезарядке
        if self.attack_cooldown > 0:
            alpha_surface = pygame.Surface((self.attack_range*2, self.attack_range*2), pygame.SRCALPHA)
            alpha_surface.fill((0, 0, 0, 0))
            pygame.draw.circle(alpha_surface, (255, 255, 0, 50), (self.attack_range, self.attack_range), self.attack_range)
            screen.blit(alpha_surface, (self.x - self.attack_range, self.y - self.attack_range))

class Bullet:
    def __init__(self, x, y, target_x, target_y, radius=5, color=YELLOW, speed=10):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.speed = speed
        # Направление к цели
        angle = math.atan2(target_y - y, target_x - x)
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        self.rect = pygame.Rect(x - radius, y - radius, radius*2, radius*2)

    def move(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.center = (self.x, self.y)

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, (255, 200, 0), (int(self.x), int(self.y)), self.radius-2)

    def is_offscreen(self):
        return (self.x + self.radius < 0 or self.x - self.radius > WIDTH or
                self.y + self.radius < 0 or self.y - self.radius > HEIGHT)

class Enemy:
    def __init__(self, x, y, radius=25, color=RED):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.health = 50
        self.max_health = 50
        self.speed = 2
        self.rect = pygame.Rect(x - radius, y - radius, radius*2, radius*2)

    def move_towards(self, target_x, target_y):
        angle = math.atan2(target_y - self.y, target_x - self.x)
        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

        self.rect.center = (self.x, self.y)

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        # Рисуем злые глаза
        pygame.draw.circle(screen, WHITE, (int(self.x) - 8, int(self.y) - 8), 4)
        pygame.draw.circle(screen, WHITE, (int(self.x) + 8, int(self.y) - 8), 4)
        pygame.draw.circle(screen, BLACK, (int(self.x) - 8, int(self.y) - 8), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x) + 8, int(self.y) - 8), 2)
        pygame.draw.arc(screen, BLACK, (self.x - 10, self.y - 5, 20, 15), 0, math.pi, 2)
        
        # Полоска здоровья врага
        pygame.draw.rect(screen, RED, (self.x - 30, self.y - self.radius - 15, 60, 8))
        pygame.draw.rect(screen, GREEN, (self.x - 30, self.y - self.radius - 15, 60 * (self.health / self.max_health), 8))

def draw_background(screen):
    # Рисуем травяной фон
    for y in range(0, HEIGHT, 40):
        for x in range(0, WIDTH, 40):
            pygame.draw.rect(screen, DARK_GREEN, (x, y, 40, 40))
            pygame.draw.rect(screen, (DARK_GREEN[0]-10, DARK_GREEN[1]-10, DARK_GREEN[2]-10), (x, y, 40, 40), 1)
    
    # Рисуем текстуру травы (маленькие точки)
    for _ in range(500):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        pygame.draw.circle(screen, (DARK_GREEN[0]+20, DARK_GREEN[1]+20, DARK_GREEN[2]+20), (x, y), 1)
    
    # Рисуем камни
    for _ in range(20):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        radius = random.randint(3, 8)
        pygame.draw.circle(screen, GRAY, (x, y), radius)
        pygame.draw.circle(screen, (GRAY[0]-30, GRAY[1]-30, GRAY[2]-30), (x-2, y-2), radius-2)

def show_game_over(screen, score):
    # Полупрозрачный фон
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    # Шрифты
    big_font = pygame.font.Font(None, 80)
    medium_font = pygame.font.Font(None, 50)
    small_font = pygame.font.Font(None, 36)
    
    # Текст GAME OVER
    game_over_text = big_font.render("GAME OVER", True, RED)
    game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 100))
    screen.blit(game_over_text, game_over_rect)
    
    # Счет
    score_text = medium_font.render(f"Final Score: {score}", True, WHITE)
    score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 30))
    screen.blit(score_text, score_rect)
    
    # Инструкция по перезапуску
    restart_text = small_font.render("Press R to restart", True, GREEN)
    restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 40))
    screen.blit(restart_text, restart_rect)
    
    # Подсказка
    hint_text = small_font.render("Press ESC to quit", True, WHITE)
    hint_rect = hint_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 90))
    screen.blit(hint_text, hint_rect)

def show_win_screen(screen, score):
    # Полупрозрачный фон с золотым оттенком
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((255, 215, 0))  # Золотой фон
    screen.blit(overlay, (0, 0))
    
    # Шрифты
    big_font = pygame.font.Font(None, 80)
    medium_font = pygame.font.Font(None, 50)
    small_font = pygame.font.Font(None, 36)
    
    # Текст победы
    win_text = big_font.render("YOU WIN!", True, GOLD)
    win_rect = win_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 120))
    screen.blit(win_text, win_rect)
    
    # Поздравление
    congrats_text = medium_font.render("Congratulations!", True, WHITE)
    congrats_rect = congrats_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 60))
    screen.blit(congrats_text, congrats_rect)
    
    # Приз
    prize_text = small_font.render("You get an iPhone under your pillow!", True, YELLOW)
    prize_rect = prize_text.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(prize_text, prize_rect)
    
    # Рисуем айфон
    iphone_x, iphone_y = WIDTH//2, HEIGHT//2 + 60
    pygame.draw.rect(screen, (200, 200, 200), (iphone_x - 40, iphone_y - 60, 80, 120), border_radius=15)
    pygame.draw.rect(screen, BLACK, (iphone_x - 35, iphone_y - 55, 70, 110), border_radius=10)
    pygame.draw.circle(screen, (200, 200, 200), (iphone_x, iphone_y - 45), 5)
    # Экран айфона
    pygame.draw.rect(screen, (50, 100, 200), (iphone_x - 30, iphone_y - 45, 60, 90), border_radius=5)
    # Яблоко
    apple_rect = pygame.Rect(iphone_x - 8, iphone_y - 40, 16, 20)
    pygame.draw.rect(screen, WHITE, apple_rect, border_radius=8)
    
    # Счет
    score_text = medium_font.render(f"Final Score: {score}", True, WHITE)
    score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 140))
    screen.blit(score_text, score_rect)
    
    # Инструкция по перезапуску
    restart_text = small_font.render("Press R to play again", True, GREEN)
    restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 190))
    screen.blit(restart_text, restart_rect)
    
    # Подсказка
    hint_text = small_font.render("Press ESC to quit", True, WHITE)
    hint_rect = hint_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 230))
    screen.blit(hint_text, hint_rect)

def game_loop():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Brawl Stars - Arcade Mode | Goal: 5000 points")
    clock = pygame.time.Clock()
    
    # Создаем игрока
    player = Player(WIDTH // 2, HEIGHT // 2)
    
    # Списки объектов
    enemies = []
    bullets = []
    
    # Игровые переменные
    enemy_spawn_timer = 0
    score = 0
    game_over = False
    win = False
    auto_shoot_mode = False  # Режим автоматической стрельбы (переключается по Q)
    
    running = True
    while running:
        dt = clock.tick(FPS)
        
        # Получаем позицию мыши для прицеливания
        mouse_x, mouse_y = pygame.mouse.get_pos()
        player.last_mouse_pos = (mouse_x, mouse_y)
        
        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_over or win:
                    if event.key == pygame.K_r:
                        # Перезапуск игры
                        return True
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                else:
                    if event.key == pygame.K_SPACE:
                        score += player.melee_attack(enemies)
                    elif event.key == pygame.K_q:
                        # Переключаем режим автоматической стрельбы
                        auto_shoot_mode = not auto_shoot_mode
                    elif event.key == pygame.K_f:
                        # Перезарядка на F
                        player.reload()
                    elif event.key == pygame.K_ESCAPE:
                        running = False
            if event.type == pygame.MOUSEBUTTONDOWN and not game_over and not win:
                if event.button == 1:  # ЛКМ стреляет по курсору
                    player.shoot(mouse_x, mouse_y, bullets)
        
        if not game_over and not win:
            # Управление
            keys = pygame.key.get_pressed()
            player.move(keys)
            player.update_cooldowns()
            player.update_reload()  # Обновляем перезарядку
            
            # Автоматическая стрельба если включен режим
            if auto_shoot_mode:
                player.shoot(mouse_x, mouse_y, bullets)
            
            # Спавн врагов (увеличиваем сложность с ростом счета)
            enemy_spawn_timer += 1
            # Чем больше очков, тем меньше задержка между спавном врагов
            # Максимальная скорость спавна: враг каждые 15 кадров (при 1000+ очков)
            base_spawn_delay = max(15, 50 - score // 100)
            if enemy_spawn_timer > random.randint(base_spawn_delay, base_spawn_delay + 30):
                enemy_spawn_timer = 0
                side = random.choice(['left', 'right', 'top', 'bottom'])
                if side == 'left':
                    x = -30
                    y = random.randint(0, HEIGHT)
                elif side == 'right':
                    x = WIDTH + 30
                    y = random.randint(0, HEIGHT)
                elif side == 'top':
                    x = random.randint(0, WIDTH)
                    y = -30
                else:
                    x = random.randint(0, WIDTH)
                    y = HEIGHT + 30
                enemies.append(Enemy(x, y))
            
            # Движение врагов
            for enemy in enemies[:]:
                enemy.move_towards(player.x, player.y)
                # Проверка столкновения с игроком
                if player.rect.colliderect(enemy.rect):
                    player.health -= 10
                    enemies.remove(enemy)
                    if player.health <= 0:
                        game_over = True
            
            # Пули
            for bullet in bullets[:]:
                bullet.move()
                if bullet.is_offscreen():
                    bullets.remove(bullet)
                    continue
                
                # Проверка попадания во врагов
                for enemy in enemies[:]:
                    if bullet.rect.colliderect(enemy.rect):
                        enemy.health -= 25
                        bullets.remove(bullet)
                        if enemy.health <= 0:
                            enemies.remove(enemy)
                            score += 10
                        break
            
            # Проверка здоровья игрока
            if player.health <= 0:
                game_over = True
            
            # Проверка победы
            if score >= WIN_SCORE:
                win = True
        
        # Отрисовка
        draw_background(screen)
        
        if not game_over and not win:
            player.draw(screen)
            for enemy in enemies:
                enemy.draw(screen)
            for bullet in bullets:
                bullet.draw(screen)
            
            # Отображение счета и здоровья
            score_text = pygame.font.Font(None, 36).render(f"Score: {score} / {WIN_SCORE}", True, WHITE)
            screen.blit(score_text, (10, 10))
            
            health_text = pygame.font.Font(None, 36).render(f"Health: {player.health}", True, WHITE)
            screen.blit(health_text, (10, 50))
            
            # Отображение патронов
            if player.reload_cooldown > 0:
                ammo_text = pygame.font.Font(None, 36).render(f"RELOADING...", True, YELLOW)
                screen.blit(ammo_text, (10, 90))
                # Показываем прогресс перезарядки
                reload_progress = 1 - (player.reload_cooldown / player.reload_time)
                pygame.draw.rect(screen, YELLOW, (10, 120, 200 * reload_progress, 10))
            else:
                ammo_text = pygame.font.Font(None, 36).render(f"Ammo: {player.ammo}/{player.max_ammo}", True, WHITE)
                screen.blit(ammo_text, (10, 90))
            
            # Прогресс-бар победы
            progress_width = 200
            progress_height = 20
            progress_x = WIDTH - progress_width - 10
            progress_y = 10
            pygame.draw.rect(screen, RED, (progress_x, progress_y, progress_width, progress_height))
            pygame.draw.rect(screen, GOLD, (progress_x, progress_y, progress_width * (score / WIN_SCORE), progress_height))
            progress_text = pygame.font.Font(None, 20).render("Victory Progress", True, WHITE)
            screen.blit(progress_text, (progress_x, progress_y - 20))
            
            # Отображение подсказки по управлению
            controls_text = pygame.font.Font(None, 24).render("WASD: Move | Q: Auto Mode ON/OFF | F: Reload | SPACE: Melee", True, WHITE)
            screen.blit(controls_text, (10, HEIGHT - 30))
            
            # Индикатор режима автоматической стрельбы
            if auto_shoot_mode:
                auto_text = pygame.font.Font(None, 24).render("AUTO-SHOOT: ON (Press Q to OFF)", True, GREEN)
                screen.blit(auto_text, (WIDTH - 280, HEIGHT - 30))
            else:
                auto_text = pygame.font.Font(None, 24).render("AUTO-SHOOT: OFF (Press Q to ON)", True, RED)
                screen.blit(auto_text, (WIDTH - 280, HEIGHT - 30))
            
            # Индикатор перезарядки ближней атаки
            if player.attack_cooldown > 0:
                cooldown_text = pygame.font.Font(None, 20).render(f"Melee ready in: {player.attack_cooldown}", True, YELLOW)
                screen.blit(cooldown_text, (WIDTH - 150, 10))
            else:
                ready_text = pygame.font.Font(None, 20).render("Melee READY!", True, GREEN)
                screen.blit(ready_text, (WIDTH - 130, 10))
        elif game_over:
            show_game_over(screen, score)
        elif win:
            show_win_screen(screen, score)
        
        pygame.display.flip()
    
    pygame.quit()
    return False

def main():
    while True:
        restart = game_loop()
        if not restart:
            break

if __name__ == "__main__":
    main()