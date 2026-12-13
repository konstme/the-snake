"""Игра «Изгиб Питона»."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
KEY_DIRECTIONS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20
WINDOW_TITLE = 'Змейка. Рекорд — {}'

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
clock = pygame.time.Clock()


class GameObject:
    """Общий класс для объектов на поле."""

    def __init__(self, body_color=None):
        """Задаёт начальную позицию и цвет объекта."""
        self.position = CENTER_POSITION
        self.body_color = body_color

    def draw(self):
        """Отрисовывает объект в дочернем классе."""
        pass


class Apple(GameObject):
    """Яблоко на свободной клетке поля."""

    def __init__(self, occupied=()):
        """Размещает яблоко на поле."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=()):
        """Выбирает клетку, не занятую змейкой."""
        free_cells = ALL_CELLS - set(occupied)
        self.position = choice(tuple(free_cells)) if free_cells else None

    def draw(self):
        """Рисует яблоко."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка и её движение по полю."""

    def __init__(self):
        """Ставит змейку в центр и направляет вправо."""
        super().__init__(SNAKE_COLOR)
        self.reset(RIGHT)

    def reset(self, direction=None):
        """Возвращает змейку в центр поля без хвоста."""
        self.length = 1
        self.position = CENTER_POSITION
        self.positions = [self.position]
        self.direction = direction or choice(DIRECTIONS)
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Применяет выбранный поворот."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, apple_position=None):
        """Перемещает голову на одну клетку с переходом через край."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        if self.position == apple_position:
            self.length += 1
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Стирает освободившуюся клетку и рисует голову."""
        if self.last is not None:
            tail = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, tail)
        rect = pygame.Rect(self.get_head_position(), (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(game_object):
    """Обрабатывает повороты, выход по Esc и закрытие окна."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            key = (event.key, game_object.direction)
            game_object.next_direction = KEY_DIRECTIONS.get(
                key, game_object.direction
            )


def main():
    """Запускает игру и обновляет поле на каждом шаге."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    pygame.display.set_caption(WINDOW_TITLE.format(record))
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()
    apple.draw()
    pygame.display.update()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move(apple.position)
        head = snake.get_head_position()

        if head == apple.position:
            apple.randomize_position(snake.positions)
            if snake.length > record:
                record = snake.length
                pygame.display.set_caption(WINDOW_TITLE.format(record))

        if apple.position is None or head in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            if apple.position is None or apple.position in snake.positions:
                apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
