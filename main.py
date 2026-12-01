import json
import random
import pygame


# -------------------- 游戏设置：可以自己修改 --------------------
WIDTH = 800
HEIGHT = 600

STARTING_COINS = 180
SPAWN_INTERVAL = 1.15
MONSTER_COUNT = 12
GHOST_COUNT = 6
MONSTER_SPEED = 48
MONSTER_HP = 3
GHOST_SPEED = 78
GHOST_HP = 1

ARROW_FIRE_INTERVAL = 0.75
CANNON_FIRE_INTERVAL = 1.35
MAGIC_FIRE_INTERVAL = 0.55

ARROW_RANGE = 145
CANNON_RANGE = 175
MAGIC_RANGE = 130

ARROW_COST = 55
CANNON_COST = 85
MAGIC_COST = 70

# 每个位置写成 (地面类型, 坐标)。水边只能建魔法塔。
BUILD_SPOTS = [
    ("land", (310, 82)),
    ("land", (465, 104)),
    ("land", (701, 180)),
    ("land", (704, 300)),
    ("land", (365, 270)),
    ("land", (236, 190)),
    ("land", (220, 356)),
    ("land", (700, 385)),
    ("land", (440, 440)),
    ("water", (500, 80)),
    ("water", (700, 225)),
    ("water", (180, 270)),
    ("water", (680, 510)),
    ("water", (300, 460)),
    ("water", (535, 205)),
]


# -------------------- 初始化窗口和素材 --------------------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("小小守护者 · 塔防")
clock = pygame.time.Clock()

font = pygame.font.SysFont("microsoftyahei,simhei,arial", 20)
small_font = pygame.font.SysFont("microsoftyahei,simhei,arial", 15)

background = pygame.image.load("assets/map.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
cross_image = pygame.image.load("assets/cross.png").convert_alpha()
cross_image = pygame.transform.smoothscale(cross_image, (34, 34))

arrow_image = pygame.image.load("assets/arrow_tower.png").convert_alpha()
arrow_image = pygame.transform.smoothscale(arrow_image, (48, 48))
cannon_image = pygame.image.load("assets/cannon_tower.png").convert_alpha()
cannon_image = pygame.transform.smoothscale(cannon_image, (48, 48))
magic_image = pygame.image.load("assets/magic_tower.png").convert_alpha()
magic_image = pygame.transform.smoothscale(magic_image, (48, 48))
monster_image = pygame.image.load("assets/monster.gif").convert_alpha()
monster_image = pygame.transform.smoothscale(monster_image, (48, 48))
ghost_image = pygame.image.load("assets/ghost.png").convert_alpha()
ghost_image = pygame.transform.smoothscale(ghost_image, (40, 40))

# 不同炮塔的图片放在一个字典里，方便按名字查找。
tower_images = {
    "arrow": arrow_image,
    "cannon": cannon_image,
    "magic": magic_image,
}

with open("data/path.json", "r", encoding="utf-8") as file:
    path_points = json.load(file)

path = []
for point in path_points:
    path.append(pygame.Vector2(point))


# -------------------- 小工具 --------------------
def draw_text(text, x, y, color, selected_font):
    image = selected_font.render(text, True, color)
    screen.blit(image, (x, y))


def get_tower_cost(tower_type):
    if tower_type == "arrow":
        return ARROW_COST
    if tower_type == "cannon":
        return CANNON_COST
    return MAGIC_COST


def get_tower_range(tower_type):
    if tower_type == "arrow":
        return ARROW_RANGE
    if tower_type == "cannon":
        return CANNON_RANGE
    return MAGIC_RANGE


def get_tower_fire_interval(tower_type):
    if tower_type == "arrow":
        return ARROW_FIRE_INTERVAL
    if tower_type == "cannon":
        return CANNON_FIRE_INTERVAL
    return MAGIC_FIRE_INTERVAL


def get_tower_ground(tower_type):
    if tower_type == "magic":
        return "water"
    return "land"


def get_bullet_color(tower_type):
    if tower_type == "arrow":
        return (255, 230, 120)
    if tower_type == "cannon":
        return (255, 130, 80)
    return (130, 235, 255)


# -------------------- 怪物 --------------------
class Enemy:
    def __init__(self, kind):
        self.kind = kind
        self.position = path[0].copy()
        self.next_point = 1
        self.dead = False

        if kind == "ghost":
            self.hp = GHOST_HP
            self.speed = GHOST_SPEED
        else:
            self.hp = MONSTER_HP
            self.speed = MONSTER_SPEED

    def update(self, delta_time):
        # next_point 是怪物接下来要走到的路径点。
        if self.next_point >= len(path):
            return True

        target_position = path[self.next_point]
        direction = target_position - self.position
        distance = direction.length()
        move_distance = self.speed * delta_time

        if distance <= move_distance:
            self.position = target_position.copy()
            self.next_point += 1

            if self.next_point >= len(path):
                return True
        elif distance > 0:
            direction = direction.normalize()
            self.position += direction * move_distance

        return False

    def draw(self):
        if self.kind == "ghost":
            image = ghost_image
        else:
            image = monster_image

        # 原图朝右。如果怪物正往左走，就把图片左右翻转。
        if self.next_point < len(path):
            next_position = path[self.next_point]
            if next_position.x < self.position.x:
                image = pygame.transform.flip(image, True, False)

        image_rect = image.get_rect(center=self.position)
        screen.blit(image, image_rect)


# -------------------- 炮塔 --------------------
class Tower:
    def __init__(self, tower_type, position):
        self.tower_type = tower_type
        self.position = pygame.Vector2(position)
        self.cooldown = random.random() * 0.3

    def update(self, delta_time, enemies, bullets):
        self.cooldown -= delta_time
        if self.cooldown > 0:
            return

        attack_range = get_tower_range(self.tower_type)
        target = None

        # 从靠近终点的怪物开始寻找。
        enemy_index = len(enemies) - 1
        while enemy_index >= 0:
            enemy = enemies[enemy_index]
            distance = enemy.position.distance_to(self.position)

            if not enemy.dead and distance < attack_range:
                target = enemy
                break

            enemy_index -= 1

        if target is not None:
            self.cooldown = get_tower_fire_interval(self.tower_type)
            bullet = [self.position.copy(), target, self.tower_type]
            bullets.append(bullet)

    def draw(self):
        image = tower_images[self.tower_type]
        image_rect = image.get_rect(center=self.position)
        screen.blit(image, image_rect)


# -------------------- 游戏数据和重新开始 --------------------
def reset_game():
    enemies = []
    towers = []
    bullets = []
    coins = STARTING_COINS
    kills = 0
    spawn_timer = 0.7
    monsters_spawned = 0
    ghosts_spawned = 0
    notice = ""
    return enemies, towers, bullets, coins, kills, spawn_timer, monsters_spawned, ghosts_spawned, notice


enemies, towers, bullets, coins, kills, spawn_timer, monsters_spawned, ghosts_spawned, notice = reset_game()
selected_tower = "arrow"
game_over = False
result_text = ""
running = True


# -------------------- 游戏主循环 --------------------
while running:
    delta_time = clock.tick(60) / 1000

    # 读取键盘和鼠标操作。
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_1:
                selected_tower = "arrow"
            if event.key == pygame.K_2:
                selected_tower = "cannon"
            if event.key == pygame.K_3:
                selected_tower = "magic"

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and not game_over:
                clicked_spot = None

                for spot in BUILD_SPOTS:
                    spot_position = pygame.Vector2(spot[1])
                    distance = spot_position.distance_to(event.pos)
                    if distance < 25:
                        clicked_spot = spot
                        break

                if clicked_spot is not None:
                    ground_type = clicked_spot[0]
                    tower_position = clicked_spot[1]
                    spot_is_occupied = False

                    for tower in towers:
                        distance = tower.position.distance_to(tower_position)
                        if distance < 2:
                            spot_is_occupied = True

                    if spot_is_occupied:
                        notice = "这个位置已经有炮塔啦"
                    elif get_tower_ground(selected_tower) != ground_type:
                        notice = "水边放魔法塔，陆地放箭塔或炮塔哦"
                    elif coins < get_tower_cost(selected_tower):
                        notice = "金币不够，消灭怪物赚金币吧"
                    else:
                        new_tower = Tower(selected_tower, tower_position)
                        towers.append(new_tower)
                        coins -= get_tower_cost(selected_tower)
                        notice = "炮塔建好啦！"

    # 更新怪物、炮塔和子弹。
    if not game_over:
        spawn_timer -= delta_time

        if spawn_timer <= 0:
            if ghosts_spawned < GHOST_COUNT:
                enemies.append(Enemy("ghost"))
                ghosts_spawned += 1
            elif monsters_spawned < MONSTER_COUNT:
                enemies.append(Enemy("monster"))
                monsters_spawned += 1
            if ghosts_spawned < GHOST_COUNT or monsters_spawned < MONSTER_COUNT:
                spawn_timer = SPAWN_INTERVAL
            else:
                spawn_timer = 0

        for enemy in enemies:
            reached_end = enemy.update(delta_time)
            if reached_end:
                game_over = True
                result_text = "失败！怪物跑到终点了。"

        for tower in towers:
            tower.update(delta_time, enemies, bullets)

        # 子弹会持续追着怪物当前位置飞，用距离来判断是否命中。
        for bullet in bullets[:]:
            bullet_position = bullet[0]
            target = bullet[1]
            tower_type = bullet[2]

            if target.dead:
                bullets.remove(bullet)
            else:
                direction = target.position - bullet_position
                distance = direction.length()
                bullet_speed = 370
                move_distance = bullet_speed * delta_time

                if distance <= move_distance or distance <= 10:
                    target.hp -= 1
                    bullets.remove(bullet)

                    if target.hp <= 0:
                        target.dead = True
                        kills += 1
                        if target.kind == "ghost":
                            coins += 15
                        else:
                            coins += 12
                elif distance > 0:
                    direction = direction.normalize()
                    bullet[0] += direction * move_distance

    # 清理已经被打败的怪物。
    living_enemies = []
    for enemy in enemies:
        if not enemy.dead:
            living_enemies.append(enemy)
    enemies = living_enemies

    if not game_over:
        all_enemies_spawned = monsters_spawned >= MONSTER_COUNT and ghosts_spawned >= GHOST_COUNT
        if all_enemies_spawned and len(enemies) == 0:
            game_over = True
            result_text = "胜利！所有怪物都被打败了。"

    # -------------------- 绘制画面 --------------------
    screen.blit(background, (0, 0))

    # 给道路加一层柔和的边线。
    pygame.draw.lines(screen, (68, 47, 39), False, path, 8)
    pygame.draw.lines(screen, (174, 142, 95), False, path, 4)

    # 画出可以建塔的位置。
    for spot in BUILD_SPOTS:
        ground_type = spot[0]
        spot_position = spot[1]
        cross_rect = cross_image.get_rect(center=spot_position)
        screen.blit(cross_image, cross_rect)

        correct_ground = get_tower_ground(selected_tower) == ground_type
        spot_is_occupied = False

        for tower in towers:
            distance = tower.position.distance_to(spot_position)
            if distance < 2:
                spot_is_occupied = True

        if correct_ground and not spot_is_occupied:
            pygame.draw.circle(screen, (255, 245, 180), spot_position, 23, 2)

    for tower in towers:
        tower.draw()

    for enemy in enemies:
        enemy.draw()

    for bullet in bullets:
        bullet_position = bullet[0]
        tower_type = bullet[2]
        bullet_color = get_bullet_color(tower_type)
        bullet_center = (int(bullet_position.x), int(bullet_position.y))
        pygame.draw.circle(screen, bullet_color, bullet_center, 5)

    # 顶部显示金币和击败数量。
    pygame.draw.rect(screen, (30, 35, 48), (0, 0, WIDTH, 50))
    draw_text("金币 " + str(coins), 14, 13, (255, 255, 255), font)
    draw_text("击败 " + str(kills), 130, 13, (255, 255, 255), font)
    tower_choices = "1 箭塔 " + str(ARROW_COST)
    tower_choices += "   2 炮塔 " + str(CANNON_COST)
    tower_choices += "   3 魔法塔 " + str(MAGIC_COST)
    draw_text(tower_choices, 390, 15, (232, 235, 244), small_font)

    # 底部显示建塔提示或游戏说明。
    pygame.draw.rect(screen, (30, 35, 48), (0, HEIGHT - 30, WIDTH, 30))
    if notice == "":
        notice = "点击十字建塔   |   按 1/2/3 选塔   |   关闭窗口退出"
    draw_text(notice, 12, HEIGHT - 25, (238, 234, 213), small_font)

    if game_over:
        title = font.render(result_text, True, (255, 245, 210))
        title_rect = title.get_rect(center=(WIDTH // 2, 28))
        screen.blit(title, title_rect)

    pygame.display.flip()


pygame.quit()
