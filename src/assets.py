"""SVG vector artwork, solvable Level 1 maze layout, quiz content, and WAV sounds
for 'Hành Trình Về Phong Châu — Nước Văn Lang' (Scratch 3.0).
"""

from __future__ import annotations

from collections import deque
import math
from xml.sax.saxutils import escape as xml_escape

from sb3_builder import synth_melody_wav

FONT = "Sans Serif, Arial, Helvetica, sans-serif"

# ---------------------------------------------------------------------------
# Level 1 Maze Geometry (8x6 grid inside 480x360 stage)
# ---------------------------------------------------------------------------
MAZE_COLS = 8
MAZE_ROWS = 6
MAZE_CELL_W = 56
MAZE_CELL_H = 52
MAZE_ORIGIN_X = 16   # SVG x left edge (16 + 8*56 = 464, symmetric 16px margin)
MAZE_ORIGIN_Y = 40   # SVG y top edge (40 + 6*52 = 352, leaves 40px top banner)
MAZE_WALL_THICK = 10

MAZE_START_CELL = (0, 5)  # Bottom-left: Làng cổ
MAZE_GOAL_CELL = (7, 0)   # Top-right: Kinh đô Phong Châu (Vua Hùng)

# Hand-crafted spanning tree of open passages between adjacent cells ((c1,r1), (c2,r2))
# Designed with scenic winding paths and a few short mountain dead-ends.
MAZE_OPEN_EDGES: list[tuple[tuple[int, int], tuple[int, int]]] = [
    # Main winding trail from (0,5) toward Phong Châu (7,0)
    ((0, 5), (1, 5)),
    ((1, 5), (1, 4)),
    ((1, 4), (0, 4)),
    ((0, 4), (0, 3)),
    ((0, 3), (1, 3)),
    ((1, 3), (2, 3)),
    ((2, 3), (2, 4)),
    ((2, 4), (3, 4)),
    ((3, 4), (3, 5)),
    ((3, 5), (4, 5)),
    ((4, 5), (4, 4)),
    ((4, 4), (4, 3)),
    ((4, 3), (3, 3)),
    ((3, 3), (3, 2)),
    ((3, 2), (2, 2)),
    ((2, 2), (1, 2)),
    ((1, 2), (1, 1)),
    ((1, 1), (2, 1)),
    ((2, 1), (2, 0)),
    ((2, 0), (3, 0)),
    ((3, 0), (4, 0)),
    ((4, 0), (4, 1)),
    ((4, 1), (5, 1)),
    ((5, 1), (5, 2)),
    ((5, 2), (5, 3)),
    ((5, 3), (6, 3)),
    ((6, 3), (6, 2)),
    ((6, 2), (6, 1)),
    ((6, 1), (7, 1)),
    ((7, 1), (7, 0)),
    # Scenic side branches / dead-ends to make exploration fun
    ((0, 3), (0, 2)),
    ((0, 2), (0, 1)),
    ((0, 1), (0, 0)),
    ((0, 0), (1, 0)),
    ((2, 4), (2, 5)),
    ((4, 5), (5, 5)),
    ((5, 5), (5, 4)),
    ((5, 5), (6, 5)),
    ((6, 5), (7, 5)),
    ((7, 5), (7, 4)),
    ((7, 4), (6, 4)),
    ((6, 3), (7, 3)),
    ((7, 3), (7, 2)),
    ((3, 2), (4, 2)),
    ((3, 1), (3, 0)),
    ((5, 1), (5, 0)),
    ((5, 0), (6, 0)),
]


def cell_to_scratch_xy(col: int, row: int) -> tuple[int, int]:
    """Convert maze grid (col, row) center to Scratch stage (x, y)."""
    sx = MAZE_ORIGIN_X + col * MAZE_CELL_W + MAZE_CELL_W // 2
    sy = MAZE_ORIGIN_Y + row * MAZE_CELL_H + MAZE_CELL_H // 2
    return sx - 240, 180 - sy


def verify_maze_solvable() -> list[tuple[int, int]]:
    """Verify with BFS that MAZE_START_CELL reaches MAZE_GOAL_CELL cleanly."""
    adj: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for a, b in MAZE_OPEN_EDGES:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    q = deque([(MAZE_START_CELL, [MAZE_START_CELL])])
    visited = {MAZE_START_CELL}
    while q:
        curr, path = q.popleft()
        if curr == MAZE_GOAL_CELL:
            return path
        for nxt in adj.get(curr, []):
            if nxt not in visited:
                visited.add(nxt)
                q.append((nxt, path + [nxt]))
    raise RuntimeError("Maze is not solvable!")


# ---------------------------------------------------------------------------
# Level 3 Drag & Drop Coordinates (Scratch coords)
# ---------------------------------------------------------------------------
DROP_ZONES = {
    "nha_san": {"target": (-150, 14), "start": (140, -142), "label": "Khu đất cao"},
    "trong_dong": {"target": (-5, 36), "start": (-140, -142), "label": "Sân lễ hội"},
    "thuyen": {"target": (145, -24), "start": (0, -142), "label": "Bến sông"},
}

# ---------------------------------------------------------------------------
# Level 4 Historical Quiz Data (6 Questions — Lịch sử 6: Nước Văn Lang)
# ---------------------------------------------------------------------------
QUIZ_QUESTIONS = [
    {
        "q": "Kinh đô của nước Văn Lang được đặt ở đâu?",
        "a": "Cổ Loa (Hà Nội)",
        "b": "Phong Châu (Phú Thọ)",
        "c": "Hoa Lư (Ninh Bình)",
        "ans": "B",
        "explain": "Kinh đô nước Văn Lang đặt tại Phong Châu (tỉnh Phú Thọ ngày nay).",
    },
    {
        "q": "Đứng đầu nhà nước Văn Lang là ai?",
        "a": "Vua Hùng (Hùng Vương)",
        "b": "An Dương Vương",
        "c": "Ngô Quyền",
        "ans": "A",
        "explain": "Đứng đầu nhà nước Văn Lang là Vua Hùng, giúp việc có Lạc Hầu và Lạc Tướng.",
    },
    {
        "q": "Nghề sản xuất chính của cư dân Văn Lang là gì?",
        "a": "Đánh bắt cá biển xa bờ",
        "b": "Chế tạo tàu thuyền sắt",
        "c": "Trồng lúa nước",
        "ans": "C",
        "explain": "Cư dân Văn Lang sống chủ yếu bằng nghề trồng lúa nước ở ven các con sông lớn.",
    },
    {
        "q": "Hiện vật tiêu biểu nhất cho nghệ thuật đúc đồng Văn Lang?",
        "a": "Trống đồng Đông Sơn",
        "b": "Tiền giấy cổ",
        "c": "Gương thủy tinh",
        "ans": "A",
        "explain": "Trống đồng Đông Sơn là đỉnh cao luyện kim và biểu tượng văn hóa nước Văn Lang.",
    },
    {
        "q": "Để tránh ẩm ướt, lũ lụt và thú dữ, người Văn Lang ở nhà nào?",
        "a": "Nhà gạch nhiều tầng",
        "b": "Nhà sàn mái cong",
        "c": "Lều tuyết trên núi",
        "ans": "B",
        "explain": "Cư dân Văn Lang dựng nhà sàn bằng tre, gỗ, nứa trên khu đất cao.",
    },
    {
        "q": "Phương tiện đi lại phổ biến nhất của cư dân Văn Lang là gì?",
        "a": "Xe ngựa kéo",
        "b": "Khinh khí cầu",
        "c": "Thuyền độc mộc",
        "ans": "C",
        "explain": "Sống gần sông ngòi chằng chịt, người Văn Lang đi lại chủ yếu bằng thuyền.",
    },
]


# ---------------------------------------------------------------------------
# SVG Helper Snippets
# ---------------------------------------------------------------------------
def _sunburst_svg(cx: float, cy: float, r_in: float, r_out: float, rays: int = 12, color: str = "#FDE68A", opacity: float = 0.35) -> str:
    parts = [f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="{color}" opacity="{opacity}"/>']
    for i in range(rays):
        ang = 2 * math.pi * i / rays
        a1 = ang - 0.12
        a2 = ang + 0.12
        x1, y1 = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
        x2, y2 = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
        x3, y3 = cx + r_in * math.cos(a2), cy + r_in * math.sin(a2)
        parts.append(
            f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f}" '
            f'fill="{color}" opacity="{opacity}"/>'
        )
    return "\n".join(parts)


def _lac_bird_svg(x: float, y: float, scale: float = 1.0, color: str = "#FEF3C7", flip: bool = False) -> str:
    sx = -scale if flip else scale
    return (
        f'<g transform="translate({x},{y}) scale({sx},{scale})">'
        f'<path d="M-18,2 Q-6,-6 4,-2 L18,-6 L9,1 Q14,4 18,6 L6,4 Q-4,8 -14,6 L-20,9 L-16,3 Z" fill="{color}"/>'
        f'<path d="M-2,-2 Q-8,-14 -16,-12 Q-6,-8 -4,-1 Z" fill="{color}"/>'
        f'<path d="M2,-1 Q6,-12 12,-14 Q6,-6 4,0 Z" fill="{color}"/>'
        f"</g>"
    )


def _top_banner_svg(title: str, subtitle: str = "", fill: str = "#7C2D12", accent: str = "#F59E0B") -> str:
    t = xml_escape(title)
    s = xml_escape(subtitle)
    if s:
        return (
            f'<rect x="0" y="0" width="480" height="36" fill="{fill}"/>'
            f'<rect x="0" y="34" width="480" height="3" fill="{accent}"/>'
            f'<text x="240" y="15" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="bold" fill="#FEF3C7">{t}</text>'
            f'<text x="240" y="29" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="#FDE68A">{s}</text>'
        )
    return (
        f'<rect x="0" y="0" width="480" height="36" fill="{fill}"/>'
        f'<rect x="0" y="34" width="480" height="3" fill="{accent}"/>'
        f'<text x="240" y="23" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="bold" fill="#FEF3C7">{t}</text>'
    )


# ---------------------------------------------------------------------------
# Stage Backdrops (480 x 360)
# ---------------------------------------------------------------------------
def svg_backdrop_title() -> str:
    sun = _sunburst_svg(240, 115, 42, 84, rays=14, color="#FDE68A", opacity=0.35)
    birds = (
        _lac_bird_svg(85, 72, 0.9, "#FEF3C7")
        + _lac_bird_svg(395, 78, 0.85, "#FEF3C7", flip=True)
        + _lac_bird_svg(140, 48, 0.6, "#FDE68A")
        + _lac_bird_svg(345, 50, 0.6, "#FDE68A", flip=True)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#9A3412"/>
      <stop offset="48%" stop-color="#D97706"/>
      <stop offset="100%" stop-color="#FDE68A"/>
    </linearGradient>
    <linearGradient id="mt1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#166534"/>
      <stop offset="100%" stop-color="#14532D"/>
    </linearGradient>
    <linearGradient id="mt2" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#15803D"/>
      <stop offset="100%" stop-color="#166534"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#sky)"/>
  {sun}
  <circle cx="240" cy="115" r="34" fill="#FEF3C7" opacity="0.5"/>
  {birds}
  <!-- Distant Phu Tho mountains -->
  <path d="M0,260 L65,175 L140,225 L220,165 L305,220 L385,170 L480,245 L480,360 L0,360 Z" fill="url(#mt1)" opacity="0.85"/>
  <path d="M0,285 Q80,225 165,260 Q250,215 340,255 Q415,225 480,275 L480,360 L0,360 Z" fill="url(#mt2)"/>
  <!-- Golden river winding -->
  <path d="M180,360 Q215,315 245,295 Q275,275 255,250 Q285,270 290,295 Q270,325 265,360 Z" fill="#38BDF8" opacity="0.75"/>
  <!-- Title Plaque -->
  <rect x="38" y="34" width="404" height="106" rx="16" fill="#7C2D12" fill-opacity="0.90" stroke="#F59E0B" stroke-width="3"/>
  <rect x="44" y="40" width="392" height="94" rx="12" fill="none" stroke="#FDE68A" stroke-width="1" stroke-dasharray="6,4"/>
  <text x="240" y="72" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="bold" fill="#FEF3C7">HÀNH TRÌNH VỀ PHONG CHÂU</text>
  <text x="240" y="96" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="bold" fill="#FDE68A">Khám Phá Nước Văn Lang — Thời Đại Hùng Vương</text>
  <text x="240" y="118" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#FDBA74">Trò chơi Lịch sử 4 Màn chơi trên Scratch 3.0</text>
  <!-- 4 Level Preview Badges -->
  <g font-family="{FONT}" font-size="10" font-weight="bold" text-anchor="middle">
    <rect x="24" y="156" width="102" height="44" rx="8" fill="#14532D" stroke="#86EFAC" stroke-width="1.5"/>
    <text x="75" y="174" fill="#BBF7D0">MÀN 1</text>
    <text x="75" y="190" fill="#FFFFFF">Mê Cung Núi</text>

    <rect x="134" y="156" width="102" height="44" rx="8" fill="#854D0E" stroke="#FDE047" stroke-width="1.5"/>
    <text x="185" y="174" fill="#FEF08A">MÀN 2</text>
    <text x="185" y="190" fill="#FFFFFF">Hứng Lúa Nước</text>

    <rect x="244" y="156" width="102" height="44" rx="8" fill="#075985" stroke="#7DD3FC" stroke-width="1.5"/>
    <text x="295" y="174" fill="#BAE6FD">MÀN 3</text>
    <text x="295" y="190" fill="#FFFFFF">Dựng Làng Cổ</text>

    <rect x="354" y="156" width="102" height="44" rx="8" fill="#991B1B" stroke="#FCA5A5" stroke-width="1.5"/>
    <text x="405" y="174" fill="#FECACA">MÀN 4</text>
    <text x="405" y="190" fill="#FFFFFF">Đố Vui Lịch Sử</text>
  </g>
  <!-- Footer instruction -->
  <rect x="85" y="324" width="310" height="24" rx="12" fill="#451A03" fill-opacity="0.8"/>
  <text x="240" y="340" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#FEF3C7">Nhấn nút BẮT ĐẦU ở trên để lên đường gặp Vua Hùng!</text>
</svg>'''


def svg_backdrop_level1() -> str:
    # Start & Goal cell highlights in SVG coordinates
    start_cx = MAZE_ORIGIN_X + MAZE_START_CELL[0] * MAZE_CELL_W + MAZE_CELL_W // 2
    start_cy = MAZE_ORIGIN_Y + MAZE_START_CELL[1] * MAZE_CELL_H + MAZE_CELL_H // 2
    goal_cx = MAZE_ORIGIN_X + MAZE_GOAL_CELL[0] * MAZE_CELL_W + MAZE_CELL_W // 2
    goal_cy = MAZE_ORIGIN_Y + MAZE_GOAL_CELL[1] * MAZE_CELL_H + MAZE_CELL_H // 2
    banner = _top_banner_svg(
        "MÀN 1: HÀNH TRÌNH VỀ PHONG CHÂU (MÊ CUNG RỪNG NÚI)",
        "Dùng phím mũi tên (← ↑ ↓ →) hoặc W A S D vượt rừng núi gặp Vua Hùng!",
        fill="#14532D",
        accent="#86EFAC",
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="ground" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ECFCCB"/>
      <stop offset="50%" stop-color="#FEF9C3"/>
      <stop offset="100%" stop-color="#DCFCE7"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#ground)"/>
  <!-- Subtle dirt trail texture dots -->
  <g fill="#D9F99D" opacity="0.6">
    <circle cx="90" cy="110" r="14"/><circle cx="210" cy="170" r="18"/>
    <circle cx="340" cy="250" r="16"/><circle cx="150" cy="290" r="15"/>
    <circle cx="390" cy="160" r="14"/>
  </g>
  <!-- Start Zone highlight -->
  <rect x="{start_cx - 21}" y="{start_cy - 19}" width="42" height="38" rx="8" fill="#BBF7D0" stroke="#16A34A" stroke-width="1.5" stroke-dasharray="4,2"/>
  <text x="{start_cx}" y="{start_cy + 16}" text-anchor="middle" font-family="{FONT}" font-size="7.5" font-weight="bold" fill="#14532D">XUẤT PHÁT</text>
  <!-- Goal Zone: Kinh Do Phong Chau glow -->
  <rect x="{goal_cx - 22}" y="{goal_cy - 20}" width="44" height="40" rx="8" fill="#FEF08A" stroke="#D97706" stroke-width="2"/>
  <text x="{goal_cx}" y="{goal_cy + 18}" text-anchor="middle" font-family="{FONT}" font-size="7" font-weight="bold" fill="#9A3412">PHONG CHÂU</text>
  {banner}
</svg>'''


def svg_maze_walls() -> str:
    """Generate the exact collision sprite SVG for Level 1 maze walls.

    Walls are drawn strictly along grid boundaries with thickness MAZE_WALL_THICK (10px),
    guaranteeing every open corridor has 46x42px clear passage for our 24x24px hero.
    """
    open_set = set()
    for a, b in MAZE_OPEN_EDGES:
        open_set.add((a, b))
        open_set.add((b, a))

    t = MAZE_WALL_THICK
    half = t // 2
    ox, oy = MAZE_ORIGIN_X, MAZE_ORIGIN_Y
    cw, ch = MAZE_CELL_W, MAZE_CELL_H
    w_tot = MAZE_COLS * cw
    h_tot = MAZE_ROWS * ch

    rects: list[str] = []
    decor: list[str] = []

    # Outer border walls (4 sides)
    border_segments = [
        (ox - half, oy - half, w_tot + t, t),          # Top
        (ox - half, oy + h_tot - half, w_tot + t, t),  # Bottom
        (ox - half, oy - half, t, h_tot + t),          # Left
        (ox + w_tot - half, oy - half, t, h_tot + t),  # Right
    ]
    for rx, ry, rw, rh in border_segments:
        rects.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="4" fill="#166534"/>')
        rects.append(f'<rect x="{rx + 2}" y="{ry + 2}" width="{rw - 4}" height="{rh - 4}" rx="2" fill="#15803D"/>')

    # Internal vertical walls between (c, r) and (c+1, r)
    for r in range(MAZE_ROWS):
        for c in range(MAZE_COLS - 1):
            if ((c, r), (c + 1, r)) not in open_set:
                wx = ox + (c + 1) * cw - half
                wy = oy + r * ch - half
                rects.append(f'<rect x="{wx}" y="{wy}" width="{t}" height="{ch + t}" rx="4" fill="#14532D"/>')
                rects.append(f'<rect x="{wx + 2}" y="{wy + 2}" width="{t - 4}" height="{ch + t - 4}" rx="2" fill="#22C55E" opacity="0.45"/>')
                # Tiny pine/mountain dot strictly inside wall thickness
                decor.append(f'<circle cx="{wx + half}" cy="{wy + ch // 2 + half}" r="3" fill="#052E16"/>')

    # Internal horizontal walls between (c, r) and (c, r+1)
    for r in range(MAZE_ROWS - 1):
        for c in range(MAZE_COLS):
            if ((c, r), (c, r + 1)) not in open_set:
                wx = ox + c * cw - half
                wy = oy + (r + 1) * ch - half
                rects.append(f'<rect x="{wx}" y="{wy}" width="{cw + t}" height="{t}" rx="4" fill="#14532D"/>')
                rects.append(f'<rect x="{wx + 2}" y="{wy + 2}" width="{cw + t - 4}" height="{t - 4}" rx="2" fill="#22C55E" opacity="0.45"/>')
                decor.append(f'<circle cx="{wx + cw // 2 + half}" cy="{wy + half}" r="3" fill="#052E16"/>')

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">\n'
        + "\n".join(rects)
        + "\n"
        + "\n".join(decor)
        + "\n</svg>"
    )


def svg_backdrop_level2() -> str:
    banner = _top_banner_svg(
        "MÀN 2: NGHỀ TRỒNG LÚA NƯỚC CƯ DÂN VĂN LANG",
        "Dùng phím ← → (hoặc A / D) hứng 12 Lúa & Nông cụ — Tránh Đá lăn!",
        fill="#854D0E",
        accent="#FACC15",
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="60%" stop-color="#BAE6FD"/>
      <stop offset="100%" stop-color="#FEF9C3"/>
    </linearGradient>
    <linearGradient id="field" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#84CC16"/>
      <stop offset="55%" stop-color="#65A30D"/>
      <stop offset="100%" stop-color="#4D7C0F"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#sky2)"/>
  <!-- Warm sun & clouds -->
  <circle cx="420" cy="78" r="24" fill="#FDE047" opacity="0.9"/>
  <g fill="#FFFFFF" opacity="0.85">
    <ellipse cx="90" cy="78" rx="34" ry="12"/><ellipse cx="110" cy="72" rx="22" ry="10"/>
    <ellipse cx="290" cy="88" rx="30" ry="10"/><ellipse cx="308" cy="83" rx="18" ry="8"/>
  </g>
  <!-- Distant hills -->
  <path d="M0,235 Q90,175 190,215 Q300,165 400,205 Q445,190 480,210 L480,360 L0,360 Z" fill="#15803D" opacity="0.65"/>
  <!-- Terraced rice paddies -->
  <path d="M0,250 Q120,235 240,248 Q360,235 480,248 L480,360 L0,360 Z" fill="url(#field)"/>
  <!-- Irrigation water channels (thuy loi) -->
  <path d="M0,285 Q140,272 240,284 Q340,296 480,280 L480,295 Q340,310 240,298 Q140,286 0,298 Z" fill="#38BDF8" opacity="0.65"/>
  <!-- Golden rice border along bottom -->
  <rect x="0" y="325" width="480" height="35" fill="#A16207"/>
  <rect x="0" y="322" width="480" height="5" fill="#EAB308"/>
  <!-- Small rice stalks decorative tufts -->
  <g stroke="#FACC15" stroke-width="2" fill="none">
    <path d="M25,325 Q22,308 16,302"/><path d="M28,325 Q30,308 36,303"/>
    <path d="M445,325 Q442,308 436,302"/><path d="M448,325 Q450,308 456,303"/>
  </g>
  {banner}
</svg>'''


def svg_backdrop_level3() -> str:
    banner = _top_banner_svg(
        "MÀN 3: DỰNG LÀNG VĂN LANG (GAME KÉO THẢ)",
        "Kéo thả Nhà Sàn, Thuyền Độc Mộc và Trống Đồng vào đúng vị trí!",
        fill="#075985",
        accent="#38BDF8",
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="sky3" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7DD3FC"/>
      <stop offset="100%" stop-color="#FEF3C7"/>
    </linearGradient>
    <linearGradient id="river3" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0284C7"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#sky3)"/>
  <!-- Background hills -->
  <path d="M0,155 Q75,95 160,130 Q260,85 360,125 Q425,100 480,135 L480,285 L0,285 Z" fill="#86EFAC"/>
  <!-- Elevated Hill on Left (Khu dat cao for Nha San) -->
  <path d="M0,145 Q90,115 178,155 L178,285 L0,285 Z" fill="#4ADE80"/>
  <path d="M0,165 Q95,140 165,175 L165,285 L0,285 Z" fill="#22C55E"/>
  <!-- Central Village Plaza (San le hoi for Trong Dong) -->
  <ellipse cx="235" cy="145" rx="95" ry="42" fill="#FDE68A" stroke="#D97706" stroke-width="2"/>
  <ellipse cx="235" cy="145" rx="78" ry="30" fill="#FEF3C7"/>
  <!-- Red River on Right (Ben song for Thuyen) -->
  <path d="M315,130 Q395,120 480,145 L480,285 L285,285 Q315,215 315,130 Z" fill="url(#river3)"/>
  <!-- Water ripples -->
  <g stroke="#BAE6FD" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.8">
    <path d="M340,185 Q360,180 380,185"/><path d="M395,215 Q415,210 435,215"/>
    <path d="M335,245 Q360,240 385,245"/>
  </g>
  <!-- Decorative bamboo trees on left hill -->
  <g>
    <rect x="18" y="130" width="4" height="28" fill="#713F12"/>
    <circle cx="20" cy="126" r="11" fill="#15803D"/>
    <rect x="158" y="218" width="4" height="24" fill="#713F12"/>
    <circle cx="160" cy="214" r="10" fill="#166534"/>
  </g>
  <!-- Bottom Wooden Tray for Draggable Items -->
  <rect x="0" y="266" width="480" height="94" fill="#78350F"/>
  <rect x="0" y="266" width="480" height="3" fill="#F59E0B"/>
  <rect x="64" y="271" width="352" height="16" rx="8" fill="#451A03"/>
  <text x="240" y="282" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="bold" fill="#FEF3C7">KHAY VẬT PHẨM — Kéo thả từng biểu tượng vào đúng vùng bản đồ</text>
  <rect x="22" y="290" width="436" height="65" rx="10" fill="#92400E" stroke="#FCD34D" stroke-width="1.5"/>
  {banner}
</svg>'''


def svg_backdrop_level4() -> str:
    sun = _sunburst_svg(240, 185, 65, 130, rays=16, color="#F59E0B", opacity=0.14)
    banner = _top_banner_svg(
        "MÀN 4: ĐỐ VUI LỊCH SỬ NƯỚC VĂN LANG",
        "Trả lời 6 câu hỏi lịch sử cùng Vua Hùng để nhận phần thưởng!",
        fill="#7F1D1D",
        accent="#FBBF24",
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="hall" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFBEB"/>
      <stop offset="100%" stop-color="#FDE68A"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#hall)"/>
  {sun}
  <!-- Royal Lacquer Pillars -->
  <rect x="0" y="36" width="18" height="324" fill="#991B1B"/>
  <rect x="18" y="36" width="4" height="324" fill="#F59E0B"/>
  <rect x="462" y="36" width="18" height="324" fill="#991B1B"/>
  <rect x="458" y="36" width="4" height="324" fill="#F59E0B"/>
  <!-- Bottom decorative border -->
  <rect x="0" y="346" width="480" height="14" fill="#78350F"/>
  <rect x="0" y="344" width="480" height="3" fill="#F59E0B"/>
  {banner}
</svg>'''


def svg_backdrop_victory() -> str:
    sun = _sunburst_svg(240, 155, 55, 165, rays=16, color="#FDE047", opacity=0.30)
    birds = (
        _lac_bird_svg(70, 82, 0.9, "#FEF3C7")
        + _lac_bird_svg(410, 82, 0.9, "#FEF3C7", flip=True)
        + _lac_bird_svg(120, 52, 0.6, "#FDE68A")
        + _lac_bird_svg(360, 52, 0.6, "#FDE68A", flip=True)
    )
    stars = ""
    for sx, sy, r in [(55, 130, 6), (425, 130, 6), (85, 220, 5), (395, 220, 5), (150, 75, 4), (330, 75, 4)]:
        stars += f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#FEF08A" opacity="0.85"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">
  <defs>
    <linearGradient id="vic" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#991B1B"/>
      <stop offset="55%" stop-color="#B45309"/>
      <stop offset="100%" stop-color="#78350F"/>
    </linearGradient>
  </defs>
  <rect width="480" height="360" fill="url(#vic)"/>
  {sun}
  {birds}
  {stars}
  <rect x="28" y="18" width="424" height="58" rx="14" fill="#451A03" fill-opacity="0.85" stroke="#FBBF24" stroke-width="2.5"/>
  <text x="240" y="43" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="bold" fill="#FEF08A">CHÚC MỪNG HOÀN THÀNH HÀNH TRÌNH!</text>
  <text x="240" y="63" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#FDE68A">Con đã khám phá trọn vẹn lịch sử Nước Văn Lang — Thời đại Hùng Vương</text>
</svg>'''


# ---------------------------------------------------------------------------
# Character & Gameplay Sprites
# ---------------------------------------------------------------------------
def svg_hero_maze() -> str:
    """24x24 compact Lac Viet explorer for smooth maze navigation."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
  <!-- Feather on headband -->
  <path d="M12,1 Q16,2 15,6 Q13,5 12,5 Z" fill="#F59E0B"/>
  <!-- Head -->
  <circle cx="12" cy="8" r="5" fill="#FDBA74" stroke="#7C2D12" stroke-width="1"/>
  <!-- Red headband -->
  <rect x="7" y="4.5" width="10" height="2.2" rx="1" fill="#DC2626"/>
  <!-- Eyes -->
  <circle cx="10.2" cy="8.2" r="0.9" fill="#1E293B"/>
  <circle cx="13.8" cy="8.2" r="0.9" fill="#1E293B"/>
  <!-- Smile -->
  <path d="M10.5,10.2 Q12,11.5 13.5,10.2" stroke="#7C2D12" stroke-width="0.9" fill="none"/>
  <!-- Tunic body -->
  <path d="M7,13 L17,13 L18.5,20.5 L5.5,20.5 Z" fill="#B45309" stroke="#78350F" stroke-width="1"/>
  <rect x="7.5" y="16" width="9" height="2" fill="#F59E0B"/>
  <!-- Feet -->
  <rect x="8" y="20.5" width="3" height="2.5" rx="1" fill="#7C2D12"/>
  <rect x="13" y="20.5" width="3" height="2.5" rx="1" fill="#7C2D12"/>
</svg>'''


def svg_farmer_basket() -> str:
    """76x58 Lac Viet farmer holding a wide woven bamboo basket for Level 2."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="76" height="58" viewBox="0 0 76 58">
  <!-- Farmer head peeking behind basket -->
  <circle cx="38" cy="14" r="10" fill="#FDBA74" stroke="#7C2D12" stroke-width="1.5"/>
  <!-- Conical bamboo hat (non la co) -->
  <polygon points="38,1 18,12 58,12" fill="#EAB308" stroke="#854D0E" stroke-width="1.5"/>
  <!-- Eyes & smile -->
  <circle cx="34.5" cy="14.5" r="1.4" fill="#1E293B"/>
  <circle cx="41.5" cy="14.5" r="1.4" fill="#1E293B"/>
  <path d="M35,18.5 Q38,21 41,18.5" stroke="#7C2D12" stroke-width="1.2" fill="none"/>
  <!-- Arms -->
  <path d="M14,28 L26,24 L50,24 L62,28" stroke="#B45309" stroke-width="6" stroke-linecap="round" fill="none"/>
  <!-- Wide Woven Bamboo Basket (Thung tre) -->
  <path d="M6,26 L70,26 L62,54 L14,54 Z" fill="#D97706" stroke="#78350F" stroke-width="2"/>
  <ellipse cx="38" cy="26" rx="32" ry="6" fill="#92400E" stroke="#78350F" stroke-width="1.5"/>
  <!-- Woven pattern lines -->
  <line x1="12" y1="36" x2="64" y2="36" stroke="#FDE68A" stroke-width="1.5"/>
  <line x1="14" y1="45" x2="62" y2="45" stroke="#FDE68A" stroke-width="1.5"/>
  <line x1="24" y1="28" x2="27" y2="53" stroke="#92400E" stroke-width="1.5"/>
  <line x1="38" y1="28" x2="38" y2="53" stroke="#92400E" stroke-width="1.5"/>
  <line x1="52" y1="28" x2="49" y2="53" stroke="#92400E" stroke-width="1.5"/>
</svg>'''


def svg_vua_hung(large: bool = False) -> str:
    w, h = (84, 104) if large else (34, 40)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 84 104">
  <!-- Golden Halo -->
  <circle cx="42" cy="40" r="34" fill="#FEF08A" opacity="0.35"/>
  <!-- Feather Crown (Mu long chim Lac) -->
  <path d="M42,3 L34,20 L50,20 Z" fill="#F59E0B" stroke="#92400E" stroke-width="1.5"/>
  <path d="M26,9 L33,22 L40,18 Z" fill="#FBBF24" stroke="#92400E" stroke-width="1.2"/>
  <path d="M58,9 L51,22 L44,18 Z" fill="#FBBF24" stroke="#92400E" stroke-width="1.2"/>
  <rect x="24" y="18" width="36" height="8" rx="3" fill="#B45309" stroke="#FDE047" stroke-width="2"/>
  <circle cx="42" cy="22" r="3" fill="#DC2626"/>
  <!-- Face -->
  <circle cx="42" cy="38" r="15" fill="#FDBA74" stroke="#7C2D12" stroke-width="1.5"/>
  <!-- Kindly Eyes -->
  <circle cx="36" cy="36" r="2" fill="#1E293B"/>
  <circle cx="48" cy="36" r="2" fill="#1E293B"/>
  <!-- Royal Beard -->
  <path d="M31,44 Q42,56 53,44 Q48,59 42,61 Q36,59 31,44 Z" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <path d="M37,44 Q42,47 47,44" stroke="#7C2D12" stroke-width="1.5" fill="none"/>
  <!-- Royal Crimson & Gold Robe -->
  <path d="M22,54 L62,54 L70,96 L14,96 Z" fill="#B91C1C" stroke="#7F1D1D" stroke-width="2"/>
  <!-- Golden Collar & Sash -->
  <path d="M30,54 L42,72 L54,54 Z" fill="#F59E0B"/>
  <rect x="20" y="74" width="44" height="7" rx="2" fill="#FBBF24" stroke="#92400E" stroke-width="1"/>
  <circle cx="42" cy="77.5" r="4" fill="#DC2626" stroke="#FEF08A" stroke-width="1.2"/>
  <!-- Royal Scepter / Bronze emblem -->
  <circle cx="67" cy="68" r="7" fill="#F59E0B" stroke="#78350F" stroke-width="1.5"/>
  <circle cx="67" cy="68" r="3" fill="#FEF08A"/>
</svg>'''


def svg_item_rice() -> str:
    """44x44 Golden rice sheaf (Bông lúa chín)."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">
  <circle cx="22" cy="22" r="20" fill="#FEF9C3" opacity="0.55"/>
  <!-- Stalks -->
  <path d="M22,40 Q21,24 14,10" stroke="#A16207" stroke-width="2.2" fill="none"/>
  <path d="M22,40 Q22,22 22,7" stroke="#A16207" stroke-width="2.4" fill="none"/>
  <path d="M22,40 Q23,24 30,10" stroke="#A16207" stroke-width="2.2" fill="none"/>
  <!-- Golden rice grains -->
  <g fill="#FACC15" stroke="#B45309" stroke-width="0.8">
    <ellipse cx="14" cy="11" rx="3.2" ry="5" transform="rotate(-25 14 11)"/>
    <ellipse cx="17" cy="17" rx="3" ry="4.5" transform="rotate(-20 17 17)"/>
    <ellipse cx="22" cy="8" rx="3.2" ry="5"/>
    <ellipse cx="22" cy="15" rx="3.2" ry="4.8"/>
    <ellipse cx="30" cy="11" rx="3.2" ry="5" transform="rotate(25 30 11)"/>
    <ellipse cx="27" cy="17" rx="3" ry="4.5" transform="rotate(20 27 17)"/>
  </g>
  <!-- Red tie ribbon -->
  <rect x="17" y="29" width="10" height="4" rx="1.5" fill="#DC2626"/>
</svg>'''


def svg_item_plow() -> str:
    """44x44 Bronze plowshare (Lưỡi cày đồng Văn Lang)."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">
  <circle cx="22" cy="22" r="20" fill="#DBEAFE" opacity="0.55"/>
  <!-- Wooden handle -->
  <path d="M12,10 L26,26" stroke="#78350F" stroke-width="5" stroke-linecap="round"/>
  <!-- Iconic heart-shaped Dong Son bronze plowshare -->
  <path d="M15,24 Q26,16 36,24 Q33,37 22,40 Q13,34 15,24 Z" fill="#D97706" stroke="#78350F" stroke-width="1.8"/>
  <path d="M20,27 L31,26 L23,36 Z" fill="#FDE68A" opacity="0.65"/>
</svg>'''


def svg_item_axe() -> str:
    """44x44 Dong Son Bronze Axe (Rìu đồng)."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">
  <circle cx="22" cy="22" r="20" fill="#DCFCE7" opacity="0.55"/>
  <!-- Bamboo shaft -->
  <line x1="12" y1="38" x2="30" y2="10" stroke="#854D0E" stroke-width="4.5" stroke-linecap="round"/>
  <!-- Flared bronze blade -->
  <path d="M22,12 L34,8 Q40,18 34,27 L20,21 Z" fill="#B45309" stroke="#451A03" stroke-width="1.6"/>
  <path d="M33,10 Q38,18 33,25" stroke="#FEF08A" stroke-width="2" fill="none"/>
</svg>'''


def svg_item_rock() -> str:
    """42x42 Rolling rock obstacle (Đá lăn)."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="42" height="42" viewBox="0 0 42 42">
  <polygon points="10,8 28,5 37,16 34,33 17,37 6,28 5,15" fill="#475569" stroke="#1E293B" stroke-width="2"/>
  <polygon points="13,12 25,9 32,17 24,23 12,21" fill="#64748B"/>
  <!-- Warning X mark -->
  <line x1="16" y1="16" x2="26" y2="26" stroke="#EF4444" stroke-width="3" stroke-linecap="round"/>
  <line x1="26" y1="16" x2="16" y2="26" stroke="#EF4444" stroke-width="3" stroke-linecap="round"/>
</svg>'''


def svg_drop_zone(title: str, subtitle: str, completed: bool = False) -> str:
    """112x68 Drop target marker for Level 3."""
    t = xml_escape(title)
    s = xml_escape(subtitle)
    bg = "#BBF7D0" if completed else "#FFFBEB"
    border = "#15803D" if completed else "#D97706"
    dash = "" if completed else 'stroke-dasharray="6,4"'
    badge = (
        '<circle cx="96" cy="14" r="9" fill="#16A34A"/>'
        '<path d="M91,14 L94.5,17.5 L101,11" stroke="#FFFFFF" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
        if completed
        else ""
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="112" height="68" viewBox="0 0 112 68">
  <rect x="3" y="3" width="106" height="62" rx="12" fill="{bg}" fill-opacity="0.82" stroke="{border}" stroke-width="2.5" {dash}/>
  <text x="56" y="29" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="bold" fill="#78350F">{t}</text>
  <text x="56" y="45" text-anchor="middle" font-family="{FONT}" font-size="8.5" fill="#92400E">{s}</text>
  {badge}
</svg>'''


def svg_nha_san() -> str:
    """90x70 Van Lang curved-roof stilt house (Nhà sàn mái cong)."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="90" height="70" viewBox="0 0 90 70">
  <!-- Wooden stilts -->
  <rect x="20" y="46" width="5" height="20" fill="#78350F"/>
  <rect x="36" y="46" width="5" height="20" fill="#78350F"/>
  <rect x="52" y="46" width="5" height="20" fill="#78350F"/>
  <rect x="65" y="46" width="5" height="20" fill="#78350F"/>
  <!-- Bamboo ladder -->
  <line x1="42" y1="47" x2="38" y2="66" stroke="#B45309" stroke-width="2"/>
  <line x1="49" y1="47" x2="45" y2="66" stroke="#B45309" stroke-width="2"/>
  <line x1="40" y1="53" x2="47" y2="53" stroke="#B45309" stroke-width="1.5"/>
  <line x1="39" y1="59" x2="46" y2="59" stroke="#B45309" stroke-width="1.5"/>
  <!-- Floor deck -->
  <rect x="14" y="43" width="62" height="5" rx="2" fill="#92400E"/>
  <!-- House body -->
  <rect x="20" y="25" width="50" height="19" fill="#D97706" stroke="#78350F" stroke-width="1.5"/>
  <rect x="40" y="30" width="10" height="14" fill="#451A03"/>
  <rect x="25" y="31" width="9" height="7" fill="#FEF3C7" stroke="#78350F" stroke-width="1"/>
  <rect x="56" y="31" width="9" height="7" fill="#FEF3C7" stroke="#78350F" stroke-width="1"/>
  <!-- Iconic Van Lang boat-shaped curved thatched roof -->
  <path d="M4,27 Q16,12 45,6 Q74,12 86,27 Q45,23 4,27 Z" fill="#B45309" stroke="#451A03" stroke-width="1.8"/>
  <path d="M12,24 Q45,12 78,24" stroke="#FDE68A" stroke-width="1.5" fill="none"/>
  <rect x="20" y="55" width="50" height="13" rx="6" fill="#451A03" fill-opacity="0.88"/>
  <text x="45" y="64.5" text-anchor="middle" font-family="{FONT}" font-size="8.5" font-weight="bold" fill="#FEF3C7">NHÀ SÀN</text>
</svg>'''


def svg_thuyen() -> str:
    """92x56 Van Lang dugout canoe (Thuyền độc mộc)."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="92" height="56" viewBox="0 0 92 56">
  <!-- Paddle -->
  <line x1="52" y1="6" x2="62" y2="40" stroke="#78350F" stroke-width="3" stroke-linecap="round"/>
  <ellipse cx="63" cy="40" rx="4" ry="7" fill="#B45309" stroke="#451A03" stroke-width="1"/>
  <!-- Curved canoe hull with carved bird prow -->
  <path d="M6,20 Q16,38 46,38 Q76,38 86,18 Q74,26 46,26 Q18,26 6,20 Z" fill="#92400E" stroke="#451A03" stroke-width="2"/>
  <!-- Carved decorative stripe -->
  <path d="M14,28 Q46,33 78,27" stroke="#FBBF24" stroke-width="2" fill="none"/>
  <!-- Small bamboo canopy -->
  <path d="M28,25 Q38,10 48,25 Z" fill="#D97706" stroke="#78350F" stroke-width="1.5"/>
  <!-- Label pill -->
  <rect x="18" y="40" width="56" height="14" rx="6" fill="#0C4A6E" fill-opacity="0.9"/>
  <text x="46" y="50" text-anchor="middle" font-family="{FONT}" font-size="8.5" font-weight="bold" fill="#E0F2FE">THUYỀN</text>
</svg>'''


def svg_trong_dong() -> str:
    """74x74 Dong Son Bronze Drum (Trống đồng Đông Sơn)."""
    sun = _sunburst_svg(37, 30, 8, 17, rays=12, color="#FEF08A", opacity=0.95)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="74" height="74" viewBox="0 0 74 74">
  <circle cx="37" cy="30" r="27" fill="#92400E" stroke="#451A03" stroke-width="2.5"/>
  <circle cx="37" cy="30" r="22" fill="#B45309" stroke="#FBBF24" stroke-width="1.5" stroke-dasharray="4,2"/>
  <circle cx="37" cy="30" r="17" fill="#78350F" stroke="#FDE047" stroke-width="1"/>
  {sun}
  <circle cx="37" cy="30" r="6" fill="#F59E0B" stroke="#FEF08A" stroke-width="1.2"/>
  <rect x="6" y="57" width="62" height="14" rx="6" fill="#7C2D12" fill-opacity="0.92"/>
  <text x="37" y="67" text-anchor="middle" font-family="{FONT}" font-size="8" font-weight="bold" fill="#FEF3C7">TRỐNG ĐỒNG</text>
</svg>'''


# ---------------------------------------------------------------------------
# UI Buttons, Quiz Cards, & Award Medallion
# ---------------------------------------------------------------------------
def svg_button(text: str, width: int = 220, height: int = 48, bg: str = "#DC2626", border: str = "#FDE047") -> str:
    t = xml_escape(text)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect x="3" y="5" width="{width - 6}" height="{height - 6}" rx="14" fill="#451A03" opacity="0.45"/>
  <rect x="3" y="2" width="{width - 6}" height="{height - 8}" rx="14" fill="{bg}" stroke="{border}" stroke-width="2.5"/>
  <text x="{width // 2}" y="{height // 2 + 4}" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#FFFFFF">{t}</text>
</svg>'''


def svg_quiz_question_card(idx: int, question_text: str) -> str:
    """400x84 parchment question card for Level 4."""
    # Wrap long Vietnamese text cleanly into 1 or 2 lines
    words = question_text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= 44:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    line1 = xml_escape(lines[0])
    line2 = xml_escape(lines[1]) if len(lines) > 1 else ""
    text_svg = (
        f'<text x="200" y="47" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#451A03">{line1}</text>'
        f'<text x="200" y="66" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#451A03">{line2}</text>'
        if line2
        else f'<text x="200" y="55" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="bold" fill="#451A03">{line1}</text>'
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="84" viewBox="0 0 400 84">
  <rect x="4" y="5" width="392" height="75" rx="14" fill="#78350F" opacity="0.22"/>
  <rect x="4" y="2" width="392" height="75" rx="14" fill="#FFFBEB" stroke="#B45309" stroke-width="2.5"/>
  <rect x="148" y="8" width="104" height="20" rx="10" fill="#B91C1C"/>
  <text x="200" y="22" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="bold" fill="#FEF08A">CÂU HỎI {idx} / 6</text>
  {text_svg}
</svg>'''


def svg_quiz_option_button(letter: str, text: str) -> str:
    """330x42 clickable multiple-choice button for Level 4."""
    t = xml_escape(text)
    badge_colors = {"A": "#B91C1C", "B": "#0369A1", "C": "#15803D"}
    bc = badge_colors.get(letter, "#B45309")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="330" height="42" viewBox="0 0 330 42">
  <rect x="3" y="4" width="324" height="36" rx="11" fill="#78350F" opacity="0.2"/>
  <rect x="3" y="2" width="324" height="36" rx="11" fill="#FFFFFF" stroke="#D97706" stroke-width="2"/>
  <circle cx="26" cy="20" r="13" fill="{bc}"/>
  <text x="26" y="25" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="bold" fill="#FFFFFF">{letter}</text>
  <text x="48" y="25" text-anchor="start" font-family="{FONT}" font-size="13" font-weight="bold" fill="#1E293B">{t}</text>
</svg>'''


def svg_award_medallion(gold: bool = True) -> str:
    """240x136 celebratory reward plaque + Bronze Drum medallion."""
    title = "HUY HIỆU TRỐNG ĐỒNG VÀNG" if gold else "HUY HIỆU CON RỒNG CHÁU TIÊN"
    rank = "DANH HIỆU: NHÀ SỬ HỌC NHÍ XUẤT SẮC!" if gold else "DANH HIỆU: NGƯỜI CON ĐẤT VIỆT!"
    ring_col = "#F59E0B" if gold else "#0EA5E9"
    inner_col = "#FEF08A" if gold else "#BAE6FD"
    sun = _sunburst_svg(120, 48, 13, 25, rays=12, color=inner_col, opacity=0.95)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="240" height="136" viewBox="0 0 240 136">
  <rect x="4" y="4" width="232" height="128" rx="16" fill="#451A03" fill-opacity="0.88" stroke="{ring_col}" stroke-width="3"/>
  <!-- Ribbon tails -->
  <polygon points="96,65 80,100 100,92 108,104 114,68" fill="#DC2626"/>
  <polygon points="144,65 160,100 140,92 132,104 126,68" fill="#DC2626"/>
  <!-- Medallion -->
  <circle cx="120" cy="48" r="32" fill="{ring_col}" stroke="#FEF3C7" stroke-width="2.5"/>
  <circle cx="120" cy="48" r="26" fill="#78350F"/>
  {sun}
  <circle cx="120" cy="48" r="9" fill="{ring_col}" stroke="#FFFFFF" stroke-width="1.5"/>
  <text x="120" y="102" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="bold" fill="#FEF08A">{title}</text>
  <text x="120" y="120" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="bold" fill="#FDE68A">{rank}</text>
</svg>'''


# ---------------------------------------------------------------------------
# Synthesized Vietnamese Pentatonic Audio Effects (WAV)
# ---------------------------------------------------------------------------
def build_all_sounds() -> dict[str, tuple[bytes, int, int]]:
    """Return dict of sound_name -> (wav_bytes, sample_count, sample_rate)."""
    # Pentatonic scale frequencies (C5, D5, E5, G5, A5, C6)
    C4, E4, G4 = 261.63, 329.63, 392.00
    C5, D5, E5, G5, A5, C6 = 523.25, 587.33, 659.25, 783.99, 880.00, 1046.50

    return {
        "Bat_dau": synth_melody_wav(
            [(C5, 0.09, 0.45), (E5, 0.09, 0.45), (G5, 0.09, 0.50), (C6, 0.22, 0.55)],
            waveform="plucked",
        ),
        "Thu_thap": synth_melody_wav(
            [(G5, 0.07, 0.45), (C6, 0.14, 0.50)],
            waveform="plucked",
        ),
        "Va_cham_da": synth_melody_wav(
            [(180.0, 0.16, 0.55), (120.0, 0.16, 0.45)],
            waveform="bonk",
        ),
        "Chinh_xac": synth_melody_wav(
            [(C5, 0.08, 0.45), (E5, 0.08, 0.45), (G5, 0.08, 0.50), (A5, 0.08, 0.50), (C6, 0.20, 0.55)],
            waveform="plucked",
        ),
        "Sai_roi": synth_melody_wav(
            [(E4, 0.14, 0.45), (C4, 0.22, 0.45)],
            waveform="bonk",
        ),
        "Qua_man": synth_melody_wav(
            [(110.0, 0.20, 0.60), (C5, 0.11, 0.48), (D5, 0.11, 0.48), (E5, 0.11, 0.50), (G5, 0.14, 0.52), (C6, 0.30, 0.55)],
            waveform="plucked",
        ),
        "Chien_thang": synth_melody_wav(
            [
                (C5, 0.14, 0.50), (E5, 0.14, 0.50), (G5, 0.14, 0.52), (A5, 0.14, 0.52),
                (G5, 0.12, 0.48), (E5, 0.12, 0.48), (G5, 0.18, 0.52),
                (A5, 0.14, 0.52), (C6, 0.42, 0.60),
            ],
            waveform="plucked",
        ),
        "Trong_dong": synth_melody_wav(
            [(115.0, 0.35, 0.65)],
            waveform="drum",
        ),
    }
