import json
import pygame

# 游戏设置：塔位坐标、怪物数量和速度都可以修改。
# 炮塔射程、射击间隔和价格也可以在这里调整。
WIDTH = 800
HEIGHT = 600
STARTING_COINS = 55
SPAWN_INTERVAL = 1.15
MONSTER_COUNT = 12
GHOST_COUNT = 6
MONSTER_SPEED = 48
MONSTER_HP = 3
GHOST_SPEED = 78
GHOST_HP = 1
ARROW_RANGE = 145
CANNON_RANGE = 175
MAGIC_RANGE = 130
ARROW_FIRE_INTERVAL = 0.75
CANNON_FIRE_INTERVAL = 1.35
MAGIC_FIRE_INTERVAL = 0.55
ARROW_COST = 55
CANNON_COST = 85
MAGIC_COST = 70
BUILD_SPOTS = [
    ("land", (336, 133)), ("land", (469, 109)), ("land", (568, 216)),
    ("land", (341, 265)), ("land", (509, 306)), ("land", (662, 438)),
    ("land", (506, 545)), ("water", (159, 313)), ("water", (233, 393)),
    ("water", (392, 411)), ("water", (489, 430)), ("water", (401, 496)),
]

# 初始化 Pygame、游戏窗口、字体和帧时钟。
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("塔防")
clock = pygame.time.Clock()
font = pygame.font.SysFont("microsoftyahei,simhei,arial", 20)
small_font = pygame.font.SysFont("microsoftyahei,simhei,arial", 15)

def load_image(filename, size):
    # 读取图片并缩放到游戏中需要的大小。
    image = pygame.image.load("assets/" + filename).convert_alpha()
    return pygame.transform.smoothscale(image, size)

background = pygame.image.load("assets/map.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
cross_image = load_image("cross.png", (34, 34))
arrow_image = load_image("arrow_tower.png", (48, 48))
cannon_image = load_image("cannon_tower.png", (48, 48))
magic_image = load_image("magic_tower.png", (48, 48))
monster_image = load_image("monster.gif", (48, 48))
ghost_image = load_image("ghost.png", (40, 40))
tower_images = {"arrow": arrow_image, "cannon": cannon_image, "magic": magic_image}

# 从 JSON 文件读取道路上的坐标点。
with open("data/path.json", "r", encoding="utf-8") as file:
    saved_path = json.load(file)
path = []
for point in saved_path:
    path.append(pygame.Vector2(point))

def draw_text(text, x, y, color, text_font):
    # 把文字画到窗口指定位置。
    image = text_font.render(text, True, color)
    screen.blit(image, (x, y))

def get_tower_value(tower_type, arrow_value, cannon_value, magic_value):
    # 根据炮塔种类，取得它对应的射程、价格或射击间隔。
    if tower_type == "arrow":
        return arrow_value
    if tower_type == "cannon":
        return cannon_value
    return magic_value

class Enemy:
    # 怪物会沿着 path 中的坐标点移动。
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
        # 到达当前路径点后，继续前往下一个点。
        if self.next_point >= len(path):
            return True
        target = path[self.next_point]
        direction = target - self.position
        distance = direction.length()
        move_distance = self.speed * delta_time
        if distance <= move_distance:
            self.position = target.copy()
            self.next_point += 1
            if self.next_point >= len(path):
                return True
        elif distance > 0:
            self.position += direction.normalize() * move_distance
        return False

    def draw(self):
        # 绘制怪物；向左走时把图片左右翻转。
        image = monster_image
        if self.kind == "ghost":
            image = ghost_image
        if self.next_point < len(path) and path[self.next_point].x < self.position.x:
            image = pygame.transform.flip(image, True, False)
        screen.blit(image, image.get_rect(center=self.position))

class Tower:
    # 炮塔会寻找射程内的怪物并发射追踪子弹。
    def __init__(self, kind, position):
        self.kind = kind
        self.position = pygame.Vector2(position)
        self.cooldown = 0

    def update(self, delta_time, enemies, bullets):
        # 冷却时间结束后，寻找一只可以攻击的怪物。
        self.cooldown -= delta_time
        if self.cooldown > 0:
            return
        attack_range = get_tower_value(self.kind, ARROW_RANGE, CANNON_RANGE, MAGIC_RANGE)
        target = None
        index = len(enemies) - 1
        while index >= 0:
            enemy = enemies[index]
            if not enemy.dead and enemy.position.distance_to(self.position) < attack_range:
                target = enemy
                break
            index -= 1
        if target is not None:
            # 子弹记录出发位置、目标怪物和炮塔种类。
            interval = get_tower_value(self.kind, ARROW_FIRE_INTERVAL, CANNON_FIRE_INTERVAL, MAGIC_FIRE_INTERVAL)
            self.cooldown = interval
            bullets.append([self.position.copy(), target, self.kind])

    def draw(self):
        image = tower_images[self.kind]
        screen.blit(image, image.get_rect(center=self.position))

enemies = []
towers = []
bullets = []
coins = STARTING_COINS
kills = 0
ghosts_spawned = 0
monsters_spawned = 0
spawn_timer = 0.7
selected_tower = "arrow"
game_over = False
result_text = ""
running = True

# 游戏主循环：处理操作、更新游戏，再绘制画面。
while running:
    delta_time = clock.tick(60) / 1000
    for event in pygame.event.get():
        # 关闭窗口退出，按数字键选择炮塔。
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                selected_tower = "arrow"
            if event.key == pygame.K_2:
                selected_tower = "cannon"
            if event.key == pygame.K_3:
                selected_tower = "magic"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
            # 点击塔位时，检查地面类型、是否已建塔和金币是否足够。
            clicked_spot = None
            for spot in BUILD_SPOTS:
                if pygame.Vector2(spot[1]).distance_to(event.pos) < 25:
                    clicked_spot = spot
                    break
            if clicked_spot is not None:
                ground = clicked_spot[0]
                position = clicked_spot[1]
                occupied = False
                for tower in towers:
                    if tower.position.distance_to(position) < 2:
                        occupied = True
                right_ground = ground == "water"
                if selected_tower != "magic":
                    right_ground = ground == "land"
                cost = get_tower_value(selected_tower, ARROW_COST, CANNON_COST, MAGIC_COST)
                if not occupied and right_ground and coins >= cost:
                    towers.append(Tower(selected_tower, position))
                    coins -= cost

    if not game_over:
        # 按固定时间生成有限数量的怪物。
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

        for enemy in enemies:
            if enemy.update(delta_time):
                game_over = True
                result_text = "失败！怪物跑到终点了。"
        for tower in towers:
            tower.update(delta_time, enemies, bullets)

        for bullet in bullets[:]:
            # 子弹每一帧追踪目标当前位置，接近时算命中。
            position = bullet[0]
            target = bullet[1]
            if target.dead:
                bullets.remove(bullet)
            else:
                direction = target.position - position
                distance = direction.length()
                move_distance = 370 * delta_time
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
                    bullet[0] += direction.normalize() * move_distance

        living_enemies = []
        # 把被打败的怪物从列表中清除。
        for enemy in enemies:
            if not enemy.dead:
                living_enemies.append(enemy)
        enemies = living_enemies

        if ghosts_spawned >= GHOST_COUNT and monsters_spawned >= MONSTER_COUNT and len(enemies) == 0:
            game_over = True
            result_text = "胜利！所有怪物都被打败了。"

    screen.blit(background, (0, 0))
    # 按顺序绘制塔位、炮塔、怪物和子弹。
    for spot in BUILD_SPOTS:
        screen.blit(cross_image, cross_image.get_rect(center=spot[1]))
    for tower in towers:
        tower.draw()
    for enemy in enemies:
        enemy.draw()
    for bullet in bullets:
        position = bullet[0]
        color = (255, 230, 120)
        if bullet[2] == "cannon":
            color = (255, 130, 80)
        if bullet[2] == "magic":
            color = (130, 235, 255)
        pygame.draw.circle(screen, color, (int(position.x), int(position.y)), 5)

    pygame.draw.rect(screen, (30, 35, 48), (0, 0, WIDTH, 50))
    # 显示金币、击败数量和游戏结果。
    draw_text("金币 " + str(coins), 14, 13, (255, 255, 255), font)
    draw_text("击败 " + str(kills), 130, 13, (255, 255, 255), font)
    choices = "1 箭塔 " + str(ARROW_COST) + "   2 炮塔 " + str(CANNON_COST)
    choices += "   3 魔法塔 " + str(MAGIC_COST)
    draw_text(choices, 350, 15, (232, 235, 244), small_font)
    if game_over:
        draw_text(result_text, 270, 70, (255, 245, 210), font)
    pygame.display.flip()

pygame.quit()
