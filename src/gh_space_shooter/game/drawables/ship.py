"""Player ship object."""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from ...constants import SHIP_POSITION_Y, SHIP_SPEED
from .drawable import Drawable

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext


class Ship(Drawable):
    """Represents the player's ship."""

    def __init__(self, game_state: "GameState"):
        """Initialize the ship at starting position."""
        self.x: float = 25  # Start middle of screen
        self.target_x = self.x
        self.shoot_cooldown = 0.0  # Seconds until ship can shoot again
        self.game_state = game_state

    def move_to(self, x: int):
        """
        Move ship to a new x position.

        Args:
            x: Target x position
        """
        self.target_x = x

    def is_moving(self) -> bool:
        """Check if ship is moving to a new position."""
        return self.x != self.target_x

    def can_shoot(self) -> bool:
        """Check if ship can shoot (cooldown has finished)."""
        return self.shoot_cooldown <= 0

    def animate(self, delta_time: float) -> None:
        """Update ship position, moving toward target at constant speed.

        Args:
            delta_time: Time elapsed since last frame in seconds.
        """
        delta_x = SHIP_SPEED * delta_time
        if self.x < self.target_x:
            self.x = min(self.x + delta_x, self.target_x)
        elif self.x > self.target_x:
            self.x = max(self.x - delta_x, self.target_x)

        # Decrement shoot cooldown (scaled by delta_time)
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= delta_time

    def draw(self, draw: ImageDraw.ImageDraw, context: "RenderContext") -> None:
         """Draw Frieren's Staff pixel art."""
        x, y = context.get_cell_position(self.x, SHIP_POSITION_Y)

        center_x = x + context.cell_size // 2
        height = context.cell_size

        # Palet warna tongkat Frieren
        OUTLINE = (48, 37, 29)
        GOLD_DARK = (117, 83, 43)
        GOLD = (190, 151, 78)
        GOLD_LIGHT = (235, 207, 139)

        WOOD_DARK = (62, 30, 34)
        WOOD = (112, 48, 52)
        WOOD_LIGHT = (155, 76, 76)

        RED_DARK = (91, 21, 34)
        RED = (174, 35, 54)
        RED_LIGHT = (239, 112, 123)

        # Menjaga skala minimal 0.85 agar detail pixel art tidak hilang karena cell_size kecil
        scale = max(height / 16, 0.85)
        cx = int(center_x)
        # Naikkan posisi atas agar seluruh batang tongkat muat di dalam layar bawah
        top = int(y - (height * 1.1))

        def pos(px: float, py: float) -> tuple[int, int]:
            return (
                round(cx + px * scale),
                round(top + py * scale),
            )

        def pixel_rect(x1: float, y1: float, x2: float, y2: float, color: tuple[int, int, int]) -> None:
            p1 = pos(x1, y1)
            p2 = pos(x2, y2)
            draw.rectangle(
                [min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])],
                fill=color,
            )

        def pixel_polygon(points: list[tuple[float, float]], color: tuple[int, int, int]) -> None:
            draw.polygon(
                [pos(px, py) for px, py in points],
                fill=color,
            )

        # 1. GAGANG TONGKAT
        pixel_rect(-2, 13, 2, 31, OUTLINE)
        pixel_rect(-1, 14, 1, 30, WOOD)
        pixel_rect(-1, 15, -1, 28, WOOD_LIGHT)
        pixel_rect(1, 15, 1, 29, WOOD_DARK)

        # Ujung bawah gagang
        pixel_rect(-2, 29, 2, 31, OUTLINE)
        pixel_rect(-1, 29, 1, 30, GOLD)
        pixel_rect(0, 29, 1, 30, GOLD_LIGHT)

        # 2. KEPALA ORNAMEN EMAS
        pixel_polygon(
            [
                (-4, 0), (2, 0), (5, 2), (7, 5),
                (7, 9), (5, 12), (2, 14), (-4, 14),
                (-7, 12), (-8, 9), (-8, 5), (-6, 2),
            ],
            OUTLINE,
        )
        pixel_polygon(
            [
                (-4, 1), (2, 1), (4, 3), (6, 5),
                (6, 9), (4, 11), (2, 13), (-4, 13),
                (-6, 11), (-7, 9), (-7, 5), (-5, 3),
            ],
            GOLD_DARK,
        )
        pixel_polygon(
            [
                (-3, 2), (2, 2), (4, 4), (5, 6),
                (5, 9), (3, 11), (1, 12), (-3, 12),
                (-5, 10), (-6, 8), (-6, 6), (-4, 4),
            ],
            GOLD,
        )

        # Kilauan emas di sisi ornamen
        pixel_rect(-8, 3, -6, 4, GOLD_LIGHT)
        pixel_rect(-9, 4, -8, 6, GOLD_DARK)
        pixel_rect(6, 2, 7, 4, GOLD_LIGHT)
        pixel_rect(7, 8, 8, 10, GOLD)

        # 3. KRISTAL MERAH
        pixel_polygon(
            [
                (-2, 4), (2, 4), (4, 6), (4, 9),
                (2, 11), (-2, 11), (-4, 9), (-4, 6),
            ],
            OUTLINE,
        )
        pixel_polygon(
            [
                (-2, 5), (1, 5), (3, 6), (3, 9),
                (1, 10), (-2, 10), (-3, 8), (-3, 6),
            ],
            RED,
        )

        # Bayangan dan pantulan kristal
        pixel_rect(-2, 6, -1, 7, RED_DARK)
        pixel_rect(-1, 5, 1, 5, RED_LIGHT)
        pixel_rect(1, 8, 2, 9, RED_DARK)

        # 4. PENGHUBUNG KEPALA DAN GAGANG
        pixel_rect(-3, 12, 3, 14, OUTLINE)
        pixel_rect(-2, 12, 2, 13, GOLD)
        pixel_rect(-1, 13, 1, 14, GOLD_LIGHT)
