import pygame
import random


class Platform:
    def __init__(self, x, y, width=100, height=16):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, screen):
        pygame.draw.rect(screen, (60, 180, 75), self.rect)


class BackgroundManager:
    def __init__(self, screen_width, screen_height, platform_count=8):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.platform_count = platform_count
        self.platforms = []

        self.platform_width = 100
        self.platform_height = 16

        self._create_initial_platforms()

    def _create_initial_platforms(self):
        self.platforms.clear()

        # bottom starting platform
        start_x = self.screen_width // 2 - self.platform_width // 2
        start_y = self.screen_height - 60
        self.platforms.append(Platform(start_x, start_y, self.platform_width, self.platform_height))

        spacing = self.screen_height // self.platform_count

        for i in range(1, self.platform_count):
            y = self.screen_height - 60 - i * spacing
            x = random.randint(0, self.screen_width - self.platform_width)
            self.platforms.append(Platform(x, y, self.platform_width, self.platform_height))

    def scroll_down(self, amount):
        for platform in self.platforms:
            platform.rect.y += int(amount)

    def remove_offscreen_platforms(self):
        self.platforms = [p for p in self.platforms if p.rect.top < self.screen_height]

    def spawn_new_platforms(self):
        while len(self.platforms) < self.platform_count:
            highest_y = min(p.rect.y for p in self.platforms)
            new_y = highest_y - random.randint(70, 110)
            new_x = random.randint(0, self.screen_width - self.platform_width)
            self.platforms.append(Platform(new_x, new_y, self.platform_width, self.platform_height))

    def check_landing(self, character):
        character.on_ground = False

        if character.vy <= 0:
            return

        for platform in self.platforms:
            # only land if falling and crossing the top of the platform
            was_above = character.rect.bottom - int(character.vy) <= platform.rect.top
            now_touching = character.rect.bottom >= platform.rect.top
            horizontal_overlap = (
                character.rect.right > platform.rect.left
                and character.rect.left < platform.rect.right
            )

            if was_above and now_touching and horizontal_overlap:
                character.rect.bottom = platform.rect.top
                character.vy = 0
                character.on_ground = True
                return

    def draw(self, screen):
        for platform in self.platforms:
            platform.draw(screen)