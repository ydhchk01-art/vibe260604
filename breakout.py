import pygame
import sys

# --- 게임 설정 ---
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

PADDLE_WIDTH = 120
PADDLE_HEIGHT = 16
PADDLE_COLOR = (255, 255, 255)
PADDLE_SPEED = 8

BALL_RADIUS = 10
BALL_COLOR = (255, 215, 0)
BALL_SPEED = 5

BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_WIDTH = 68
BRICK_HEIGHT = 24
BRICK_PADDING = 8
BRICK_OFFSET_TOP = 60
BRICK_OFFSET_LEFT = 35
BRICK_COLORS = [
    (255, 0, 0),
    (255, 165, 0),
    (255, 255, 0),
    (0, 128, 0),
    (0, 0, 255),
    (75, 0, 130),
]

pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("블럭깨기 (Breakout)")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

class Paddle(pygame.Rect):
    def __init__(self):
        super().__init__(WINDOW_WIDTH // 2 - PADDLE_WIDTH // 2,
                         WINDOW_HEIGHT - 50,
                         PADDLE_WIDTH,
                         PADDLE_HEIGHT)

    def move_left(self):
        if self.left > 0:
            self.left -= PADDLE_SPEED
            if self.left < 0:
                self.left = 0

    def move_right(self):
        if self.right < WINDOW_WIDTH:
            self.left += PADDLE_SPEED
            if self.right > WINDOW_WIDTH:
                self.right = WINDOW_WIDTH

    def draw(self, surface):
        pygame.draw.rect(surface, PADDLE_COLOR, self)

class Ball:
    def __init__(self):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT // 2
        self.vx = BALL_SPEED
        self.vy = -BALL_SPEED
        self.radius = BALL_RADIUS

    def rect(self):
        return pygame.Rect(self.x - self.radius,
                           self.y - self.radius,
                           self.radius * 2,
                           self.radius * 2)

    def move(self):
        self.x += self.vx
        self.y += self.vy

        if self.x - self.radius <= 0 or self.x + self.radius >= WINDOW_WIDTH:
            self.vx *= -1

        if self.y - self.radius <= 0:
            self.vy *= -1

    def draw(self, surface):
        pygame.draw.circle(surface, BALL_COLOR, (int(self.x), int(self.y)), self.radius)

class Brick(pygame.Rect):
    def __init__(self, x, y, color):
        super().__init__(x, y, BRICK_WIDTH, BRICK_HEIGHT)
        self.color = color
        self.alive = True

    def draw(self, surface):
        if self.alive:
            pygame.draw.rect(surface, self.color, self)
            pygame.draw.rect(surface, (0, 0, 0), self, 2)


def create_bricks():
    bricks = []
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            x = BRICK_OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
            y = BRICK_OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
            color = BRICK_COLORS[row % len(BRICK_COLORS)]
            bricks.append(Brick(x, y, color))
    return bricks


def draw_text(surface, text, x, y, color=(255, 255, 255)):
    rendered = font.render(text, True, color)
    surface.blit(rendered, (x, y))


def main():
    paddle = Paddle()
    ball = Ball()
    bricks = create_bricks()
    score = 0
    lives = 3
    game_over = False
    paused = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused
                if event.key == pygame.K_r and game_over:
                    paddle = Paddle()
                    ball = Ball()
                    bricks = create_bricks()
                    score = 0
                    lives = 3
                    game_over = False
                    paused = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            paddle.move_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            paddle.move_right()

        if not game_over and not paused:
            ball.move()

            if ball.rect().colliderect(paddle):
                ball.vy *= -1
                overlap = (ball.x - paddle.centerx) / (paddle.width / 2)
                ball.vx = BALL_SPEED * overlap

            for brick in bricks:
                if brick.alive and ball.rect().colliderect(brick):
                    brick.alive = False
                    score += 10
                    if abs(ball.x - brick.left) < BALL_RADIUS or abs(ball.x - brick.right) < BALL_RADIUS:
                        ball.vx *= -1
                    else:
                        ball.vy *= -1
                    break

            if ball.y - ball.radius > WINDOW_HEIGHT:
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    ball = Ball()

            if all(not brick.alive for brick in bricks):
                game_over = True

        screen.fill((20, 24, 40))
        paddle.draw(screen)
        ball.draw(screen)
        for brick in bricks:
            brick.draw(screen)

        draw_text(screen, f"SCORE: {score}", 20, 15)
        draw_text(screen, f"LIVES: {lives}", WINDOW_WIDTH - 140, 15)

        if paused and not game_over:
            draw_text(screen, "PAUSED - P 눌러 재개", WINDOW_WIDTH // 2 - 140, WINDOW_HEIGHT // 2 - 20)
        if game_over:
            draw_text(screen, "GAME OVER", WINDOW_WIDTH // 2 - 110, WINDOW_HEIGHT // 2 - 40)
            draw_text(screen, "R을 눌러 다시 시작", WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 10)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
