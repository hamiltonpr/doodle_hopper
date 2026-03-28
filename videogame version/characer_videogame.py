import pygame


class Character:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)

        self.vx = 0
        self.vy = 0

        self.move_speed = 7
        self.jump_strength = -16
        self.gravity = 0.7
        self.max_fall_speed = 16

        self.on_ground = False

    def handle_input(self, keys):
        self.vx = 0
        if keys[pygame.K_LEFT]:
            self.vx = -self.move_speed
        if keys[pygame.K_RIGHT]:
            self.vx = self.move_speed

    def jump(self):
        if self.on_ground:
            self.vy = self.jump_strength
            self.on_ground = False

    def apply_gravity(self):
        self.vy += self.gravity
        if self.vy > self.max_fall_speed:
            self.vy = self.max_fall_speed

    def move_horizontal(self, screen_width):
        self.rect.x += self.vx

        # wrap around screen edges
        if self.rect.right < 0:
            self.rect.left = screen_width
        elif self.rect.left > screen_width:
            self.rect.right = 0

    def move_vertical(self):
        self.rect.y += int(self.vy)

    def draw(self, screen):
        pygame.draw.rect(screen, (50, 120, 255), self.rect)