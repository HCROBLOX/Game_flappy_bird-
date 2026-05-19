import pygame
import sys
import random
import math
import os
import array

# =================================================================
# ⚙️ CẤU HÌNH ADMIN BAN ĐẦU
QUYEN_ADMIN = 0  
# =================================================================

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1)

SCREEN_WIDTH = 450
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird: Sailor Boss Awakening v2")
clock = pygame.time.Clock()
FPS = 60

# --- ĐƯỜNG DẪN THƯ MỤC AN TOÀN ---
try:
    base_path = os.path.dirname(os.path.abspath(__file__))
    if base_path == "/" or not os.access(base_path, os.W_OK) or "ru.iiec.pydroid3" in base_path:
        base_path = "/sdcard/Download"
        if not os.access(base_path, os.W_OK): base_path = os.path.expanduser("~")
except: 
    base_path = os.path.expanduser("~")

SCORE_FILE = os.path.join(base_path, "flappy_highscore_v2.txt")
BOSS_IMG_PATH = os.path.join(base_path, "boss.png")

# --- QUẢN LÝ SPRITE / HÌNH ẢNH HỆ THỐNG ---
boss_sprite = None
if os.path.exists(BOSS_IMG_PATH):
    try:
        # Tự động nạp file ảnh 'images__17_-removebg-preview.png' nếu bạn đổi tên nó thành 'boss.png'
        loaded_img = pygame.image.load(BOSS_IMG_PATH).convert_alpha()
        boss_sprite = pygame.transform.scale(loaded_img, (120, 120))
    except Exception as e:
        print("Không thể nạp ảnh boss, hệ thống sẽ tự động vẽ giả lập:", e)

# Màu sắc
WHITE = (255, 255, 255)
BIRD_COLOR = (247, 216, 52)
PIPE_COLOR = (115, 191, 46)
GROUND_COLOR = (222, 216, 149)
SHADOW_COLOR = (50, 50, 50)
GOLD_COLOR = (255, 215, 0)
RED_COLOR = (220, 53, 69)
GREEN_COLOR = (40, 167, 69)
BANANA_COLOR = (255, 230, 30)
CYAN_COLOR = (0, 255, 255)

# Định nghĩa màu môi trường Ngày và Đêm
COLOR_DAY_SKY = (113, 197, 207)
COLOR_NIGHT_SKY = (15, 20, 45)

DEFAULT_GRAVITY = 0.3
DEFAULT_FLAP_STRENGTH = -7.5
DEFAULT_PIPE_SPEED = 3.5
DEFAULT_PIPE_GAP = 160  
PIPE_FREQUENCY = 1400  

font_title = pygame.font.SysFont(None, 55)
font_score = pygame.font.SysFont(None, 45)
font_msg = pygame.font.SysFont(None, 28)
font_admin = pygame.font.SysFont(None, 20)

def generate_beep_sound(frequency, duration, volume=0.5):
    try:
        sample_rate = 22050
        num_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        for i in range(num_samples):
            t = float(i) / sample_rate
            buf[i] = int(volume * 32767.0 * math.sin(2.0 * math.pi * frequency * t))
        return pygame.mixer.Sound(buf)
    except: return None

sound_flap = generate_beep_sound(587.33, 0.08, 0.3)  
sound_score = generate_beep_sound(880.00, 0.15, 0.4) 
sound_hit = generate_beep_sound(150.00, 0.25, 0.6)   
sound_laser = generate_beep_sound(400.00, 0.1, 0.2)
sound_powerup = generate_beep_sound(783.99, 0.2, 0.4)

def load_high_score():
    try:
        if os.path.exists(SCORE_FILE):
            with open(SCORE_FILE, "r") as f: return int(f.read().strip())
    except: pass
    return 0

def save_high_score(score):
    try:
        with open(SCORE_FILE, "w") as f: f.write(str(score))
    except: pass


# --- ĐỐI TƯỢNG MÂY TRÔI NỀN ---
class Cloud:
    def __init__(self, is_random_x=False):
        self.x = random.randint(0, SCREEN_WIDTH) if is_random_x else SCREEN_WIDTH + random.randint(10, 100)
        self.y = random.randint(50, 250)
        self.speed = random.uniform(0.3, 0.8)
        self.size = random.randint(30, 50)

    def update(self):
        self.x -= self.speed

    def draw(self, surface):
        # Vẽ cụm mây tròn liên kết nhau
        pygame.draw.circle(surface, (240, 245, 250), (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(surface, (240, 245, 250), (int(self.x + self.size*0.6), int(self.y - self.size*0.2)), int(self.size*0.8))
        pygame.draw.circle(surface, (240, 245, 250), (int(self.x - self.size*0.6), int(self.y)), int(self.size*0.7))


class Bird:
    def __init__(self):
        self.x = 100
        self.y = SCREEN_HEIGHT // 2
        self.radius = 18  
        self.velocity = 0
        self.wing_flap = 0
        self.shield_timer = 0
        self.power_timer = 0

    def update(self, gravity):
        self.velocity += gravity
        self.y += self.velocity
        self.wing_flap += 0.25
        if self.y < self.radius:
            self.y = self.radius
            self.velocity = 0
            
        if self.shield_timer > 0: self.shield_timer -= 1
        if self.power_timer > 0: self.power_timer -= 1

    def flap(self, strength):
        self.velocity = strength
        if sound_flap: sound_flap.play()  

    def draw(self, surface):
        wing_offset = int(math.sin(self.wing_flap * 5) * 5)
        if self.shield_timer > 0:
            pygame.draw.circle(surface, CYAN_COLOR, (self.x, int(self.y)), self.radius + 8, width=3)
            
        pygame.draw.circle(surface, BIRD_COLOR, (self.x, int(self.y)), self.radius)
        pygame.draw.ellipse(surface, (200, 160, 20), (self.x - 14, int(self.y) - 6 + wing_offset, 18, 14))
        pygame.draw.circle(surface, WHITE, (self.x + 9, int(self.y) - 6), 6)
        pygame.draw.circle(surface, (0, 0, 0), (self.x + 11, int(self.y) - 6), 3)
        pygame.draw.polygon(surface, (247, 131, 32), [
            (self.x + 16, int(self.y) - 2), (self.x + 28, int(self.y) + 3), (self.x + 16, int(self.y) + 8)
        ])

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


class Pipe:
    def __init__(self, x, gap):
        self.x = x
        self.width = 80  
        self.gap = gap
        self.top_height = random.randint(80, SCREEN_HEIGHT - self.gap - 160)
        self.bottom_y = self.top_height + self.gap
        self.bottom_height = SCREEN_HEIGHT - self.bottom_y - 50  
        self.passed = False

    def update(self, speed): self.x -= speed
    def draw(self, surface):
        pygame.draw.rect(surface, PIPE_COLOR, (self.x, 0, self.width, self.top_height))
        pygame.draw.rect(surface, PIPE_COLOR, (self.x, self.bottom_y, self.width, self.bottom_height))
    def is_offscreen(self): return self.x + self.width < 0
    def collide(self, bird_rect):
        top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, self.bottom_height)
        return bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect)


class BananaBullet:
    def __init__(self, x, y, is_super=False):
        self.x = x
        self.y = y
        self.speed = 10 if is_super else 7
        self.width = 35 if is_super else 20
        self.height = 18 if is_super else 10
        self.is_super = is_super
        self.damage = 5 if is_super else 2

    def update(self): self.x += self.speed
    def draw(self, surface):
        color = GOLD_COLOR if self.is_super else BANANA_COLOR
        pygame.draw.ellipse(surface, color, (self.x, self.y, self.width, self.height))
    def get_rect(self): return pygame.Rect(self.x, self.y, self.width, self.height)


class Item:
    def __init__(self, x, y, type_name):
        self.x = x
        self.y = y
        self.type = type_name 
        self.size = 28
        self.speed_x = -2.5

    def update(self): self.x += self.speed_x
    def draw(self, surface):
        color = GREEN_COLOR if self.type == "HEAL" else (CYAN_COLOR if self.type == "SHIELD" else RED_COLOR)
        text_char = "H" if self.type == "HEAL" else ("K" if self.type == "SHIELD" else "S")
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.size // 2, width=2)
        draw_text(surface, text_char, font_admin, WHITE, (int(self.x), int(self.y)))
    def get_rect(self): return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)


class Boss:
    def __init__(self):
        self.width = 120
        self.height = 120
        self.x = SCREEN_WIDTH + 50
        self.y = SCREEN_HEIGHT // 3 + 20
        self.version = 1 
        self.max_hp = 100
        self.hp = 100
        self.speed_y = 2
        self.state = "ENTER"  
        self.last_attack_time = pygame.time.get_ticks()
        self.attack_cooldown = 1500  

    def update(self):
        if self.state == "ENTER":
            if self.x > SCREEN_WIDTH - 150: self.x -= 2
            else: self.state = "BATTLE"
        elif self.state == "BATTLE":
            self.y += self.speed_y
            if self.y <= 130 or self.y >= SCREEN_HEIGHT - 220:
                self.speed_y *= -1

    def draw(self, surface):
        if boss_sprite:
            # Nếu có tệp ảnh boss.png, hệ thống sẽ vẽ ảnh lên màn hình
            surface.blit(boss_sprite, (self.x, self.y))
            if self.version == 2:
                # Tạo hào quang đỏ bao quanh khi boss tức giận tiến hóa v2
                pygame.draw.rect(surface, RED_COLOR, (self.x, self.y, self.width, self.height), width=3, border_radius=10)
        else:
            # Bản vẽ dự phòng nếu không tìm thấy tệp ảnh của bạn
            color = (150, 50, 200) if self.version == 1 else (255, 0, 50)
            pygame.draw.rect(surface, color, (self.x, self.y, self.width, self.height), border_radius=12)
            pygame.draw.rect(surface, (80, 20, 120), (self.x + 10, self.y + 10, self.width - 20, self.height - 20), border_radius=8)
            pygame.draw.circle(surface, WHITE, (self.x + 35, self.y + 40), 10)
            pygame.draw.circle(surface, WHITE, (self.x + 75, self.y + 40), 10)

    def get_rect(self): return pygame.Rect(self.x, self.y, self.width, self.height)


class BossBullet:
    def __init__(self, x, y, is_minion=False):
        self.x = x
        self.y = y
        self.is_minion = is_minion
        self.radius = 10 if not is_minion else 15
        self.speed = 5.5 if not is_minion else 7

    def update(self): self.x -= self.speed
    def draw(self, surface):
        if not self.is_minion:
            pygame.draw.circle(surface, RED_COLOR, (int(self.x), int(self.y)), self.radius)
        else:
            # Quái vật nhỏ (Đệ tử của V2) hình tam giác mũi tên tiến công
            pygame.draw.polygon(surface, (230, 50, 50), [(self.x, self.y-12), (self.x-22, self.y), (self.x, self.y+12)])
            pygame.draw.circle(surface, GOLD_COLOR, (int(self.x - 6), int(self.y)), 4)
            
    def get_rect(self): return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


def draw_text(surface, text, font, color, center_pos):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=center_pos)
    surface.blit(text_surface, text_rect)


class Game:
    def __init__(self):
        self.bird = Bird()
        self.pipes = []
        self.bananas = []
        self.boss_bullets = []
        self.items = []
        
        # Tạo mảng mây ngẫu nhiên ban đầu
        self.clouds = [Cloud(is_random_x=True) for _ in range(5)]
        self.boss = None
        
        self.score = 0
        self.high_score = load_high_score()  
        self.game_state = "START" 
        self.last_pipe_time = pygame.time.get_ticks() - PIPE_FREQUENCY
        self.last_shoot_time = 0
        
        self.admin_mode = False        
        self.god_mode = False 
        self.custom_speed = DEFAULT_PIPE_SPEED
        self.custom_gap = DEFAULT_PIPE_GAP
        
        self.laser_y = 0
        self.laser_active = False
        self.laser_start_time = 0
        self.admin_btn_rect = pygame.Rect(15, 15, 45, 45) 
        
        # --- QUẢN LÝ THỜI GIAN NGÀY ĐÊM (5 phút = 300.000 ms) ---
        self.day_night_duration = 300000 
        self.is_daytime = True

    def trigger_boss_battle(self):
        self.pipes.clear()
        self.boss = Boss()

    def reset_game(self):
        self.bird = Bird()
        self.pipes.clear()
        self.bananas.clear()
        self.boss_bullets.clear()
        self.items.clear()
        self.boss = None
        self.laser_active = False
        self.score = 0
        self.last_pipe_time = pygame.time.get_ticks()
        self.game_state = "PLAYING"

    def run(self):
        running = True
        while running:
            clock.tick(FPS)
            current_time = pygame.time.get_ticks()

            # Cập nhật chu kỳ ngày đêm dựa trên bộ đếm thời gian thực
            self.is_daytime = ((current_time // self.day_night_duration) % 2 == 0)

            # Mây trôi liên tục ở màn hình nền
            if len(self.clouds) < 6 and random.random() < 0.01:
                self.clouds.append(Cloud())

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()
                    
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    
                    if QUYEN_ADMIN == 1 and self.admin_btn_rect.collidepoint(mx, my):
                        self.admin_mode = not self.admin_mode
                        continue

                    if self.admin_mode:
                        if 50 <= mx <= 400 and 250 <= my <= 290:
                            self.god_mode = not self.god_mode
                        elif 50 <= mx <= 220 and 330 <= my <= 365:
                            self.custom_speed = max(1.0, self.custom_speed - 0.5)
                        elif 230 <= mx <= 400 and 330 <= my <= 365:
                            self.custom_speed = min(10.0, self.custom_speed + 0.5)
                        elif 50 <= mx <= 400 and 490 <= my <= 535: 
                            self.score = 100
                            self.trigger_boss_battle()
                            self.admin_mode = False
                            if self.game_state == "START": self.game_state = "PLAYING"
                        elif 150 <= mx <= 300 and 560 <= my <= 600:
                            self.admin_mode = False
                        continue

                    if self.game_state == "WIN":
                        if SCREEN_WIDTH//2 - 130 <= mx <= SCREEN_WIDTH//2 - 10 and 480 <= my <= 525:
                            self.reset_game()
                        elif SCREEN_WIDTH//2 + 10 <= mx <= SCREEN_WIDTH//2 + 130 and 480 <= my <= 525:
                            pygame.quit()
                            sys.exit()
                        continue

                    if self.game_state == "START":
                        self.game_state = "PLAYING"
                        self.bird.flap(DEFAULT_FLAP_STRENGTH)
                    elif self.game_state == "PLAYING":
                        self.bird.flap(DEFAULT_FLAP_STRENGTH)
                    elif self.game_state == "GAMEOVER":
                        self.reset_game()

            # --- VÒNG LẶP LOGIC CHÍNH ---
            if self.game_state == "PLAYING" and not self.admin_mode:
                self.bird.update(DEFAULT_GRAVITY)
                
                for cloud in self.clouds[:]:
                    cloud.update()
                    if cloud.x + cloud.size < -50: self.clouds.remove(cloud)

                if self.score >= 100 and self.boss is None:
                    self.trigger_boss_battle()

                if self.boss is None:
                    if current_time - self.last_pipe_time > PIPE_FREQUENCY:
                        self.pipes.append(Pipe(SCREEN_WIDTH, self.custom_gap))
                        self.last_pipe_time = current_time

                    for pipe in self.pipes[:]:
                        pipe.update(self.custom_speed)
                        if not self.god_mode and self.bird.shield_timer <= 0 and pipe.collide(self.bird.get_rect()):
                            if sound_hit: sound_hit.play()
                            self.game_state = "GAMEOVER"
                        if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                            self.score += 1
                            if sound_score: sound_score.play()
                            pipe.passed = True
                        if pipe.is_offscreen(): self.pipes.remove(pipe)
                else:
                    self.boss.update()

                    shoot_cooldown = 120 if self.bird.power_timer > 0 else 250
                    if current_time - self.last_shoot_time > shoot_cooldown:
                        is_super = True if self.bird.power_timer > 0 else False
                        self.bananas.append(BananaBullet(self.bird.x + 15, self.bird.y, is_super))
                        self.last_shoot_time = current_time

                    for banana in self.bananas[:]:
                        banana.update()
                        if self.boss.get_rect().colliderect(banana.get_rect()):
                            self.boss.hp -= banana.damage
                            if banana in self.bananas: self.bananas.remove(banana)
                            
                            if random.random() < 0.15: # Tăng tỷ lệ rơi item lên 15%
                                itype = random.choice(["HEAL", "SHIELD", "POWER"])
                                self.items.append(Item(self.boss.x, self.boss.y + 40, itype))

                            if self.boss.hp <= 0:
                                if self.boss.version == 1:
                                    self.boss.version = 2
                                    self.boss.max_hp = 200
                                    self.boss.hp = 200
                                    self.boss.attack_cooldown = 800 
                                    self.boss.speed_y = 4
                                    if sound_powerup: sound_powerup.play()
                                else:
                                    self.score += 1000
                                    self.game_state = "WIN"
                                    if self.score > self.high_score:
                                        self.high_score = self.score
                                        save_high_score(self.high_score)
                                break
                        elif banana.x > SCREEN_WIDTH:
                            if banana in self.bananas: self.bananas.remove(banana)

                    for item in self.items[:]:
                        item.update()
                        if item.get_rect().colliderect(self.bird.get_rect()):
                            if sound_powerup: sound_powerup.play()
                            if item.type == "HEAL": self.score += 15
                            elif item.type == "SHIELD": self.bird.shield_timer = 300
                            elif item.type == "POWER": self.bird.power_timer = 300
                            self.items.remove(item)
                        elif item.x < 0: self.items.remove(item)

                    if self.boss and self.boss.state == "BATTLE" and current_time - self.boss.last_attack_time > self.boss.attack_cooldown:
                        self.boss.last_attack_time = current_time
                        skills = ["BULLET", "LASER"] if self.boss.version == 1 else ["BULLET", "LASER", "MINION"]
                        stype = random.choice(skills)
                        
                        if stype == "BULLET":
                            self.boss_bullets.append(BossBullet(self.boss.x, self.boss.y + 20))
                            self.boss_bullets.append(BossBullet(self.boss.x, self.boss.y + 100))
                        elif stype == "LASER" and not self.laser_active:
                            self.laser_active = True
                            self.laser_y = self.bird.y
                            self.laser_start_time = current_time
                            if sound_laser: sound_laser.play()
                        elif stype == "MINION":
                            self.boss_bullets.append(BossBullet(self.boss.x, self.boss.y + 50, is_minion=True))

                    for b_bullet in self.boss_bullets[:]:
                        b_bullet.update()
                        if not self.god_mode and self.bird.shield_timer <= 0 and b_bullet.get_rect().colliderect(self.bird.get_rect()):
                            if sound_hit: sound_hit.play()
                            self.game_state = "GAMEOVER"
                        if b_bullet.x < 0: self.boss_bullets.remove(b_bullet)

                    if self.laser_active:
                        elapsed = current_time - self.laser_start_time
                        if elapsed > 400: 
                            laser_rect = pygame.Rect(0, self.laser_y - 15, SCREEN_WIDTH, 30)
                            if not self.god_mode and self.bird.shield_timer <= 0 and laser_rect.colliderect(self.bird.get_rect()):
                                if sound_hit: sound_hit.play()
                                self.game_state = "GAMEOVER"
                        if elapsed > 900: self.laser_active = False

                if self.bird.y + self.bird.radius >= SCREEN_HEIGHT - 50:
                    if self.god_mode or self.bird.shield_timer > 0:
                        self.bird.y = SCREEN_HEIGHT - 50 - self.bird.radius
                        self.bird.velocity = 0
                    else:
                        if sound_hit: sound_hit.play()
                        self.game_state = "GAMEOVER"

            # --- ĐỒ HỌA GIAO DIỆN NỀN ---
            sky_color = COLOR_DAY_SKY if self.is_daytime else COLOR_NIGHT_SKY
            screen.fill(sky_color)

            # Vẽ Thiên thể (Mặt trời hoặc Mặt trăng)
            if self.is_daytime:
                pygame.draw.circle(screen, (255, 220, 60), (360, 110), 30)
                pygame.draw.circle(screen, (255, 240, 150), (360, 110), 38, width=2)
            else:
                pygame.draw.circle(screen, (230, 230, 240), (360, 110), 25)
                pygame.draw.circle(screen, sky_color, (348, 104), 22) # Tạo hình khuyết lưỡi liềm

            # Vẽ mây
            for cloud in self.clouds: cloud.draw(screen)

            for pipe in self.pipes: pipe.draw(screen)
            for banana in self.bananas: banana.draw(screen)
            for b_bullet in self.boss_bullets: b_bullet.draw(screen)
            for item in self.items: item.draw(screen)

            if self.laser_active and self.boss:
                if (current_time - self.laser_start_time) < 400:
                    pygame.draw.line(screen, (255, 0, 0), (0, self.laser_y), (SCREEN_WIDTH, self.laser_y), 2)
                else:
                    pygame.draw.rect(screen, (255, 50, 50), (0, self.laser_y - 15, SCREEN_WIDTH, 30))
                    pygame.draw.rect(screen, WHITE, (0, self.laser_y - 5, SCREEN_WIDTH, 10))

            if self.boss: self.boss.draw(screen)

            # THANH MÁU SAILOR PIECE KHỔNG LỒ CỐ ĐỊNH TRÊN ĐẦU MÀN HÌNH
            if self.boss:
                hp_box_rect = pygame.Rect(30, 22, SCREEN_WIDTH - 60, 26)
                pygame.draw.rect(screen, (30, 30, 30), hp_box_rect, border_radius=6)
                pygame.draw.rect(screen, GOLD_COLOR, hp_box_rect, width=3, border_radius=6)
                
                pct = max(0, self.boss.hp / self.boss.max_hp)
                hp_fill_width = int((SCREEN_WIDTH - 66) * pct)
                if hp_fill_width > 0:
                    b_color = (200, 50, 250) if self.boss.version == 1 else RED_COLOR
                    pygame.draw.rect(screen, b_color, (33, 25, hp_fill_width, 20), border_radius=4)
                
                label = f"SAILOR BOSS V{self.boss.version}: {self.boss.hp}/{self.boss.max_hp}"
                draw_text(screen, label, font_admin, WHITE, (SCREEN_WIDTH//2, 35))

            # Vẽ thanh đất cố định ở đáy
            pygame.draw.rect(screen, GROUND_COLOR, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
            pygame.draw.line(screen, (115, 191, 46), (0, SCREEN_HEIGHT - 50), (SCREEN_WIDTH, SCREEN_HEIGHT - 50), 5)
            self.bird.draw(screen)

            # NÚT ADMIN TRÒN ĐA NĂNG (GÓC TRÁI)
            if QUYEN_ADMIN == 1:
                pygame.draw.circle(screen, GOLD_COLOR, (self.admin_btn_rect.centerx, self.admin_btn_rect.centery), 22)
                pygame.draw.circle(screen, (50, 50, 50), (self.admin_btn_rect.centerx, self.admin_btn_rect.centery), 18)
                draw_text(screen, "MOD", font_admin, GOLD_COLOR, (self.admin_btn_rect.centerx, self.admin_btn_rect.centery))

            if self.game_state == "PLAYING" and not self.boss:
                draw_text(screen, str(self.score), font_score, WHITE, (SCREEN_WIDTH // 2, 80))

            if self.game_state == "START" and not self.admin_mode:
                draw_text(screen, "FLAPPY BIRD", font_title, WHITE, (SCREEN_WIDTH // 2, 250))
                draw_text(screen, "Cham man hinh de bat dau", font_msg, WHITE, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

            elif self.game_state == "GAMEOVER":
                draw_text(screen, "GAME OVER", font_title, RED_COLOR, (SCREEN_WIDTH // 2, 250))
                draw_text(screen, "Cham de bat dau lai", font_msg, WHITE, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

            elif self.game_state == "WIN":
                win_rect = pygame.Rect(40, SCREEN_HEIGHT // 2 - 150, SCREEN_WIDTH - 80, 300)
                pygame.draw.rect(screen, (20, 20, 20), win_rect, border_radius=15)
                pygame.draw.rect(screen, GOLD_COLOR, win_rect, width=4, border_radius=15)
                
                draw_text(screen, "VICTORY!", font_title, GOLD_COLOR, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 90))
                draw_text(screen, f"Tong diem: {self.score}", font_msg, WHITE, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
                
                btn_replay = pygame.Rect(SCREEN_WIDTH//2 - 130, SCREEN_HEIGHT//2 + 40, 120, 45)
                pygame.draw.rect(screen, GREEN_COLOR, btn_replay, border_radius=8)
                draw_text(screen, "CHOI LAI", font_msg, WHITE, (SCREEN_WIDTH//2 - 70, SCREEN_HEIGHT//2 + 62))
                
                btn_exit = pygame.Rect(SCREEN_WIDTH//2 + 10, SCREEN_HEIGHT//2 + 40, 120, 45)
                pygame.draw.rect(screen, RED_COLOR, btn_exit, border_radius=8)
                draw_text(screen, "THOAT", font_msg, WHITE, (SCREEN_WIDTH//2 + 70, SCREEN_HEIGHT//2 + 62))

            if self.admin_mode:
                admin_rect = pygame.Rect(30, 140, 390, 450)
                pygame.draw.rect(screen, (40, 40, 40), admin_rect, border_radius=15)
                pygame.draw.rect(screen, GOLD_COLOR, admin_rect, width=3, border_radius=15)
                
                draw_text(screen, "=== ADMIN PANEL ===", font_score, GOLD_COLOR, (SCREEN_WIDTH // 2, 180))
                
                god_btn = pygame.Rect(50, 250, 350, 40)
                pygame.draw.rect(screen, GREEN_COLOR if self.god_mode else RED_COLOR, god_btn, border_radius=8)
                draw_text(screen, f"BAT TU: {'BAT (ON)' if self.god_mode else 'TAT (OFF)'}", font_msg, WHITE, (SCREEN_WIDTH // 2, 270))
                
                draw_text(screen, f"Toc do Ong: {self.custom_speed}", font_admin, WHITE, (SCREEN_WIDTH // 2, 310))
                pygame.draw.rect(screen, (100, 100, 100), (50, 330, 170, 35), border_radius=5)
                draw_text(screen, "GIAM TOI DA -", font_admin, WHITE, (135, 347))
                pygame.draw.rect(screen, (100, 100, 100), (230, 330, 170, 35), border_radius=5)
                draw_text(screen, "TANG TOC +", font_admin, WHITE, (315, 347))
                
                boss_btn = pygame.Rect(50, 490, 350, 45)
                pygame.draw.rect(screen, (150, 50, 200), boss_btn, border_radius=8)
                draw_text(screen, "⚡ GỌI THỨC TỈNH BOSS ⚡", font_msg, WHITE, (SCREEN_WIDTH // 2, 512))

                draw_text(screen, "Bấm lại nút MOD ở góc trái để đóng", font_admin, CYAN_COLOR, (SCREEN_WIDTH // 2, 565))

            pygame.display.flip()


if __name__ == "__main__":
    game = Game()
    game.run()