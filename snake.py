import random
import tkinter as tk

CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
DELAY = 120

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game")
        self.canvas = tk.Canvas(
            root,
            width=GRID_WIDTH * CELL_SIZE,
            height=GRID_HEIGHT * CELL_SIZE,
            bg="black",
        )
        self.canvas.pack()

        self.direction = "Right"
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.food = None
        self.is_game_over = False

        self.root.bind("<Key>", self.on_key_press)
        self.spawn_food()
        self.draw()
        self.root.after(DELAY, self.game_loop)

    def spawn_food(self):
        available_positions = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        self.food = random.choice(available_positions)

    def draw_cell(self, position, color):
        x, y = position
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def draw(self):
        self.canvas.delete("all")
        for segment in self.snake:
            self.draw_cell(segment, "lime")
        if self.food:
            self.draw_cell(self.food, "red")

        if self.is_game_over:
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2,
                text="Game Over",
                fill="white",
                font=("Arial", 32, "bold"),
            )
            self.canvas.create_text(
                GRID_WIDTH * CELL_SIZE // 2,
                GRID_HEIGHT * CELL_SIZE // 2 + 40,
                text="Press Enter to restart",
                fill="white",
                font=("Arial", 16),
            )

    def on_key_press(self, event):
        key = event.keysym
        if self.is_game_over:
            if key == "Return":
                self.restart()
            return

        if key == "Up" and self.direction != "Down":
            self.direction = "Up"
        elif key == "Down" and self.direction != "Up":
            self.direction = "Down"
        elif key == "Left" and self.direction != "Right":
            self.direction = "Left"
        elif key == "Right" and self.direction != "Left":
            self.direction = "Right"

    def move_snake(self):
        head_x, head_y = self.snake[0]
        if self.direction == "Up":
            head_y -= 1
        elif self.direction == "Down":
            head_y += 1
        elif self.direction == "Left":
            head_x -= 1
        elif self.direction == "Right":
            head_x += 1

        new_head = (head_x, head_y)

        if (
            head_x < 0
            or head_x >= GRID_WIDTH
            or head_y < 0
            or head_y >= GRID_HEIGHT
            or new_head in self.snake
        ):
            self.is_game_over = True
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.spawn_food()
        else:
            self.snake.pop()

    def game_loop(self):
        if not self.is_game_over:
            self.move_snake()
            self.draw()
            self.root.after(DELAY, self.game_loop)
        else:
            self.draw()

    def restart(self):
        self.direction = "Right"
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.is_game_over = False
        self.spawn_food()
        self.draw()
        self.root.after(DELAY, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
