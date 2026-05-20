import pygame
import random
import sys

CELL_SIZE = 30
COLS = 10
ROWS = 20
PLAYFIELD_W = COLS * CELL_SIZE
PLAYFIELD_H = ROWS * CELL_SIZE
SIDEBAR_W = 180
WIDTH = PLAYFIELD_W + SIDEBAR_W
HEIGHT = PLAYFIELD_H

BLACK = (10, 10, 16)
GREY = (40, 40, 50)
LIGHT_GREY = (90, 90, 105)
WHITE = (235, 235, 240)

SHAPES = {
    "I": [[(0, 1), (1, 1), (2, 1), (3, 1)]],
    "O": [[(0, 0), (1, 0), (0, 1), (1, 1)]],
    "T": [
        [(0, 1), (1, 1), (2, 1), (1, 0)],
        [(1, 0), (1, 1), (1, 2), (2, 1)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (1, 1), (1, 2), (0, 1)],
    ],
    "S": [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
    ],
    "Z": [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
    ],
    "J": [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    "L": [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
}

COLORS = {
    "I": (80, 200, 230),
    "O": (240, 220, 80),
    "T": (180, 90, 200),
    "S": (90, 210, 110),
    "Z": (230, 80, 90),
    "J": (80, 120, 230),
    "L": (240, 160, 70),
}

SCORE_PER_LINES = {1: 100, 2: 300, 3: 500, 4: 800}


def rotate_offsets(shape, rotation):
    rotations = SHAPES[shape]
    return rotations[rotation % len(rotations)]


def new_piece():
    shape = random.choice(list(SHAPES.keys()))
    return {"shape": shape, "rotation": 0, "x": COLS // 2 - 2, "y": -1}


def cells_of(piece):
    return [
        (piece["x"] + ox, piece["y"] + oy)
        for ox, oy in rotate_offsets(piece["shape"], piece["rotation"])
    ]


def collides(piece, grid):
    for x, y in cells_of(piece):
        if x < 0 or x >= COLS or y >= ROWS:
            return True
        if y >= 0 and grid[y][x] is not None:
            return True
    return False


def lock_piece(piece, grid):
    for x, y in cells_of(piece):
        if 0 <= y < ROWS and 0 <= x < COLS:
            grid[y][x] = piece["shape"]


def clear_lines(grid):
    new_grid = [row for row in grid if any(cell is None for cell in row)]
    cleared = ROWS - len(new_grid)
    for _ in range(cleared):
        new_grid.insert(0, [None] * COLS)
    return new_grid, cleared


def draw_cell(surface, color, gx, gy, offset_x=0):
    rect = pygame.Rect(
        offset_x + gx * CELL_SIZE, gy * CELL_SIZE, CELL_SIZE, CELL_SIZE
    )
    pygame.draw.rect(surface, color, rect)
    pygame.draw.rect(surface, BLACK, rect, 2)


def draw_grid_bg(surface):
    pygame.draw.rect(surface, BLACK, (0, 0, PLAYFIELD_W, PLAYFIELD_H))
    for x in range(0, PLAYFIELD_W + 1, CELL_SIZE):
        pygame.draw.line(surface, GREY, (x, 0), (x, PLAYFIELD_H))
    for y in range(0, PLAYFIELD_H + 1, CELL_SIZE):
        pygame.draw.line(surface, GREY, (0, y), (PLAYFIELD_W, y))


def draw_sidebar(surface, font, small, score, lines, level, next_piece):
    pygame.draw.rect(surface, (20, 20, 28), (PLAYFIELD_W, 0, SIDEBAR_W, HEIGHT))
    pygame.draw.line(surface, LIGHT_GREY, (PLAYFIELD_W, 0), (PLAYFIELD_W, HEIGHT), 2)

    x0 = PLAYFIELD_W + 16
    surface.blit(font.render("TETRIS", True, WHITE), (x0, 14))
    surface.blit(small.render(f"Score: {score}", True, WHITE), (x0, 60))
    surface.blit(small.render(f"Lines: {lines}", True, WHITE), (x0, 84))
    surface.blit(small.render(f"Level: {level}", True, WHITE), (x0, 108))
    surface.blit(small.render("Next:", True, WHITE), (x0, 144))

    color = COLORS[next_piece["shape"]]
    preview_origin_x = PLAYFIELD_W + 30
    preview_origin_y = 170
    cell = 20
    for ox, oy in rotate_offsets(next_piece["shape"], 0):
        rect = pygame.Rect(
            preview_origin_x + ox * cell, preview_origin_y + oy * cell, cell, cell
        )
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, BLACK, rect, 2)

    controls = [
        "Controls:",
        "  ← → move",
        "  ↑ rotate",
        "  ↓ soft drop",
        "  Space hard drop",
        "  P pause",
        "  Esc quit",
    ]
    for i, line in enumerate(controls):
        surface.blit(small.render(line, True, LIGHT_GREY), (x0, 290 + i * 22))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 28, bold=True)
    small = pygame.font.SysFont("arial", 16)

    grid = [[None] * COLS for _ in range(ROWS)]
    piece = new_piece()
    next_p = new_piece()
    score = 0
    lines_cleared = 0
    level = 1
    fall_delay = 500
    fall_timer = 0
    game_over = False
    paused = False

    while True:
        dt = clock.tick(60)
        if not game_over and not paused:
            fall_timer += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if game_over:
                    if event.key == pygame.K_RETURN:
                        grid = [[None] * COLS for _ in range(ROWS)]
                        piece = new_piece()
                        next_p = new_piece()
                        score = 0
                        lines_cleared = 0
                        level = 1
                        fall_delay = 500
                        fall_timer = 0
                        game_over = False
                    continue
                if event.key == pygame.K_p:
                    paused = not paused
                    continue
                if paused:
                    continue
                if event.key == pygame.K_LEFT:
                    piece["x"] -= 1
                    if collides(piece, grid):
                        piece["x"] += 1
                elif event.key == pygame.K_RIGHT:
                    piece["x"] += 1
                    if collides(piece, grid):
                        piece["x"] -= 1
                elif event.key == pygame.K_UP:
                    old = piece["rotation"]
                    piece["rotation"] = (piece["rotation"] + 1) % len(SHAPES[piece["shape"]])
                    if collides(piece, grid):
                        piece["rotation"] = old
                elif event.key == pygame.K_DOWN:
                    piece["y"] += 1
                    if collides(piece, grid):
                        piece["y"] -= 1
                    else:
                        score += 1
                elif event.key == pygame.K_SPACE:
                    while not collides(piece, grid):
                        piece["y"] += 1
                        score += 2
                    piece["y"] -= 1
                    score -= 2
                    fall_timer = fall_delay

        if not game_over and not paused and fall_timer >= fall_delay:
            fall_timer = 0
            piece["y"] += 1
            if collides(piece, grid):
                piece["y"] -= 1
                lock_piece(piece, grid)
                grid, cleared = clear_lines(grid)
                if cleared:
                    score += SCORE_PER_LINES.get(cleared, 0) * level
                    lines_cleared += cleared
                    new_level = lines_cleared // 10 + 1
                    if new_level != level:
                        level = new_level
                        fall_delay = max(80, 500 - (level - 1) * 40)
                piece = next_p
                next_p = new_piece()
                if collides(piece, grid):
                    game_over = True

        screen.fill(BLACK)
        draw_grid_bg(screen)

        for y in range(ROWS):
            for x in range(COLS):
                shape = grid[y][x]
                if shape is not None:
                    draw_cell(screen, COLORS[shape], x, y)

        if not game_over:
            for x, y in cells_of(piece):
                if y >= 0:
                    draw_cell(screen, COLORS[piece["shape"]], x, y)

        draw_sidebar(screen, font, small, score, lines_cleared, level, next_p)

        if paused and not game_over:
            label = font.render("PAUSED", True, WHITE)
            rect = label.get_rect(center=(PLAYFIELD_W // 2, PLAYFIELD_H // 2))
            screen.blit(label, rect)

        if game_over:
            overlay = pygame.Surface((PLAYFIELD_W, PLAYFIELD_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            label = font.render("GAME OVER", True, WHITE)
            rect = label.get_rect(center=(PLAYFIELD_W // 2, PLAYFIELD_H // 2 - 16))
            screen.blit(label, rect)
            sub = small.render("Enter to restart", True, WHITE)
            sub_rect = sub.get_rect(center=(PLAYFIELD_W // 2, PLAYFIELD_H // 2 + 18))
            screen.blit(sub, sub_rect)

        pygame.display.flip()


if __name__ == "__main__":
    main()
