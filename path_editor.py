## 画道路

import pygame
import math
import json

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tower Defense - Path Editor")

background = pygame.image.load("assets/map.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

clock = pygame.time.Clock()

path = []
drawing = False

def distance(p1, p2):
    return math.hypot(p1[0] - p2[0],
                      p1[1] - p2[1])

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # 鼠标按下，开始绘制
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                drawing = True
                path.append(event.pos)

        # 鼠标移动，记录点
        if event.type == pygame.MOUSEMOTION:
            if drawing:
                pos = event.pos

                if distance(pos, path[-1]) > 10:
                    path.append(pos)

        # 鼠标松开，结束绘制
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                drawing = False

        # 按 C 清除路线
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_c:
                path.clear()

            # 按 S 保存路线
            if event.key == pygame.K_s:

                with open("data/path.json", "w") as f:
                    json.dump(path, f)

                print("Path saved!")

    screen.blit(background, (0, 0))

    # 绘制记录的路线
    if len(path) > 1:
        pygame.draw.lines(
            screen,
            (255, 0, 0),
            False,
            path,
            4
        )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()