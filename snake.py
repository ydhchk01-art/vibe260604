import random
import tkinter as tk

CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
DELAY = 100

DIRECTIONS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}

OPPOSITE_DIRECTION = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game: Player vs AI")
        self.canvas = tk.Canvas(
            root,
            width=GRID_WIDTH * CELL_SIZE,
            height=GRID_HEIGHT * CELL_SIZE,
            bg="black",
        )
        self.canvas.pack()

        self.player_direction = "Right"
        self.ai_direction = "Left"
        self.player_snake = [(GRID_WIDTH // 2 + 3, GRID_HEIGHT // 2)]
        self.ai_snake = [(GRID_WIDTH // 2 - 3, GRID_HEIGHT // 2)]
        self.player_alive = True
        self.ai_alive = True
        self.player_score = 0
        self.ai_score = 0
        self.food = None
        self.is_game_over = False

        self.root.bind("<Key>", self.on_key_press)
        self.spawn_food()
        self.draw()
        self.root.after(DELAY, self.game_loop)

    def spawn_food(self):
        occupied = set(self.player_snake + self.ai_snake)
        available_positions = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        self.food = random.choice(available_positions) if available_positions else None

    def draw_cell(self, position, color):
        x, y = position
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def draw(self):
        self.canvas.delete("all")

        if self.food is not None:
            self.draw_cell(self.food, "red")

        for segment in self.player_snake:
            self.draw_cell(segment, "lime")
        for segment in self.ai_snake:
            self.draw_cell(segment, "cyan")

        self.canvas.create_text(
            100,
            10,
            text=f"Player: {self.player_score}",
            fill="lime",
            font=("Arial", 14, "bold"),
            anchor="nw",
        )
        self.canvas.create_text(
            100,
            30,
            text=f"AI: {self.ai_score}",
            fill="cyan",
            font=("Arial", 14, "bold"),
            anchor="nw",
        )
        self.canvas.create_text(
            10,
            GRID_HEIGHT * CELL_SIZE - 10,
            text="Use arrow keys to move. Press Enter to restart.",
            fill="white",
            font=("Arial", 12),
            anchor="sw",
        )

        if self.is_game_over:
            winner = "Draw"
            if self.player_score > self.ai_score:
                winner = "Player wins"
            elif self.ai_score > self.player_score:
                winner = "AI wins"
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 - 20,
                text="Game Over",
                fill="white",
                font=("Arial", 32, "bold"),
            )
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 + 20,
                text=winner,
                fill="white",
                font=("Arial", 20, "bold"),
            )
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 + 60,
                text="Press Enter to restart",
                fill="white",
                font=("Arial", 14),
            )

    def on_key_press(self, event):
        key = event.keysym
        if self.is_game_over:
            if key == "Return":
                self.restart()
            return

        if key in DIRECTIONS and key != OPPOSITE_DIRECTION[self.player_direction]:
            self.player_direction = key

    def get_next_head(self, direction, head):
        dx, dy = DIRECTIONS[direction]
        return head[0] + dx, head[1] + dy

    def is_safe(self, position, own_snake, other_snake):
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return False
        if position in own_snake:
            return False
        if position in other_snake:
            return False
        return True

    def choose_ai_direction(self):
        if not self.ai_alive:
            return self.ai_direction

        head = self.ai_snake[0]
        target = self.food if self.food is not None else head
        best_move = self.ai_direction
        best_distance = float("inf")

        for direction, (dx, dy) in DIRECTIONS.items():
            if direction == OPPOSITE_DIRECTION[self.ai_direction]:
                continue
            next_head = (head[0] + dx, head[1] + dy)
            if not self.is_safe(next_head, self.ai_snake, self.player_snake):
                continue
            distance = abs(next_head[0] - target[0]) + abs(next_head[1] - target[1])
            if distance < best_distance:
                best_distance = distance
                best_move = direction

        return best_move

    def move_competitors(self):
        if self.ai_alive:
            self.ai_direction = self.choose_ai_direction()

        next_positions = {}
        if self.player_alive:
            next_positions["player"] = self.get_next_head(self.player_direction, self.player_snake[0])
        if self.ai_alive:
            next_positions["ai"] = self.get_next_head(self.ai_direction, self.ai_snake[0])

        # Head collision: both move into same space
        if (
            self.player_alive
            and self.ai_alive
            and next_positions["player"] == next_positions["ai"]
        ):
            self.player_alive = False
            self.ai_alive = False
            self.is_game_over = True
            return

        self.resolve_move("player", next_positions)
        self.resolve_move("ai", next_positions)

        if not self.player_alive and not self.ai_alive:
            self.is_game_over = True

    def resolve_move(self, snake_name, next_positions):
        if snake_name == "player" and not self.player_alive:
            return
        if snake_name == "ai" and not self.ai_alive:
            return

        snake = self.player_snake if snake_name == "player" else self.ai_snake
        other_snake = self.ai_snake if snake_name == "player" else self.player_snake
        next_head = next_positions[snake_name]

        if not self.is_safe(next_head, snake, other_snake):
            if snake_name == "player":
                self.player_alive = False
            else:
                self.ai_alive = False
            return

        snake.insert(0, next_head)
        ate_food = self.food is not None and next_head == self.food
        if ate_food:
            if snake_name == "player":
                self.player_score += 1
            else:
                self.ai_score += 1
            self.spawn_food()
        else:
            snake.pop()

    def game_loop(self):
        if not self.is_game_over:
            self.move_competitors()
            if self.food is None:
                self.is_game_over = True
            self.draw()
            if not self.is_game_over:
                self.root.after(DELAY, self.game_loop)
        else:
            self.draw()

    def restart(self):
        self.player_direction = "Right"
        self.ai_direction = "Left"
        self.player_snake = [(GRID_WIDTH // 2 + 3, GRID_HEIGHT // 2)]
        self.ai_snake = [(GRID_WIDTH // 2 - 3, GRID_HEIGHT // 2)]
        self.player_alive = True
        self.ai_alive = True
        self.player_score = 0
        self.ai_score = 0
        self.food = None
        self.is_game_over = False
        self.spawn_food()
        self.draw()
        self.root.after(DELAY, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
