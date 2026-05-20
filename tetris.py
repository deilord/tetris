import pygame
import random
import sys

CELL_SIZE = 32
COLS = 10
ROWS = 20
PLAYFIELD_W = COLS * CELL_SIZE
PLAYFIELD_H = ROWS * CELL_SIZE
SIDEBAR_W = 230
MARGIN = 24

WIDTH = MARGIN + PLAYFIELD_W + MARGIN + SIDEBAR_W + MARGIN
HEIGHT = MARGIN + PLAYFIELD_H + MARGIN

PLAYFIELD_X = MARGIN
PLAYFIELD_Y = MARGIN
SIDEBAR_X = MARGIN + PLAYFIELD_W + MARGIN

BG_TOP = (16, 18, 34)
BG_BOTTOM = (6, 6, 14)
PLAYFIELD_BG = (12, 12, 22)
PANEL_BG = (26, 28, 44)
PANEL_BORDER = (70, 72, 105)
GRID_LINE = (32, 34, 52)
TEXT_PRIMARY = (240, 242, 250)
TEXT_DIM = (150, 154, 180)
TEXT_ACCENT = (140, 180, 250)
GLOW = (90, 130, 230)
FLASH = (245, 245, 255)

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
    "I": (90, 210, 240),
    "O": (245, 215, 90),
    "T": (190, 100, 220),
    "S": (110, 220, 130),
    "Z": (240, 95, 110),
    "J": (95, 130, 240),
    "L": (245, 165, 85),
}

SCORE_PER_LINES = {1: 100, 2: 300, 3: 500, 4: 800}

CLEAR_FLASH_MS = 220


def lighten(color, amount):
    return tuple(min(255, c + amount) for c in color)


def darken(color, amount):
    return tuple(max(0, c - amount) for c in color)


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


def full_rows(grid):
    return [y for y in range(ROWS) if all(cell is not None for cell in grid[y])]


def remove_rows(grid, rows):
    new_grid = [row for i, row in enumerate(grid) if i not in rows]
    for _ in range(len(rows)):
        new_grid.insert(0, [None] * COLS)
    return new_grid


def draw_block(surface, color, px, py, size=CELL_SIZE):
    bevel = max(3, size // 8)
    rect = pygame.Rect(px, py, size, size)
    pygame.draw.rect(surface, color, rect)
    top_light = lighten(color, 85)
    side_light = lighten(color, 45)
    side_dark = darken(color, 45)
    bottom_dark = darken(color, 85)
    pygame.draw.polygon(surface, top_light, [
        (px, py), (px + size, py),
        (px + size - bevel, py + bevel), (px + bevel, py + bevel),
    ])
    pygame.draw.polygon(surface, side_light, [
        (px, py), (px + bevel, py + bevel),
        (px + bevel, py + size - bevel), (px, py + size),
    ])
    pygame.draw.polygon(surface, side_dark, [
        (px + size, py), (px + size, py + size),
        (px + size - bevel, py + size - bevel), (px + size - bevel, py + bevel),
    ])
    pygame.draw.polygon(surface, bottom_dark, [
        (px, py + size), (px + size, py + size),
        (px + size - bevel, py + size - bevel), (px + bevel, py + size - bevel),
    ])
    pygame.draw.rect(surface, darken(color, 130), rect, 1)


def draw_ghost(surface, color, px, py, size=CELL_SIZE):
    rect = pygame.Rect(px + 2, py + 2, size - 4, size - 4)
    pygame.draw.rect(surface, color, rect, 2, border_radius=3)


def draw_background(surface):
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_playfield_frame(surface):
    rect = pygame.Rect(PLAYFIELD_X, PLAYFIELD_Y, PLAYFIELD_W, PLAYFIELD_H)
    pygame.draw.rect(surface, PLAYFIELD_BG, rect, border_radius=4)
    for x in range(1, COLS):
        gx = PLAYFIELD_X + x * CELL_SIZE
        pygame.draw.line(surface, GRID_LINE, (gx, PLAYFIELD_Y + 1),
                         (gx, PLAYFIELD_Y + PLAYFIELD_H - 1))
    for y in range(1, ROWS):
        gy = PLAYFIELD_Y + y * CELL_SIZE
        pygame.draw.line(surface, GRID_LINE, (PLAYFIELD_X + 1, gy),
                         (PLAYFIELD_X + PLAYFIELD_W - 1, gy))
    glow = pygame.Rect(PLAYFIELD_X - 4, PLAYFIELD_Y - 4,
                       PLAYFIELD_W + 8, PLAYFIELD_H + 8)
    pygame.draw.rect(surface, GLOW, glow, 1, border_radius=6)
    pygame.draw.rect(surface, PANEL_BORDER, rect, 2, border_radius=4)


def draw_panel(surface, x, y, w, h, title=None, title_font=None):
    rect = pygame.Rect(x, y, w, h)
    shadow = pygame.Rect(x + 2, y + 3, w, h)
    pygame.draw.rect(surface, (0, 0, 0, 0), shadow, border_radius=10)
    pygame.draw.rect(surface, darken(PANEL_BG, 14), shadow, border_radius=10)
    pygame.draw.rect(surface, PANEL_BG, rect, border_radius=10)
    pygame.draw.rect(surface, PANEL_BORDER, rect, 2, border_radius=10)
    if title and title_font:
        label = title_font.render(title, True, TEXT_DIM)
        surface.blit(label, (x + 14, y + 10))
        underline_y = y + 10 + label.get_height() + 4
        pygame.draw.line(surface, PANEL_BORDER,
                         (x + 14, underline_y), (x + w - 14, underline_y), 1)


def ghost_landing_y(piece, grid):
    p = dict(piece)
    while not collides(p, grid):
        p["y"] += 1
    p["y"] -= 1
    return p["y"]


def draw_piece_preview(surface, shape, cx, cy, size=22):
    offsets = rotate_offsets(shape, 0)
    xs = [ox for ox, _ in offsets]
    ys = [oy for _, oy in offsets]
    w = (max(xs) - min(xs) + 1) * size
    h = (max(ys) - min(ys) + 1) * size
    ox_min, oy_min = min(xs), min(ys)
    start_x = cx - w // 2
    start_y = cy - h // 2
    color = COLORS[shape]
    for ox, oy in offsets:
        px = start_x + (ox - ox_min) * size
        py = start_y + (oy - oy_min) * size
        draw_block(surface, color, px, py, size)


def draw_sidebar(surface, fonts, score, lines, level, next_piece):
    title_font = fonts["title"]
    label_font = fonts["label"]
    value_font = fonts["value"]
    small_font = fonts["small"]

    title = title_font.render("TETRIS", True, TEXT_PRIMARY)
    title_rect = title.get_rect()
    title_rect.topleft = (SIDEBAR_X + (SIDEBAR_W - title_rect.width) // 2, MARGIN + 4)
    glow_surf = title_font.render("TETRIS", True, GLOW)
    surface.blit(glow_surf, (title_rect.x + 2, title_rect.y + 2))
    surface.blit(title, title_rect)
    sub = small_font.render("PYGAME EDITION", True, TEXT_ACCENT)
    sub_rect = sub.get_rect(center=(SIDEBAR_X + SIDEBAR_W // 2, title_rect.bottom + 8))
    surface.blit(sub, sub_rect)

    stats_y = MARGIN + 72
    stats_h = 150
    draw_panel(surface, SIDEBAR_X, stats_y, SIDEBAR_W, stats_h,
               title="STATS", title_font=label_font)

    score_label = small_font.render("SCORE", True, TEXT_DIM)
    surface.blit(score_label, (SIDEBAR_X + 16, stats_y + 42))
    score_value = value_font.render(f"{score:,}", True, TEXT_PRIMARY)
    surface.blit(score_value, (SIDEBAR_X + 16, stats_y + 58))

    lines_label = small_font.render("LINES", True, TEXT_DIM)
    surface.blit(lines_label, (SIDEBAR_X + 16, stats_y + 102))
    lines_value = label_font.render(f"{lines}", True, TEXT_PRIMARY)
    surface.blit(lines_value, (SIDEBAR_X + 16, stats_y + 118))

    level_label = small_font.render("LEVEL", True, TEXT_DIM)
    level_lbl_x = SIDEBAR_X + SIDEBAR_W - 16 - level_label.get_width()
    surface.blit(level_label, (level_lbl_x, stats_y + 102))
    level_value = label_font.render(f"{level}", True, TEXT_ACCENT)
    lv_x = SIDEBAR_X + SIDEBAR_W - 16 - level_value.get_width()
    surface.blit(level_value, (lv_x, stats_y + 118))

    next_y = stats_y + stats_h + 14
    next_h = 130
    draw_panel(surface, SIDEBAR_X, next_y, SIDEBAR_W, next_h,
               title="NEXT", title_font=label_font)
    draw_piece_preview(surface, next_piece["shape"],
                       SIDEBAR_X + SIDEBAR_W // 2,
                       next_y + next_h // 2 + 14,
                       size=22)

    ctrl_y = next_y + next_h + 14
    ctrl_h = HEIGHT - ctrl_y - MARGIN
    draw_panel(surface, SIDEBAR_X, ctrl_y, SIDEBAR_W, ctrl_h,
               title="CONTROLS", title_font=label_font)
    controls = [
        ("← →", "move"),
        ("↑", "rotate"),
        ("↓", "soft drop"),
        ("Space", "hard drop"),
        ("P", "pause"),
        ("Esc", "quit"),
    ]
    cy = ctrl_y + 42
    for key, action in controls:
        key_surf = small_font.render(key, True, TEXT_ACCENT)
        act_surf = small_font.render(action, True, TEXT_PRIMARY)
        surface.blit(key_surf, (SIDEBAR_X + 18, cy))
        surface.blit(act_surf, (SIDEBAR_X + 92, cy))
        cy += 22


def draw_grid_and_piece(surface, grid, piece, game_over, clearing_rows, clear_progress):
    for y in range(ROWS):
        for x in range(COLS):
            shape = grid[y][x]
            if shape is None:
                continue
            px = PLAYFIELD_X + x * CELL_SIZE
            py = PLAYFIELD_Y + y * CELL_SIZE
            if y in clearing_rows:
                pulse = abs((clear_progress * 2) - 1)
                color = tuple(int(FLASH[i] * (1 - pulse) + 255 * pulse) for i in range(3))
                draw_block(surface, color, px, py)
            else:
                draw_block(surface, COLORS[shape], px, py)

    if game_over or clearing_rows:
        return

    landing = ghost_landing_y(piece, grid)
    ghost_color = lighten(COLORS[piece["shape"]], 0)
    dy = landing - piece["y"]
    for x, y in cells_of(piece):
        gy = y + dy
        if gy >= 0:
            px = PLAYFIELD_X + x * CELL_SIZE
            py = PLAYFIELD_Y + gy * CELL_SIZE
            draw_ghost(surface, ghost_color, px, py)

    for x, y in cells_of(piece):
        if y >= 0:
            px = PLAYFIELD_X + x * CELL_SIZE
            py = PLAYFIELD_Y + y * CELL_SIZE
            draw_block(surface, COLORS[piece["shape"]], px, py)


def draw_overlay_text(surface, fonts, big, small_text=None):
    overlay = pygame.Surface((PLAYFIELD_W, PLAYFIELD_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (PLAYFIELD_X, PLAYFIELD_Y))
    big_surf = fonts["title"].render(big, True, TEXT_PRIMARY)
    big_rect = big_surf.get_rect(
        center=(PLAYFIELD_X + PLAYFIELD_W // 2,
                PLAYFIELD_Y + PLAYFIELD_H // 2 - (14 if small_text else 0))
    )
    glow_surf = fonts["title"].render(big, True, GLOW)
    surface.blit(glow_surf, (big_rect.x + 2, big_rect.y + 2))
    surface.blit(big_surf, big_rect)
    if small_text:
        sm = fonts["small"].render(small_text, True, TEXT_ACCENT)
        sm_rect = sm.get_rect(center=(PLAYFIELD_X + PLAYFIELD_W // 2,
                                      big_rect.bottom + 18))
        surface.blit(sm, sm_rect)


def load_fonts():
    candidates = ["menlo", "consolas", "couriernew", "monospace"]
    mono = None
    for name in candidates:
        path = pygame.font.match_font(name)
        if path:
            mono = path
            break
    return {
        "title": pygame.font.Font(mono, 34) if mono else pygame.font.SysFont(None, 38),
        "label": pygame.font.Font(mono, 18) if mono else pygame.font.SysFont(None, 22),
        "value": pygame.font.Font(mono, 24) if mono else pygame.font.SysFont(None, 28),
        "small": pygame.font.Font(mono, 14) if mono else pygame.font.SysFont(None, 18),
    }


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()
    fonts = load_fonts()

    bg_cache = pygame.Surface((WIDTH, HEIGHT))
    draw_background(bg_cache)

    def reset_state():
        return {
            "grid": [[None] * COLS for _ in range(ROWS)],
            "piece": new_piece(),
            "next_p": new_piece(),
            "score": 0,
            "lines_cleared": 0,
            "level": 1,
            "fall_delay": 500,
            "fall_timer": 0,
            "game_over": False,
            "paused": False,
            "clearing_rows": [],
            "clear_timer": 0,
        }

    s = reset_state()

    while True:
        dt = clock.tick(60)

        if not s["game_over"] and not s["paused"] and not s["clearing_rows"]:
            s["fall_timer"] += dt

        if s["clearing_rows"]:
            s["clear_timer"] += dt
            if s["clear_timer"] >= CLEAR_FLASH_MS:
                rows = s["clearing_rows"]
                s["grid"] = remove_rows(s["grid"], rows)
                cleared = len(rows)
                s["score"] += SCORE_PER_LINES.get(cleared, 0) * s["level"]
                s["lines_cleared"] += cleared
                new_level = s["lines_cleared"] // 10 + 1
                if new_level != s["level"]:
                    s["level"] = new_level
                    s["fall_delay"] = max(80, 500 - (s["level"] - 1) * 40)
                s["piece"] = s["next_p"]
                s["next_p"] = new_piece()
                s["clearing_rows"] = []
                s["clear_timer"] = 0
                if collides(s["piece"], s["grid"]):
                    s["game_over"] = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if s["game_over"]:
                    if event.key == pygame.K_RETURN:
                        s = reset_state()
                    continue
                if event.key == pygame.K_p:
                    s["paused"] = not s["paused"]
                    continue
                if s["paused"] or s["clearing_rows"]:
                    continue
                if event.key == pygame.K_LEFT:
                    s["piece"]["x"] -= 1
                    if collides(s["piece"], s["grid"]):
                        s["piece"]["x"] += 1
                elif event.key == pygame.K_RIGHT:
                    s["piece"]["x"] += 1
                    if collides(s["piece"], s["grid"]):
                        s["piece"]["x"] -= 1
                elif event.key == pygame.K_UP:
                    old = s["piece"]["rotation"]
                    s["piece"]["rotation"] = (old + 1) % len(SHAPES[s["piece"]["shape"]])
                    if collides(s["piece"], s["grid"]):
                        s["piece"]["rotation"] = old
                elif event.key == pygame.K_DOWN:
                    s["piece"]["y"] += 1
                    if collides(s["piece"], s["grid"]):
                        s["piece"]["y"] -= 1
                    else:
                        s["score"] += 1
                elif event.key == pygame.K_SPACE:
                    while not collides(s["piece"], s["grid"]):
                        s["piece"]["y"] += 1
                        s["score"] += 2
                    s["piece"]["y"] -= 1
                    s["score"] -= 2
                    s["fall_timer"] = s["fall_delay"]

        if (not s["game_over"] and not s["paused"] and not s["clearing_rows"]
                and s["fall_timer"] >= s["fall_delay"]):
            s["fall_timer"] = 0
            s["piece"]["y"] += 1
            if collides(s["piece"], s["grid"]):
                s["piece"]["y"] -= 1
                lock_piece(s["piece"], s["grid"])
                rows = full_rows(s["grid"])
                if rows:
                    s["clearing_rows"] = rows
                    s["clear_timer"] = 0
                else:
                    s["piece"] = s["next_p"]
                    s["next_p"] = new_piece()
                    if collides(s["piece"], s["grid"]):
                        s["game_over"] = True

        screen.blit(bg_cache, (0, 0))
        draw_playfield_frame(screen)
        clear_progress = (s["clear_timer"] / CLEAR_FLASH_MS) if s["clearing_rows"] else 0
        draw_grid_and_piece(screen, s["grid"], s["piece"], s["game_over"],
                            s["clearing_rows"], clear_progress)
        draw_sidebar(screen, fonts, s["score"], s["lines_cleared"],
                     s["level"], s["next_p"])

        if s["paused"] and not s["game_over"]:
            draw_overlay_text(screen, fonts, "PAUSED", "Press P to resume")
        if s["game_over"]:
            draw_overlay_text(screen, fonts, "GAME OVER", "Press Enter to restart")

        pygame.display.flip()


if __name__ == "__main__":
    main()
