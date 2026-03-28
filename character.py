import pygame


class Character:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)

        self.vx = 0
        self.vy = 0

        self.move_speed = 7
        self.jump_strength = -13
        self.gravity = 0.85
        self.max_fall_speed = 16

        self.on_ground = False

    def handle_input(self, keys):
        self.vx = 0
        if keys[pygame.K_LEFT]:
            self.vx = -self.move_speed
        if keys[pygame.K_RIGHT]:
            self.vx = self.move_speed

    def set_x_from_camera(self, normalized_x, screen_width):
        """
        normalized_x should be in [0, 1].
        Sets the character's horizontal center directly from camera position.
        """
        target_x = int(normalized_x * screen_width)
        self.rect.centerx = target_x

        # wrap around
        if self.rect.right < 0:
            self.rect.left = screen_width
        elif self.rect.left > screen_width:
            self.rect.right = 0

    def jump(self, strength=None):
        if self.on_ground:
            if strength is None:
                self.vy = self.jump_strength
            else:
                self.vy = -abs(strength)
            self.on_ground = False

    def apply_gravity(self):
        self.vy += self.gravity
        if self.vy > self.max_fall_speed:
            self.vy = self.max_fall_speed

    def move_horizontal(self, screen_width):
        self.rect.x += self.vx

        if self.rect.right < 0:
            self.rect.left = screen_width
        elif self.rect.left > screen_width:
            self.rect.right = 0

    def move_vertical(self):
        self.rect.y += int(self.vy)

    def draw(self, screen):
        pygame.draw.rect(screen, (50, 120, 255), self.rect)