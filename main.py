import json
import pygame

# 游戏设置，可以修改怪物数量、速度、血量和塔位。
WIDTH = 800
HEIGHT = 600
STARTING_COINS = 55
SPAWN_INTERVAL = 1.15
MONSTER_COUNT = 6
GHOST_COUNT = 6
ENEMY_SPEED = 60
MONSTER_HP = 3
GHOST_HP = 1
TOWER_RANGE = 145
TOWER_FIRE_INTERVAL = 0.75
TOWER_COST = 55
BUILD_SPOTS = [(336,133),(469,109),(568,216),(341,265),(509,306),(662,438),(506,545)]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
game_font = pygame.font.SysFont("microsoftyahei,simhei,arial", 18)

def load_image(filename, size):
    image = pygame.image.load("assets/" + filename).convert_alpha()
    return pygame.transform.smoothscale(image, size)

background = pygame.image.load("assets/map.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
cross_image = load_image("cross.png", (34,34))
tower_image = load_image("arrow_tower.png", (48,48))
monster_image = load_image("monster.gif", (48,48))
ghost_image = load_image("ghost.png", (40,40))

with open("data/path.json", "r", encoding="utf-8") as file:
    saved_path = json.load(file)
path = []
for point in saved_path:
    path.append(pygame.Vector2(point))

def draw_text(text, x, y, color):
    text_image = game_font.render(text, True, color)
    screen.blit(text_image, (x, y))

enemies = []
towers = []
shots = []
coins = STARTING_COINS
kills = 0
ghosts_spawned = 0
monsters_spawned = 0
spawn_timer = 0.7
game_over = False
result_text = ""
running = True

# 主循环：处理输入、更新游戏内容并绘制画面。
while running:
    delta_time = clock.tick(60) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
            clicked_spot = None
            for spot in BUILD_SPOTS:
                if pygame.Vector2(spot).distance_to(event.pos) < 25:
                    clicked_spot = spot
                    break
            if clicked_spot is not None:
                occupied = False
                for tower in towers:
                    if tower[0].distance_to(clicked_spot) < 2:
                        occupied = True
                if not occupied and coins >= TOWER_COST:
                    towers.append([pygame.Vector2(clicked_spot), 0])
                    coins -= TOWER_COST

    if not game_over:
        spawn_timer -= delta_time
        if spawn_timer <= 0:
            if ghosts_spawned < GHOST_COUNT:
                enemy_data = {"kind":"ghost", "position":path[0].copy(), "next":1, "hp":GHOST_HP, "dead":False}
                enemies.append(enemy_data)
                ghosts_spawned += 1
            elif monsters_spawned < MONSTER_COUNT:
                enemy_data = {"kind":"monster", "position":path[0].copy(), "next":1, "hp":MONSTER_HP, "dead":False}
                enemies.append(enemy_data)
                monsters_spawned += 1
            if ghosts_spawned < GHOST_COUNT or monsters_spawned < MONSTER_COUNT:
                spawn_timer = SPAWN_INTERVAL

        for enemy in enemies:
            if enemy["next"] >= len(path):
                game_over = True
                result_text = "失败！怪物跑到终点了。"
            else:
                target = path[enemy["next"]]
                direction = target - enemy["position"]
                distance = direction.length()
                move_distance = ENEMY_SPEED * delta_time
                if distance <= move_distance:
                    enemy["position"] = target.copy()
                    enemy["next"] += 1
                    if enemy["next"] >= len(path):
                        game_over = True
                        result_text = "失败！怪物跑到终点了。"
                elif distance > 0:
                    enemy["position"] += direction.normalize() * move_distance

        # 炮塔选射程内的怪物，直接扣血，并留下短暂的射击线。
        for tower in towers:
            tower[1] -= delta_time
            if tower[1] <= 0:
                target_enemy = None
                for enemy in enemies:
                    if not enemy["dead"] and enemy["position"].distance_to(tower[0]) < TOWER_RANGE:
                        target_enemy = enemy
                if target_enemy is not None:
                    target_enemy["hp"] -= 1
                    shots.append([tower[0].copy(), target_enemy["position"].copy(), 0.12])
                    tower[1] = TOWER_FIRE_INTERVAL
                    if target_enemy["hp"] <= 0:
                        target_enemy["dead"] = True
                        kills += 1
                        if target_enemy["kind"] == "ghost":
                            coins += 15
                        else:
                            coins += 12

        living_enemies = []
        for enemy in enemies:
            if not enemy["dead"]:
                living_enemies.append(enemy)
        enemies = living_enemies

        if ghosts_spawned >= GHOST_COUNT and monsters_spawned >= MONSTER_COUNT and len(enemies) == 0:
            game_over = True
            result_text = "胜利！所有怪物都被打败了。"

        screen.blit(background, (0, 0))
        for spot in BUILD_SPOTS:
            screen.blit(cross_image, cross_image.get_rect(center=spot))
        for tower in towers:
            screen.blit(tower_image, tower_image.get_rect(center=tower[0]))
        for enemy in enemies:
            image = monster_image
            if enemy["kind"] == "ghost":
                image = ghost_image
            screen.blit(image, image.get_rect(center=enemy["position"]))

        # 射击线只显示很短时间，表现炮塔正在攻击。
        for shot in shots[:]:
            shot[2] -= delta_time
            if shot[2] <= 0:
                shots.remove(shot)
            else:
                pygame.draw.line(screen, (255,230,120), shot[0], shot[1], 3)

        pygame.draw.rect(screen, (30,35,48), (0,0,WIDTH,50))
        draw_text("金币 " + str(coins), 14, 13, (255,255,255))
        draw_text("击败 " + str(kills), 130, 13, (255,255,255))
        draw_text("箭塔价格 " + str(TOWER_COST), 250, 13, (255,255,255))
    if game_over:
        draw_text(result_text, 270, 70, (255,245,210))
    pygame.display.flip()

pygame.quit()
