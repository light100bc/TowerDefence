import pygame


# 和塔防游戏使用相同的窗口大小。
WIDTH = 800
HEIGHT = 600

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("塔位坐标查看器")
clock = pygame.time.Clock()
font = pygame.font.SysFont("microsoftyahei,simhei,arial", 24)

# 使用游戏地图作背景，方便对照塔位。
background = pygame.image.load("assets/map.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    mouse_x, mouse_y = pygame.mouse.get_pos()

    screen.blit(background, (0, 0))

    # 在左上角绘制坐标信息背景和文字。
    info_box = pygame.Rect(10, 10, 220, 45)
    pygame.draw.rect(screen, (30, 35, 48), info_box, border_radius=6)
    coordinate_text = "鼠标坐标：({}, {})".format(mouse_x, mouse_y)
    text_image = font.render(coordinate_text, True, (255, 255, 255))
    screen.blit(text_image, (20, 18))

    # 在鼠标位置画一个圆点，便于确认对应的地图位置。
    pygame.draw.circle(screen, (255, 70, 70), (mouse_x, mouse_y), 6)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
