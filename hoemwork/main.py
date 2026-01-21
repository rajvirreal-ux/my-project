import pygame
import random
import sys
import os

# Initialize Pygame
pygame.init()

# ==================== CONSTANTS ====================
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 400
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
GREEN = (50, 205, 50)
YELLOW = (255, 215, 0)

# Game Settings
INITIAL_ENEMY_SPEED = 3
SPEED_INCREMENT = 0.5
SCORE_THRESHOLD_FOR_NEW_ENEMY = 5
POWERUP_DURATION = 300  # frames (5 seconds at 60 FPS)
POWERUP_SPAWN_CHANCE = 0.002  # probability per frame

# ==================== IMAGE LOADING ====================
IMAGE_DIR = r"C:\Users\rajvi\OneDrive\Desktop\study\PROGRAMING\hoemwork"

PLAYER_IMG = pygame.image.load(os.path.join(IMAGE_DIR, "player.png"))
ENEMY_IMG = pygame.image.load(os.path.join(IMAGE_DIR, "enemy.png"))
POWERUP_IMG = pygame.image.load(os.path.join(IMAGE_DIR, "powerup.png"))
BACKGROUND_IMG = pygame.image.load(os.path.join(IMAGE_DIR, "background.png"))

# Scale images
PLAYER_IMG = pygame.transform.scale(PLAYER_IMG, (50, 50))
ENEMY_IMG = pygame.transform.scale(ENEMY_IMG, (40, 40))
POWERUP_IMG = pygame.transform.scale(POWERUP_IMG, (30, 30))
BACKGROUND_IMG = pygame.transform.scale(BACKGROUND_IMG, (SCREEN_WIDTH, SCREEN_HEIGHT))

# ==================== PLAYER CLASS ====================
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 50
        self.speed = 5
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move_left(self):
        self.x = max(0, self.x - self.speed)
        self.rect.x = self.x

    def move_right(self):
        self.x = min(SCREEN_WIDTH - self.width, self.x + self.speed)
        self.rect.x = self.x

    def draw(self, screen):
        screen.blit(PLAYER_IMG, (self.x, self.y))

# ==================== ENEMY CLASS ====================
class Enemy:
    def __init__(self, base_speed):
        self.width = 40
        self.height = 40
        self.base_speed = base_speed
        self.speed = base_speed
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

    def reset(self, new_base_speed):
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.base_speed = new_base_speed
        self.speed = new_base_speed
        self.rect.x = self.x
        self.rect.y = self.y

    def apply_speed_modifier(self, modifier):
        self.speed = self.base_speed * modifier

    def draw(self, screen):
        screen.blit(ENEMY_IMG, (self.x, self.y))

# ==================== POWERUP CLASS ====================
class PowerUp:
    def __init__(self):
        self.width = 30
        self.height = 30
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = 2
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.active = False

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT

    def reset(self):
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.rect.x = self.x
        self.rect.y = self.y
        self.active = False

    def draw(self, screen):
        screen.blit(POWERUP_IMG, (self.x, self.y))

# ==================== GAME CLASS ====================
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Dodge the Enemy - Enhanced")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_over = False
        self.score = 0
        self.current_speed = INITIAL_ENEMY_SPEED
        self.player = Player(SCREEN_WIDTH // 2 - 25, SCREEN_HEIGHT - 70)
        self.enemies = [Enemy(self.current_speed)]
        self.powerup = None
        self.powerup_active = False
        self.powerup_timer = 0
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.restart()

    def handle_movement(self):
        if not self.game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.player.move_left()
            if keys[pygame.K_RIGHT]:
                self.player.move_right()

    def update_enemies(self):
        if self.game_over:
            return
        speed_modifier = 0.5 if self.powerup_active else 1.0
        for enemy in self.enemies:
            enemy.apply_speed_modifier(speed_modifier)
            enemy.update()
            if enemy.is_off_screen():
                self.score += 1
                self.increase_difficulty()
                enemy.reset(self.current_speed)

    def update_powerup(self):
        if self.game_over:
            return
        if self.powerup is None and random.random() < POWERUP_SPAWN_CHANCE:
            self.powerup = PowerUp()
        if self.powerup is not None:
            self.powerup.update()
            if self.player.rect.colliderect(self.powerup.rect):
                self.powerup_active = True
                self.powerup_timer = POWERUP_DURATION
                self.powerup = None
            elif self.powerup.is_off_screen():
                self.powerup = None
        if self.powerup_active:
            self.powerup_timer -= 1
            if self.powerup_timer <= 0:
                self.powerup_active = False

    def check_collisions(self):
        if self.game_over:
            return
        for enemy in self.enemies:
            if self.player.rect.colliderect(enemy.rect):
                self.game_over = True

    def increase_difficulty(self):
        self.current_speed += SPEED_INCREMENT
        if self.score % SCORE_THRESHOLD_FOR_NEW_ENEMY == 0 and len(self.enemies) < 5:
            self.enemies.append(Enemy(self.current_speed))

    def draw(self):
        self.screen.blit(BACKGROUND_IMG, (0, 0))
        if not self.game_over:
            self.player.draw(self.screen)
            for enemy in self.enemies:
                enemy.draw(self.screen)
            if self.powerup:
                self.powerup.draw(self.screen)
            score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (10, 10))
        else:
            game_over_text = self.font.render("GAME OVER", True, RED)
            score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = self.small_font.render("Press R to Restart", True, GREEN)
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 - 40))
            self.screen.blit(score_text, (SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2))
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 + 40))
        pygame.display.flip()

    def restart(self):
        self.game_over = False
        self.score = 0
        self.current_speed = INITIAL_ENEMY_SPEED
        self.player = Player(SCREEN_WIDTH // 2 - 25, SCREEN_HEIGHT - 70)
        self.enemies = [Enemy(self.current_speed)]
        self.powerup = None
        self.powerup_active = False
        self.powerup_timer = 0

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.handle_movement()
            self.update_enemies()
            self.update_powerup()
            self.check_collisions()
            self.draw()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
