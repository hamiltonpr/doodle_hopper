import cv2
import pygame

from character import Character
from background import BackgroundManager
from detector import PersonDetector


pygame.init()

SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
FPS = 60

BG_COLOR = (245, 245, 255)
TEXT_COLOR = (20, 20, 20)
SCROLL_TRIGGER_Y = 300

# Camera-to-game tuning
X_SMOOTHING = 0.25
Y_SMOOTHING = 0.25

# Upward body motion thresholds
JUMP_DEADZONE = 0.015          # minimum upward normalized movement to count
JUMP_VELOCITY_TRIGGER = 0.012  # upward speed needed to trigger jump
MIN_JUMP_STRENGTH = 10
MAX_JUMP_STRENGTH = 16

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Camera Doodle Jump")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)


class CameraController:
    def __init__(self):
        self.detector = PersonDetector()

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam.")

        self.smoothed_x = None
        self.smoothed_y = None
        self.prev_y = None

        self.jump_armed = True

    def read_control(self):
        """
        Returns:
            {
                "has_person": bool,
                "x_norm": float or None,
                "jump": bool,
                "jump_strength": float or None,
                "debug_frame": frame
            }
        """
        ok, frame = self.cap.read()
        if not ok:
            return {
                "has_person": False,
                "x_norm": None,
                "jump": False,
                "jump_strength": None,
                "debug_frame": None,
            }

        frame = cv2.flip(frame, 1)
        center, keypoints = self.detector.process_frame(frame)
        self.detector.draw_keypoints(frame, keypoints)

        if center is None:
            return {
                "has_person": False,
                "x_norm": None,
                "jump": False,
                "jump_strength": None,
                "debug_frame": frame,
            }

        h, w, _ = frame.shape
        x_px, y_px = center
        x_norm = x_px / w
        y_norm = y_px / h

        # Smooth x/y
        if self.smoothed_x is None:
            self.smoothed_x = x_norm
            self.smoothed_y = y_norm
            self.prev_y = y_norm
        else:
            self.smoothed_x = X_SMOOTHING * x_norm + (1 - X_SMOOTHING) * self.smoothed_x
            self.smoothed_y = Y_SMOOTHING * y_norm + (1 - Y_SMOOTHING) * self.smoothed_y

        # Upward movement means y is decreasing
        upward_velocity = self.prev_y - self.smoothed_y
        self.prev_y = self.smoothed_y

        jump = False
        jump_strength = None

        # Trigger only once per upward burst
        if self.jump_armed and upward_velocity > JUMP_VELOCITY_TRIGGER:
            jump = True

            # Map upward velocity to game jump strength
            scaled = upward_velocity * 600
            jump_strength = max(MIN_JUMP_STRENGTH, min(MAX_JUMP_STRENGTH, scaled))

            self.jump_armed = False

        # Re-arm when person settles back down / stops rising
        if upward_velocity < JUMP_DEADZONE:
            self.jump_armed = True

        # Draw center
        cv2.circle(frame, (x_px, y_px), 8, (0, 0, 255), -1)
        cv2.putText(
            frame,
            f"x={self.smoothed_x:.2f} y={self.smoothed_y:.2f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            frame,
            f"up_vel={upward_velocity:.4f}",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
            cv2.LINE_AA,
        )

        return {
            "has_person": True,
            "x_norm": self.smoothed_x,
            "jump": jump,
            "jump_strength": jump_strength,
            "debug_frame": frame,
        }

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()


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


def draw_ui(score, game_over, has_person):
    score_surf = font.render(f"Score: {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (15, 15))

    status = "Tracking" if has_person else "No person detected"
    status_surf = font.render(status, True, TEXT_COLOR if has_person else (180, 40, 40))
    screen.blit(status_surf, (15, 50))

    if game_over:
        msg1 = font.render("Game Over", True, (180, 40, 40))
        msg2 = font.render("Press R to restart", True, TEXT_COLOR)
        screen.blit(msg1, (SCREEN_WIDTH // 2 - msg1.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        screen.blit(msg2, (SCREEN_WIDTH // 2 - msg2.get_width() // 2, SCREEN_HEIGHT // 2 + 5))


def main():
    player, bg, score, game_over = reset_game()
    controller = CameraController()

    running = True
    has_person = False

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_r:
                    player, bg, score, game_over = reset_game()

        control = controller.read_control()
        has_person = control["has_person"]

        if control["debug_frame"] is not None:
            cv2.imshow("Detector Debug", control["debug_frame"])

        if not game_over:
            # Horizontal movement from camera x
            if has_person and control["x_norm"] is not None:
                player.set_x_from_camera(control["x_norm"], SCREEN_WIDTH)

            # Jump from upward body movement
            if has_person and control["jump"]:
                player.jump(control["jump_strength"])

            player.apply_gravity()
            player.move_vertical()

            bg.check_landing(player)

            if player.rect.top < SCROLL_TRIGGER_Y and player.vy < 0:
                scroll_amount = SCROLL_TRIGGER_Y - player.rect.top
                player.rect.top = SCROLL_TRIGGER_Y
                bg.scroll_down(scroll_amount)
                score += int(scroll_amount)

            bg.remove_offscreen_platforms()
            bg.spawn_new_platforms()

            if player.rect.top > SCREEN_HEIGHT:
                game_over = True

        screen.fill(BG_COLOR)
        bg.draw(screen)
        player.draw(screen)
        draw_ui(score, game_over, has_person)

        pygame.display.flip()

        # allow closing OpenCV window
        if cv2.waitKey(1) & 0xFF == 27:
            running = False

    controller.release()
    pygame.quit()


if __name__ == "__main__":
    main()