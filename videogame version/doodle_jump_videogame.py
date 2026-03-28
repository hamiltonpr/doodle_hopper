import pygame
from character import Character
from background import BackgroundManager


pygame.init()

SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
FPS = 60

BG_COLOR = (245, 245, 255)
TEXT_COLOR = (20, 20, 20)

# Higher trigger = less frequent scrolling on small repeat bounces
SCROLL_TRIGGER_Y = 300

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Simple Doodle Jump")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)


def reset_game():
    bg = BackgroundManager(SCREEN_WIDTH, SCREEN_HEIGHT, platform_count=8)

    start_platform = bg.platforms[0]
    player = Character(
        start_platform.rect.centerx - 20,
        start_platform.rect.top - 40,
        width=40,
        height=40,
    )
    player.on_ground = True

    score = 0
    game_over = False
    return player, bg, score, game_over


def draw_ui(score, game_over):
    score_surf = font.render(f"Score: {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (15, 15))

    if game_over:
        msg1 = font.render("Game Over", True, (180, 40, 40))
        msg2 = font.render("Press R to restart", True, TEXT_COLOR)

        screen.blit(
            msg1,
            (SCREEN_WIDTH // 2 - msg1.get_width() // 2, SCREEN_HEIGHT // 2 - 40)
        )
        screen.blit(
            msg2,
            (SCREEN_WIDTH // 2 - msg2.get_width() // 2, SCREEN_HEIGHT // 2 + 5)
        )


def main():
    player, bg, score, game_over = reset_game()

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if not game_over:
                    if event.key == pygame.K_SPACE:
                        player.jump()
                else:
                    if event.key == pygame.K_r:
                        player, bg, score, game_over = reset_game()

        keys = pygame.key.get_pressed()

        if not game_over:
            player.handle_input(keys)
            player.move_horizontal(SCREEN_WIDTH)

            player.apply_gravity()
            player.move_vertical()

            bg.check_landing(player)

            # Only scroll when the player rises high enough on the screen
            if player.rect.top < SCROLL_TRIGGER_Y and player.vy < 0:
                scroll_amount = SCROLL_TRIGGER_Y - player.rect.top
                player.rect.top = SCROLL_TRIGGER_Y
                bg.scroll_down(scroll_amount)
                score += int(scroll_amount)

            bg.remove_offscreen_platforms()
            bg.spawn_new_platforms()

            # Lose if the player falls below the visible screen
            if player.rect.top > SCREEN_HEIGHT:
                game_over = True

        screen.fill(BG_COLOR)
        bg.draw(screen)
        player.draw(screen)
        draw_ui(score, game_over)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()