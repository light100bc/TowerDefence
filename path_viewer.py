## 看一下道路对不对

import pygame
import json
import math

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tower Defense - Path Viewer")

clock = pygame.time.Clock()

# 加载地图
background = pygame.image.load("assets/map.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# 加载道路坐标
with open("data/path.json", "r") as f:
    path = json.load(f)

print("读取到的道路点数量:", len(path))
print("起点:", path[0] if path else None)
print("终点:", path[-1] if path else None)

font = pygame.font.SysFont(None, 24)

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    screen.blit(background, (0, 0))

    # 绘制道路
    if len(path) > 1:
        pygame.draw.lines(
            screen,
            (255, 0, 0),
            False,
            path,
            4
        )

    # 绘制每个记录点
    for i, point in enumerate(path):

        pygame.draw.circle(
            screen,
            (255, 255, 0),
            point,
            3
        )

    # 起点：绿色
    if path:
        pygame.draw.circle(
            screen,
            (0, 255, 0),
            path[0],
            8
        )

    # 终点：蓝色
    if path:
        pygame.draw.circle(
            screen,
            (0, 100, 255),
            path[-1],
            8
        )

    # 显示信息
    info = font.render(
        f"Points: {len(path)}",
        True,
        (255, 255, 255)
    )

    screen.blit(info, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
