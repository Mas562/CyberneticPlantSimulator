import pygame
import math
import random
import os
import subprocess
import time

# Инициализация
pygame.init()
WIDTH, HEIGHT = 900, 700
BACKGROUND = (8, 5, 15)  # Тёмно-космический
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CyberFlora — Your Code Grows Here 🌱")
clock = pygame.time.Clock()

# Центры роста
ROOT_X, ROOT_Y = WIDTH // 2, HEIGHT - 50

# Параметры растения
class CyberPlant:
    def __init__(self):
        self.branches = []
        self.growth_level = self._get_growth_level()
        self._generate_plant()

    def _get_growth_level(self):
        """Определяет уровень роста на основе активности.
        Пока — имитация. Можно заменить на анализ git log."""
        # Вариант 1: по времени суток (для демо)
        # growth = int(time.time() % 30)  # растёт каждые 30 сек

        # Вариант 2: по количеству коммитов за сегодня (реально!)
        try:
            result = subprocess.run(
                ["git", "log", "--since=midnight", "--oneline"],
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            commits = len(result.stdout.strip().split("\n")) if result.stdout.strip() else 0
        except:
            commits = 3  # fallback

        return min(commits, 10)  # ограничим до 10 уровней

    def _generate_plant(self):
        self.branches = []
        self._grow_branch(ROOT_X, ROOT_Y, -90, length=80, depth=0, max_depth=self.growth_level)

    def _grow_branch(self, x, y, angle, length, depth, max_depth):
        if depth > max_depth or length < 5:
            return

        # Новый конец ветки
        rad = math.radians(angle)
        end_x = x + length * math.cos(rad)
        end_y = y + length * math.sin(rad)

        # Цвет: от тёмно-пурпурного к неон-зелёному
        color_factor = min(1.0, depth / max(1, max_depth))
        r = int(80 + 100 * color_factor)
        g = int(20 + 200 * color_factor)
        b = int(150 - 50 * color_factor)
        color = (r, g, b)

        # Толщина ветки
        width = max(1, 5 - depth // 2)

        self.branches.append((x, y, end_x, end_y, color, width))

        # Рекурсивный рост (2 новых ветки под углом)
        if depth < max_depth:
            spread = 25 + random.uniform(-10, 10)
            new_length = length * 0.75
            self._grow_branch(end_x, end_y, angle - spread, new_length, depth + 1, max_depth)
            self._grow_branch(end_x, end_y, angle + spread, new_length, depth + 1, max_depth)

    def draw(self, surface):
        for x1, y1, x2, y2, color, width in self.branches:
            # Основная линия
            pygame.draw.line(surface, color, (x1, y1), (x2, y2), width)
            # Неоновый ореол (простая имитация)
            glow_color = (color[0]//3, color[1]//2, color[2]//3)
            for offset in [(1,0), (-1,0), (0,1), (0,-1)]:
                pygame.draw.line(surface, glow_color,
                                (x1+offset[0], y1+offset[1]),
                                (x2+offset[0], y2+offset[1]), width)

# Инициализация растения
plant = CyberPlant()

# Частицы "энергии" (опционально)
particles = []
for _ in range(30):
    particles.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(0.2, 1.0),  # скорость
        random.choice([(100,200,255), (150,100,255), (100,255,200)])
    ])

running = True
last_update = time.time()
UPDATE_INTERVAL = 10  # обновлять уровень каждые 10 сек (чтобы не грузить git)

while running:
    screen.fill(BACKGROUND)

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                plant = CyberPlant()  # перезапуск
            elif event.key == pygame.K_ESCAPE:
                running = False

    # Плавное мерцание фона (лёгкая анимация)
    glow_shift = int(20 + 10 * math.sin(time.time()))
    bg_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    bg_surface.fill((glow_shift//3, glow_shift//4, glow_shift//2, 5))
    screen.blit(bg_surface, (0, 0))

    # Рисуем частицы
    for p in particles:
        p[1] -= p[2]  # двигаются вверх
        if p[1] < 0:
            p[1] = HEIGHT
            p[0] = random.randint(0, WIDTH)
        pygame.draw.circle(screen, p[3], (int(p[0]), int(p[1])), 2)

    # Рисуем растение
    plant.draw(screen)

    # Инфо-панель
    font = pygame.font.SysFont(None, 28)
    info = f"Уровень роста: {plant.growth_level} | Нажми R для обновления | ESC — выход"
    info_surf = font.render(info, True, (150, 180, 220))
    screen.blit(info_surf, (20, 20))

    # Текст-подсказка
    hint = "Это растение растёт от твоих коммитов 🌱"
    hint_surf = font.render(hint, True, (100, 120, 180))
    screen.blit(hint_surf, (WIDTH//2 - hint_surf.get_width()//2, HEIGHT - 50))

    # Автообновление раз в N секунд
    if time.time() - last_update > UPDATE_INTERVAL:
        plant = CyberPlant()
        last_update = time.time()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()