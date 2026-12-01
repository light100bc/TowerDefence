import json
import math
import random
import pygame

# 可调整的游戏设置
WIDTH, HEIGHT = 800, 600
STARTING_COINS = 180
SPAWN_INTERVAL = 1.15
MONSTER_SPEED, MONSTER_HP = 48, 3
GHOST_SPEED, GHOST_HP = 78, 1
TOWER_FIRE_INTERVAL = {"arrow": 0.75, "cannon": 1.35, "magic": 0.55}
TOWER_RANGE = {"arrow": 145, "cannon": 175, "magic": 130}
TOWER_DAMAGE = {"arrow": 1, "cannon": 2, "magic": 1}
TOWER_COST = {"arrow": 55, "cannon": 85, "magic": 70}
TOWER_KIND = {"arrow": "land", "cannon": "land", "magic": "water"}

# 塔位坐标（可手动增删）。water 只能放魔法塔，land 不能放魔法塔。
BUILD_SPOTS = [
    ("land", (310, 82)), ("land", (465, 104)), ("land", (701, 180)),
    ("land", (704, 300)), ("land", (365, 270)), ("land", (236, 190)),
    ("land", (220, 356)), ("land", (700, 385)), ("land", (440, 440)),
    ("water", (500, 80)), ("water", (700, 225)), ("water", (180, 270)),
    ("water", (680, 510)), ("water", (300, 460)), ("water", (535, 205)),
]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("小小守护者 · 塔防")
clock = pygame.time.Clock()
font = pygame.font.SysFont("microsoftyahei,simhei,arial", 20)
small = pygame.font.SysFont("microsoftyahei,simhei,arial", 15)
bg = pygame.transform.scale(pygame.image.load("assets/map.png").convert(), (WIDTH, HEIGHT))
with open("data/path.json", encoding="utf-8") as f:
    path = [pygame.Vector2(p) for p in json.load(f)]

def load_img(name, size):
    return pygame.transform.smoothscale(pygame.image.load("assets/" + name).convert_alpha(), size)

cross = load_img("cross.png", (34, 34))
images = {k: load_img(v, (48, 48)) for k, v in {
    "arrow": "arrow_tower.png", "cannon": "cannon_tower.png", "magic": "magic_tower.png",
    "ghost": "ghost.png", "monster": "ghost.png", "bullet1": "bullet1.png",
    "bullet2": "bullet1.png", "bullet3": "bullet3.png"}.items()}
images["monster"] = load_img("monster.gif", (48, 48))
images["ghost"] = load_img("ghost.png", (40, 40))

def label(text, pos, color=(255,255,255), f=font):
    screen.blit(f.render(text, True, color), pos)

class Enemy:
    def __init__(self, kind):
        self.kind = kind
        self.pos = path[0].copy()
        self.target = 1
        self.hp = self.maxhp = GHOST_HP if kind == "ghost" else MONSTER_HP
        self.speed = GHOST_SPEED if kind == "ghost" else MONSTER_SPEED
        self.dead = False
    def update(self, dt):
        if self.target >= len(path): return True
        delta = path[self.target] - self.pos
        step = self.speed * dt
        if delta.length() <= step:
            self.pos = path[self.target].copy(); self.target += 1
            return self.target >= len(path)
        if delta.length_squared(): self.pos += delta.normalize() * step
        return False
    def draw(self):
        im = images[self.kind]
        if self.target < len(path) and path[self.target].x < self.pos.x:
            im = pygame.transform.flip(im, True, False)
        rect = im.get_rect(center=self.pos)
        screen.blit(im, rect)
        pygame.draw.rect(screen, (45,35,42), (rect.x, rect.y-7, rect.width, 5), border_radius=2)
        pygame.draw.rect(screen, (255,80,85), (rect.x, rect.y-7, rect.width*self.hp/self.maxhp, 5), border_radius=2)

class Tower:
    def __init__(self, kind, pos): self.kind,self.pos,self.cooldown = kind,pygame.Vector2(pos),random.random()*.3
    def update(self, dt, enemies, bullets):
        self.cooldown -= dt
        if self.cooldown > 0: return
        reach=TOWER_RANGE[self.kind]
        target=next((e for e in reversed(enemies) if not e.dead and e.pos.distance_to(self.pos)<reach),None)
        if target:
            self.cooldown=TOWER_FIRE_INTERVAL[self.kind]
            bullets.append([self.pos.copy(),target,TOWER_DAMAGE[self.kind],self.kind])
    def draw(self):
        screen.blit(images[self.kind], images[self.kind].get_rect(center=self.pos))

def fresh(): return [], [], [], STARTING_COINS, 0, 0.7, 0, ""
enemies, towers, bullets, coins, kills, spawn_timer, wave, notice = fresh()
selected="arrow"; paused=False; game_over=False; won=False
running=True
while running:
    dt=min(clock.tick(60)/1000, .04)
    for ev in pygame.event.get():
        if ev.type==pygame.QUIT: running=False
        if ev.type==pygame.KEYDOWN:
            if ev.key==pygame.K_ESCAPE: running=False
            if ev.key==pygame.K_SPACE and not game_over: paused=not paused
            if ev.key==pygame.K_r:
                enemies,towers,bullets,coins,kills,spawn_timer,wave,notice=fresh(); paused=game_over=won=False
            if ev.key in (pygame.K_1,pygame.K_2,pygame.K_3): selected={pygame.K_1:"arrow",pygame.K_2:"cannon",pygame.K_3:"magic"}[ev.key]
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1 and not paused and not game_over:
            spot=next((s for s in BUILD_SPOTS if pygame.Vector2(s[1]).distance_to(ev.pos)<25),None)
            if spot:
                kind,point=spot
                if any(t.pos.distance_to(point)<2 for t in towers): notice="这个位置已经有炮塔啦"
                elif TOWER_KIND[selected]!=kind: notice="水边放魔法塔，陆地放箭塔或炮塔哦"
                elif coins<TOWER_COST[selected]: notice="金币不够，消灭怪物赚金币吧"
                else: towers.append(Tower(selected,point)); coins-=TOWER_COST[selected]; notice="炮塔建好啦！"
    if not paused and not game_over:
        spawn_timer-=dt
        if spawn_timer<=0:
            wave+=1; enemies.append(Enemy("ghost" if wave%3==0 else "monster")); spawn_timer=max(.48,SPAWN_INTERVAL-wave*.008)
        for e in enemies:
            if e.update(dt): game_over=True; notice="怪物跑到终点了！"
        for t in towers: t.update(dt,enemies,bullets)
        for b in bullets[:]:
            pos,target,damage,kind=b
            if target.dead: bullets.remove(b); continue
            delta=target.pos-pos; vel=delta.normalize()*370*dt if delta.length_squared() else pygame.Vector2()
            if delta.length()<=max(vel.length(),10):
                target.hp-=damage; bullets.remove(b)
                if target.hp<=0: target.dead=True; kills+=1; coins+=15 if target.kind=="ghost" else 12
            else: b[0]+=vel
        enemies=[e for e in enemies if not e.dead]
        if wave>=40 and not enemies: won=game_over=True; notice="太棒了！你守住了地图！"
    screen.blit(bg,(0,0))
    # 路径稍加柔和描边，保留底图的道路纹理
    pygame.draw.lines(screen,(68,47,39),False,path,8)
    pygame.draw.lines(screen,(174,142,95),False,path,4)
    for kind,p in BUILD_SPOTS:
        screen.blit(cross,cross.get_rect(center=p))
        if kind==TOWER_KIND[selected] and not any(t.pos.distance_to(p)<2 for t in towers):
            pygame.draw.circle(screen,(255,245,180),(int(p[0]),int(p[1])),23,2)
    for t in towers: t.draw()
    for e in enemies: e.draw()
    for pos,target,damage,kind in bullets:
        pygame.draw.circle(screen,{"arrow":(255,230,120),"cannon":(255,130,80),"magic":(130,235,255)}[kind],(int(pos.x),int(pos.y)),5)
    # 状态栏
    pygame.draw.rect(screen,(30,35,48),(0,0,WIDTH,50))
    label(f"🪙 金币 {coins}",(14,13)); label(f"击败 {kills}",(145,13)); label(f"第 {wave} 波 / 40",(245,13))
    label(f"选择：1 箭塔 {TOWER_COST['arrow']}   2 炮塔 {TOWER_COST['cannon']}   3 魔法塔 {TOWER_COST['magic']}",(390,13),(232,235,244),small)
    pygame.draw.rect(screen,(30,35,48),(0,HEIGHT-30,WIDTH,30))
    label(notice or "点击亮起的十字建塔   |   1/2/3 选塔   |   空格暂停   |   R 重开",(12,HEIGHT-25),(238,234,213),small)
    if paused or game_over:
        veil=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); veil.fill((18,22,35,165)); screen.blit(veil,(0,0))
        title="暂停中" if paused else ("守护成功！" if won else "游戏结束")
        txt=font.render(title,True,(255,245,210)); screen.blit(txt,txt.get_rect(center=(WIDTH//2,HEIGHT//2-12)))
        sub=small.render("空格继续" if paused else "按 R 再玩一次",True,(255,255,255)); screen.blit(sub,sub.get_rect(center=(WIDTH//2,HEIGHT//2+24)))
    pygame.display.flip()
pygame.quit()
