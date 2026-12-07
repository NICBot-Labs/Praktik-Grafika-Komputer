from __future__ import annotations
import math
from dataclasses import dataclass, field
from pathlib import Path
import pygame

# KONFIGURASI
ROOT_DIR = Path(__file__).resolve().parent
ASSET_DIR = ROOT_DIR / "assets"

WIDTH = 1100
HEIGHT = 680
FPS = 60
ANIMATION_SPEED = 1.0
TITLE = "Robot Pemindah Barang Di Industri"

# Palet warna Flat 2D Cartoon
INK = (48, 55, 65)
YELLOW = (245, 184, 46)
YELLOW_LIGHT = (255, 211, 91)
ORANGE = (229, 138, 34)
STEEL = (89, 104, 119)
STEEL_DARK = (55, 66, 78)
GREEN = (54, 182, 109)
RED = (225, 83, 75)
WHITE = (255, 255, 255)

# Warna metalik tambahan untuk lengan robot
STEEL_MID = (120, 136, 149)
STEEL_LIGHT = (184, 198, 208)
GOLD_DARK = (203, 140, 32)
ORANGE_LIGHT = (247, 174, 86)
ORANGE_DARK = (172, 92, 22)
RUBBER = (44, 51, 60)

# Geometri lengan robot
SHOULDER = (580.0, 390.0)
ARM_UPPER_LENGTH = 170.0
ARM_FOREARM_LENGTH = 145.0

# Titik-titik penting pada alur animasi
PICK_POINT = (335.0, 443.0)
FEED_POINT = (85.0, 443.0)
DROP_POINT = (850.0, 430.0)
LIFT_PICK_POINT = (335.0, 295.0)
TRANSFER_POINT = (850.0, 290.0)
HOME_POINT = (580.0, 250.0)

CRATE_SIZE = (52, 52)
CONVEYOR_SPEED = 85.0

# Garis lantai & posisi lampu peringatan (untuk efek refleksi ambient)
FLOOR_Y = 540.0
BEACON_BASE = (430.0, FLOOR_Y)          # tiang berdiri di lantai, di kanan conveyor
BEACON_POLE_HEIGHT = 118.0              # tiang lebih tinggi
BEACON_POLE_WIDTH = 10                  # tiang lebih tebal
BEACON_LAMP_SIZE = (44, 44)             # sprite lampu lebih kecil
BEACON_LIGHT_COLOR = (255, 177, 177)    # #ffb1b1 (warna cahaya & bayangan)
BLOWER_CENTER = (900.0, 212.0)

# Truk pengangkut
TRUCK_CAPACITY = 6
TRUCK_IMAGE_SIZE = (472, 201)
TRUCK_PARK_POS = (626, 357)
TRUCK_SPEED = 260.0
TRUCK_AWAY_TIME = 1.4
TRUCK_CRATE_SIZE = (40, 40)
TRUCK_BED = (60, 236, 800, 511)          # area bak pada gambar asli 1200x511
_TRUCK_SOURCE_SIZE = (1200, 511)


# ALGORITMA
def put_pixel(surface, x, y, color):
    """Menulis satu piksel bila berada di dalam batas layar."""
    if 0 <= x < surface.get_width() and 0 <= y < surface.get_height():
        surface.set_at((x, y), color)

def dda_line(surface, start, end, color):
    """Menggambar garis raster dengan algoritma DDA."""
    x1, y1 = float(start[0]), float(start[1])
    x2, y2 = float(end[0]), float(end[1])
    dx = x2 - x1
    dy = y2 - y1
    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        put_pixel(surface, round(x1), round(y1), color)
        return
    x_inc = dx / steps
    y_inc = dy / steps
    x, y = x1, y1
    for _ in range(steps + 1):
        put_pixel(surface, round(x), round(y), color)
        x += x_inc
        y += y_inc


def midpoint_circle(surface, center, radius, color, filled=False):
    """Menggambar lingkaran dengan algoritma Midpoint Circle.
    """
    cx, cy = int(center[0]), int(center[1])
    radius = max(0, int(radius))
    x, y = 0, radius
    decision = 1 - radius
    spans = {}

    def add_span(row, half_width):
        spans[row] = max(spans.get(row, 0), half_width)

    while x <= y:
        points = [
            (cx + x, cy + y), (cx - x, cy + y),
            (cx + x, cy - y), (cx - x, cy - y),
            (cx + y, cy + x), (cx - y, cy + x),
            (cx + y, cy - x), (cx - y, cy - x),
        ]
        for px, py in points:
            put_pixel(surface, px, py, color)

        add_span(cy + y, x)
        add_span(cy - y, x)
        add_span(cy + x, y)
        add_span(cy - x, y)

        x += 1
        if decision < 0:
            decision += 2 * x + 1
        else:
            y -= 1
            decision += 2 * (x - y) + 1

    if filled:
        for row, half_width in spans.items():
            dda_line(surface, (cx - half_width, row),
                     (cx + half_width, row), color)
            
def scanline_fill_polygon(surface, points, color):
    """Mengisi poligon dengan algoritma Scanline Polygon Fill."""
    vertices = [(float(p[0]), float(p[1])) for p in points]
    if len(vertices) < 3:
        return

    min_y = max(0, math.floor(min(p[1] for p in vertices)))
    max_y = min(surface.get_height() - 1,
                math.ceil(max(p[1] for p in vertices)))

    for y in range(min_y, max_y + 1):
        scan_y = y + 0.5
        intersections = []
        for i in range(len(vertices)):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % len(vertices)]
            # Aturan half-open agar titik sudut tidak dihitung dua kali.
            if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                if y2 != y1:
                    x_cut = x1 + (scan_y - y1) * (x2 - x1) / (y2 - y1)
                    intersections.append(x_cut)
        intersections.sort()
        for i in range(0, len(intersections) - 1, 2):
            x_start = math.ceil(intersections[i])
            x_end = math.floor(intersections[i + 1])
            if x_end >= x_start:
                dda_line(surface, (x_start, y), (x_end, y), color)




def draw_polygon(surface, points, fill_color, outline_color=INK):
    """Mengisi poligon dengan scanline lalu menggambar tepinya dengan DDA."""
    points = [(int(round(p[0])), int(round(p[1]))) for p in points]
    scanline_fill_polygon(surface, points, fill_color)
    for i in range(len(points)):
        dda_line(surface, points[i], points[(i + 1) % len(points)], outline_color)


# TRANSFORMASI GEOMETRI & EASING
def rotate_point(point, angle_radians, pivot):
    """Rotasi titik terhadap pivot (koordinat layar, sumbu Y ke bawah)."""
    x, y = point
    px, py = pivot
    dx, dy = x - px, y - py
    c, s = math.cos(angle_radians), math.sin(angle_radians)
    return (px + dx * c - dy * s, py + dx * s + dy * c)

def translate_point(point, tx, ty):
    """Translasi titik pada bidang 2D."""
    return (point[0] + tx, point[1] + ty)

def scale_point(point, sx, sy, pivot=(0.0, 0.0)):
    """Scaling titik terhadap pivot."""
    px, py = pivot
    return (px + (point[0] - px) * sx,
            py + (point[1] - py) * sy)

def reflect_point(point, axis="y", origin=(0.0, 0.0)):
    """Refleksi/pencerminan titik.
    """
    ox, oy = origin
    x, y = point[0] - ox, point[1] - oy
    if axis == "y":
        x = -x
    elif axis == "x":
        y = -y
    elif axis == "origin":
        x, y = -x, -y
    return (ox + x, oy + y)

def segment_polygon(start, end, width):
    """Membentuk poligon persegi panjang untuk satu link robot."""
    sx, sy = start
    ex, ey = end
    dx, dy = ex - sx, ey - sy
    length = math.hypot(dx, dy)
    if length == 0:
        return [(sx, sy)] * 4
    nx, ny = -dy / length, dx / length
    half = width / 2.0
    return [
        (sx + nx * half, sy + ny * half),
        (ex + nx * half, ey + ny * half),
        (ex - nx * half, ey - ny * half),
        (sx - nx * half, sy - ny * half),
    ]


def smoothstep(t):
    """Interpolasi easing 0..1 agar gerakan tidak tersentak."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp_point(start, end, t):
    """Interpolasi linear antara dua titik."""
    return (start[0] + (end[0] - start[0]) * t,
            start[1] + (end[1] - start[1]) * t)



def cubic_bezier(p0, p1, p2, p3, t):
    """Titik pada kurva Bezier kubik untuk parameter t (0..1)."""
    u = 1.0 - t
    uu, tt = u * u, t * t
    return (uu * u * p0[0] + 3 * uu * t * p1[0] + 3 * u * tt * p2[0] + tt * t * p3[0],
            uu * u * p0[1] + 3 * uu * t * p1[1] + 3 * u * tt * p2[1] + tt * t * p3[1])


def sample_cubic_bezier(p0, p1, p2, p3, samples=48):
    """Mengambil daftar titik sampel di sepanjang kurva Bezier kubik."""
    return [cubic_bezier(p0, p1, p2, p3, i / samples)
            for i in range(samples + 1)]


# INVERSE KINEMATICS (2 LINK)
def solve_ik_2d(shoulder, target, length1, length2):
    """Solusi elbow-up untuk lengan dua segmen."""
    sx, sy = shoulder
    tx, ty = target
    dx, dy = tx - sx, ty - sy
    distance = math.hypot(dx, dy)
    minimum = abs(length1 - length2) + 0.001
    maximum = length1 + length2 - 0.001
    distance = max(minimum, min(maximum, distance))

    cos_elbow = ((distance * distance - length1 * length1 - length2 * length2)
                 / (2 * length1 * length2))
    cos_elbow = max(-1.0, min(1.0, cos_elbow))
    elbow_angle = -math.acos(cos_elbow)
    shoulder_angle = math.atan2(dy, dx) - math.atan2(
        length2 * math.sin(elbow_angle),
        length1 + length2 * math.cos(elbow_angle),
    )
    return shoulder_angle, elbow_angle


#ASET (PEMUATAN)

@dataclass
class Assets:
    background: pygame.Surface
    crate: pygame.Surface
    crate_small: pygame.Surface
    truck: pygame.Surface
    lights: pygame.Surface | None = None


def load_assets():
    """Memuat semua gambar dan diskalakan sesuai kebutuhan scene."""
    background = pygame.image.load(
        str(ASSET_DIR / "factory_background.png")).convert()
    background = pygame.transform.smoothscale(background, (WIDTH, HEIGHT))

    crate = pygame.image.load(str(ASSET_DIR / "crate.png")).convert_alpha()
    crate_main = pygame.transform.smoothscale(crate, CRATE_SIZE)
    crate_small = pygame.transform.smoothscale(crate, TRUCK_CRATE_SIZE)

    truck = pygame.image.load(str(ASSET_DIR / "truk.png")).convert_alpha()
    truck = pygame.transform.smoothscale(truck, TRUCK_IMAGE_SIZE)

    # Sprite lampu peringatan (opsional; ada fallback prosedural bila hilang).
    lights = None
    lights_path = ASSET_DIR / "lights.png"
    if lights_path.exists():
        lights = pygame.image.load(str(lights_path)).convert_alpha()
        lights = pygame.transform.smoothscale(lights, BEACON_LAMP_SIZE)

    return Assets(background, crate_main, crate_small, truck, lights)


def draw_image_center(surface, image, center):
    """Menempelkan gambar dengan titik pusat tertentu."""
    rect = image.get_rect(center=(round(center[0]), round(center[1])))
    surface.blit(image, rect)

# HELPER MENGGAMBAR
def normal_of(start, end):
    """Vektor normal (tegak lurus) sebuah segmen."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return (0.0, 0.0)
    return (-dy / length, dx / length)

def shift_point(point, normal, distance):
    """Menggeser titik searah vektor normal."""
    return (point[0] + normal[0] * distance,
            point[1] + normal[1] * distance)

def fill_shape(surface, points, color):
    """Isi poligon cepat memakai pygame (untuk interior)."""
    pygame.draw.polygon(surface, color,
                        [(round(p[0]), round(p[1])) for p in points])

def draw_shape(surface, points, fill_color, outline_color=INK):
    """Isi bentuk lalu gambar tepinya memakai DDA."""
    fill_shape(surface, points, fill_color)
    count = len(points)
    for i in range(count):
        dda_line(surface, points[i], points[(i + 1) % count], outline_color)

def draw_link(surface, start, end, width, base, light, dark):
    """Gambar link dengan bayangan tepi dan pita highlight logam."""
    normal = normal_of(start, end)
    draw_shape(surface, segment_polygon(start, end, width + 4), INK, INK)
    draw_shape(surface, segment_polygon(start, end, width), base, INK)

    a = lerp_point(start, end, 0.08)
    b = lerp_point(start, end, 0.94)
    offset = width * 0.25
    fill_shape(surface, segment_polygon(shift_point(a, normal, -offset),
                                        shift_point(b, normal, -offset),
                                        width * 0.30), light)
    fill_shape(surface, segment_polygon(shift_point(a, normal, offset),
                                        shift_point(b, normal, offset),
                                        width * 0.22), dark)

    for t in (0.30, 0.62):
        point = lerp_point(start, end, t)
        for side in (-1, 1):
            rivet = shift_point(point, normal, side * width * 0.30)
            pygame.draw.circle(surface, STEEL_LIGHT,
                               (round(rivet[0]), round(rivet[1])), 2)


def draw_joint(surface, center, radius, ring, face):
    """Sendi bertingkat: cincin logam, mur heksagonal, dan highlight."""
    cx, cy = round(center[0]), round(center[1])
    pygame.draw.circle(surface, INK, (cx, cy), radius + 4)
    pygame.draw.circle(surface, ring, (cx, cy), radius)
    pygame.draw.circle(surface, face, (cx, cy), max(2, radius - 6))
    midpoint_circle(surface, (cx, cy), radius + 4, INK)

    hub = radius * 0.5
    hex_points = [(cx + math.cos(i * math.pi / 3.0) * hub,
                   cy + math.sin(i * math.pi / 3.0) * hub) for i in range(6)]
    draw_shape(surface, hex_points, STEEL_MID, INK)
    pygame.draw.circle(surface, INK, (cx, cy), max(2, int(radius * 0.18)))
    gloss = (round(cx - radius * 0.38), round(cy - radius * 0.38))
    pygame.draw.circle(surface, STEEL_LIGHT, gloss, max(2, int(radius * 0.16)))


def draw_piston(surface, start, end, width):
    """Aktuator hidraulik yang menempel di sisi link atas."""
    normal = normal_of(start, end)
    a = shift_point(lerp_point(start, end, 0.20), normal, width * 0.66)
    b = shift_point(lerp_point(start, end, 0.72), normal, width * 0.66)
    draw_shape(surface, segment_polygon(a, b, 9), STEEL_DARK, INK)
    fill_shape(surface, segment_polygon(lerp_point(a, b, 0.40),
                                        lerp_point(a, b, 0.96), 4), STEEL_LIGHT)
    pygame.draw.circle(surface, STEEL_MID, (round(a[0]), round(a[1])), 5)

# STATE & GAMBAR LENGAN ROBOT
@dataclass
class RobotState:
    shoulder: tuple = SHOULDER
    length1: float = ARM_UPPER_LENGTH
    length2: float = ARM_FOREARM_LENGTH
    target: tuple = (580.0, 250.0)
    gripper_gap: float = 46.0
    theta1: float = 0.0
    theta2: float = 0.0
    elbow: tuple = SHOULDER
    wrist: tuple = SHOULDER
    tool_angle: float = 0.0

def update_robot_joints(robot):
    """Hitung ulang posisi elbow, wrist, dan sudut dari target IK."""
    a1, a2 = solve_ik_2d(robot.shoulder, robot.target,
                         robot.length1, robot.length2)
    robot.theta1 = a1
    robot.theta2 = a2
    sx, sy = robot.shoulder
    robot.elbow = (
        sx + robot.length1 * math.cos(a1),
        sy + robot.length1 * math.sin(a1),
    )
    robot.wrist = (
        robot.elbow[0] + robot.length2 * math.cos(a1 + a2),
        robot.elbow[1] + robot.length2 * math.sin(a1 + a2),
    )
    robot.tool_angle = a1 + a2

def set_robot_target(robot, point):
    """Tetapkan target baru lalu langsung hitung posisi sendi."""
    robot.target = (float(point[0]), float(point[1]))
    update_robot_joints(robot)

def draw_mount(surface, robot):
    """Tiang/turret penghubung sendi bahu ke pedestal."""
    sx, sy = robot.shoulder
    top_y = sy + 4
    bottom_y = 436
    body = [(sx - 30, bottom_y), (sx + 30, bottom_y),
            (sx + 21, top_y), (sx - 21, top_y)]
    draw_shape(surface, body, STEEL_MID, INK)
    fill_shape(surface, [(sx - 20, bottom_y - 4), (sx - 8, bottom_y - 4),
                         (sx - 12, top_y + 6), (sx - 19, top_y + 6)],
               STEEL_LIGHT)
    for bx in (sx - 19, sx + 19):
        pygame.draw.circle(surface, STEEL_LIGHT, (round(bx), bottom_y - 9), 3)

def draw_robot_arm(surface, robot):
    """Menggambar seluruh lengan (mount, link, piston, sendi)."""
    update_robot_joints(robot)
    draw_mount(surface, robot)

    # Forearm digambar lebih dulu agar sambungan bahu menutup rapi.
    draw_link(surface, robot.elbow, robot.wrist, 26,
              ORANGE, ORANGE_LIGHT, ORANGE_DARK)
    forearm_normal = normal_of(robot.elbow, robot.wrist)
    cable_a = shift_point(lerp_point(robot.elbow, robot.wrist, 0.16),
                          forearm_normal, 7)
    cable_b = shift_point(lerp_point(robot.elbow, robot.wrist, 0.84),
                          forearm_normal, 7)
    dda_line(surface, cable_a, cable_b, STEEL_DARK)

    draw_link(surface, robot.shoulder, robot.elbow, 34,
              YELLOW, YELLOW_LIGHT, GOLD_DARK)
    draw_piston(surface, robot.shoulder, robot.elbow, 34)

    draw_joint(surface, robot.shoulder, 25, STEEL_MID, YELLOW)
    draw_joint(surface, robot.elbow, 19, STEEL_MID, ORANGE_DARK)
    draw_joint(surface, robot.wrist, 14, STEEL_MID, ORANGE)


def draw_gripper(surface, robot):
    """Telapak dan dua jari penjepit dengan bantalan karet."""
    angle = robot.tool_angle
    vx, vy = math.cos(angle), math.sin(angle)
    nx, ny = -vy, vx
    gap = robot.gripper_gap
    cx, cy = robot.wrist

    palm_a = (cx + vx * 6, cy + vy * 6)
    palm_b = (cx + vx * 20, cy + vy * 20)
    draw_shape(surface, segment_polygon(palm_a, palm_b, 28), STEEL_DARK, INK)
    fill_shape(surface, segment_polygon((palm_a[0] - nx * 8, palm_a[1] - ny * 8),
                                        (palm_b[0] - nx * 8, palm_b[1] - ny * 8),
                                        6), STEEL_MID)
    pygame.draw.circle(surface, INK, (round(cx), round(cy)), 9)
    pygame.draw.circle(surface, STEEL_MID, (round(cx), round(cy)), 6)

    for sign in (-1, 1):
        offset = sign * gap / 2.0
        base = (cx + vx * 14 + nx * offset, cy + vy * 14 + ny * offset)
        tip = (cx + vx * 36 + nx * offset, cy + vy * 36 + ny * offset)
        draw_shape(surface, segment_polygon(base, tip, 11), STEEL_MID, INK)
        pad = (cx + vx * 33 + nx * offset, cy + vy * 33 + ny * offset)
        pygame.draw.circle(surface, RUBBER, (round(pad[0]), round(pad[1])), 5)
        pygame.draw.circle(surface, STEEL_LIGHT,
                           (round(pad[0]), round(pad[1])), 2)


# BAGIAN 7 - SCENE: CONVEYOR, PEDESTAL, TRUK
@dataclass
class ConveyorState:
    rect: pygame.Rect = field(
        default_factory=lambda: pygame.Rect(55, 462, 350, 68))
    offset: float = 0.0

def update_conveyor(conveyor, dt, speed=CONVEYOR_SPEED):
    """Menggeser pola roller conveyor (modul 42 px)."""
    conveyor.offset = (conveyor.offset + speed * dt) % 42.0

def draw_conveyor(surface, conveyor):
    x, y, w, h = conveyor.rect
    # Kaki conveyor
    pygame.draw.rect(surface, (103, 119, 132),
                     (x + 35, y + 48, 22, 58), border_radius=5)
    pygame.draw.rect(surface, (103, 119, 132),
                     (x + w - 57, y + 48, 22, 58), border_radius=5)
    # Badan conveyor
    pygame.draw.rect(surface, STEEL_DARK, conveyor.rect, border_radius=12)
    pygame.draw.rect(surface, (119, 135, 147),
                     (x + 7, y + 7, w - 14, 25), border_radius=7)
    pygame.draw.rect(surface, (76, 87, 99),
                     (x + 8, y + 33, w - 16, 19), border_radius=5)
    # Roller memakai Midpoint Circle (bergerak kiri -> kanan)
    first = x + 22 + conveyor.offset - 42
    count = int(w / 42) + 3
    for i in range(count):
        cx = int(first + i * 42)
        if x + 12 <= cx <= x + w - 12:
            midpoint_circle(surface, (cx, y + 46), 8, (179, 194, 203), filled=True)
            midpoint_circle(surface, (cx, y + 46), 3, (91, 107, 120), filled=True)
    # Marka sisi belt
    dda_line(surface, (x + 12, y + 8), (x + w - 12, y + 8), (218, 228, 234))
    for i in range(5):
        mark_x = x + 28 + i * 63
        pygame.draw.rect(surface, YELLOW, (mark_x, y + 36, 24, 4), border_radius=2)

def draw_pedestal(surface):
    """Kolom dasar robot (poligon diisi dengan Scanline Fill)."""
    draw_polygon(surface,
                 [(540, 515), (620, 515), (606, 432), (554, 432)],
                 (221, 151, 39), INK)
    pygame.draw.rect(surface, (255, 205, 76), (553, 434, 54, 14), border_radius=5)
    pygame.draw.rect(surface, (74, 86, 98), (520, 511, 120, 18), border_radius=5)
    pygame.draw.rect(surface, (47, 58, 68), (532, 526, 96, 8), border_radius=3)
    for px in (545, 615):
        pygame.draw.circle(surface, (224, 231, 235), (px, 519), 4)
        pygame.draw.circle(surface, (70, 80, 90), (px, 519), 2)

@dataclass
class TruckState:
    rect: pygame.Rect
    capacity: int
    slots: list
    crates: list = field(default_factory=list)
    offset_x: float = 0.0
    state: str = "PARKED"
    away_timer: float = 0.0

def build_truck_slots(rect, capacity, drop_point):
    """Satu baris slot kotak di permukaan bak truk."""
    src_w, src_h = _TRUCK_SOURCE_SIZE
    left, top, right, _ = TRUCK_BED
    rect_w, rect_h = rect.size
    bed_left = rect_w * (left / src_w)
    bed_right = rect_w * (right / src_w)
    bed_top = rect_h * (top / src_h)
    half = TRUCK_CRATE_SIZE[0] / 2.0
    margin = 8.0
    start = bed_left + margin + half
    end = bed_right - margin - half
    step = (end - start) / (capacity - 1)
    slot_y = rect.y + bed_top - half
    slots = [(rect.x + start + i * step, slot_y) for i in range(capacity)]
    # Isi dari slot terdekat titik drop agar lompatan kotak minimal.
    slots.sort(key=lambda s: abs(s[0] - drop_point[0]))
    return slots

def create_truck(drop_point):
    rect = pygame.Rect(TRUCK_PARK_POS, TRUCK_IMAGE_SIZE)
    slots = build_truck_slots(rect, TRUCK_CAPACITY, drop_point)
    return TruckState(rect=rect, capacity=TRUCK_CAPACITY, slots=slots)

def truck_is_available(truck):
    return truck.state == "PARKED"

def truck_is_full(truck):
    return len(truck.crates) >= truck.capacity

def truck_load(truck):
    """Muat satu kotak ke slot truk."""
    if not truck_is_available(truck) or truck_is_full(truck):
        return False
    slot = truck.slots[len(truck.crates)]
    truck.crates.append((slot[0] - truck.rect.x, slot[1] - truck.rect.y))
    if truck_is_full(truck):
        truck.state = "LEAVING"
    return True

def update_truck(truck, dt):
    """FSM truk: PARKED -> LEAVING -> AWAY -> RETURNING -> PARKED."""
    if truck.state == "LEAVING":
        truck.offset_x += TRUCK_SPEED * dt
        if truck.rect.x + truck.offset_x >= WIDTH:
            truck.offset_x = float(WIDTH - truck.rect.x)
            truck.state = "AWAY"
            truck.away_timer = 0.0
    elif truck.state == "AWAY":
        truck.away_timer += dt
        if truck.away_timer >= TRUCK_AWAY_TIME:
            truck.crates.clear()
            truck.state = "RETURNING"
    elif truck.state == "RETURNING":
        truck.offset_x -= TRUCK_SPEED * dt
        if truck.offset_x <= 0.0:
            truck.offset_x = 0.0
            truck.state = "PARKED"

def draw_truck(surface, truck, assets):
    x = round(truck.rect.x + truck.offset_x)
    surface.blit(assets.truck, (x, truck.rect.y))
    for lx, ly in truck.crates:
        draw_image_center(surface, assets.crate_small,
                          (x + lx, truck.rect.y + ly))

def draw_work_area_guides(surface):
    """Titik-titik penanda area kerja di lantai."""
    for x in range(185, 410, 18):
        pygame.draw.circle(surface, (151, 177, 192), (x, 390), 2)
    for x in range(735, 965, 18):
        pygame.draw.circle(surface, (151, 177, 192), (x, 390), 2)

#  ANIMASI PICK & PLACE (FINITE STATE MACHINE)
@dataclass
class Controller:
    robot: RobotState
    truck: TruckState
    active_box: tuple | None = FEED_POINT
    delivered: int = 0
    state: str = "READY"
    running: bool = False
    phase_elapsed: float = 0.0
    phase_duration: float = 1.0
    segment_start: tuple = HOME_POINT
    carrying: bool = False

PHASE_DURATIONS = {
    "APPROACH": 1.5,
    "GRIP": 0.55,
    "LIFT": 0.85,
    "TRANSFER": 2.2,
    "LOWER": 0.85,
    "RELEASE": 0.60,
    "RETURN": 1.65,
}

def create_controller(robot):
    """Siapkan state awal animasi: robot di HOME, kotak di ujung conveyor."""
    robot.gripper_gap = 46.0
    set_robot_target(robot, HOME_POINT)
    return Controller(robot=robot, truck=create_truck(DROP_POINT))

def start_animation(controller):
    if controller.state == "READY":
        enter_state(controller, "FEED")
    controller.running = True

def enter_state(controller, state):
    """Pindah ke fase animasi baru dan set durasinya."""
    controller.state = state
    controller.phase_elapsed = 0.0
    controller.segment_start = tuple(controller.robot.target)
    if state == "FEED":
        # Barang baru muncul di ujung kiri conveyor lalu meluncur ke titik pick.
        controller.active_box = FEED_POINT
        controller.carrying = False
        distance = abs(PICK_POINT[0] - FEED_POINT[0])
        controller.phase_duration = max(0.35, distance / CONVEYOR_SPEED)
        return
    controller.phase_duration = PHASE_DURATIONS.get(state, 1.0)

def feed_phase(controller, dt):
    """Gerak linear konstan mengikuti roller conveyor (kiri -> kanan).
    Posisi kotak dihitung dengan translate_point() dari titik FEED_POINT.
    """
    controller.phase_elapsed += dt
    progress = min(1.0, controller.phase_elapsed / controller.phase_duration)
    fx, fy = FEED_POINT
    px, py = PICK_POINT
    controller.active_box = translate_point(
        FEED_POINT, (px - fx) * progress, (py - fy) * progress)
    if progress >= 1.0:
        enter_state(controller, "APPROACH")

def move_phase(controller, dt, target, next_state):
    """Interpolasi smoothstep menuju target, sambil membawa kotak.
    Perpindahan dihitung dengan translate_point() dari titik awal segmen.
    """
    controller.phase_elapsed += dt
    progress = min(1.0, controller.phase_elapsed / controller.phase_duration)
    eased = smoothstep(progress)
    sx, sy = controller.segment_start
    tx, ty = target
    set_robot_target(controller.robot,
                     translate_point(controller.segment_start,
                                     (tx - sx) * eased, (ty - sy) * eased))
    if controller.carrying and controller.active_box is not None:
        controller.active_box = controller.robot.target
    if progress >= 1.0:
        enter_state(controller, next_state)

def update_controller(controller, dt):
    """Inti FSM animasi pick & place - dipanggil setiap frame."""
    if not controller.running:
        return
    update_truck(controller.truck, dt)
    if controller.state == "FEED":
        feed_phase(controller, dt)

    elif controller.state == "APPROACH":
        move_phase(controller, dt, PICK_POINT, "GRIP")

    elif controller.state == "GRIP":
        controller.phase_elapsed += dt
        progress = min(1.0, controller.phase_elapsed / controller.phase_duration)
        eased = smoothstep(progress)
        controller.robot.gripper_gap = 46.0 + (19.0 - 46.0) * eased
        if progress >= 1.0:
            controller.carrying = True
            enter_state(controller, "LIFT")

    elif controller.state == "LIFT":
        move_phase(controller, dt, LIFT_PICK_POINT, "TRANSFER")

    elif controller.state == "TRANSFER":
        move_phase(controller, dt, TRANSFER_POINT, "LOWER")

    elif controller.state == "LOWER":
        move_phase(controller, dt, DROP_POINT, "RELEASE")

    elif controller.state == "RELEASE":
        controller.phase_elapsed += dt
        progress = min(1.0, controller.phase_elapsed / controller.phase_duration)
        eased = smoothstep(progress)
        controller.robot.gripper_gap = 19.0 + (46.0 - 19.0) * eased
        if progress >= 1.0:
            controller.carrying = False
            controller.delivered += 1
            truck_load(controller.truck)     # truk otomatis berangkat bila penuh
            controller.active_box = None
            enter_state(controller, "RETURN")

    elif controller.state == "RETURN":
        move_phase(controller, dt, HOME_POINT, "WAIT")

    elif controller.state == "WAIT":
        if truck_is_available(controller.truck):
            enter_state(controller, "FEED")


def conveyor_should_move(controller):
    return controller.running and controller.state == "FEED"

def make_ngon_vertices(radius, sides, phase=0.0):
    """Poligon beraturan (geometric primitive) untuk efek glow."""
    return [(math.cos(phase + i * 2 * math.pi / sides) * radius,
             math.sin(phase + i * 2 * math.pi / sides) * radius)
            for i in range(sides)]


def beacon_lamp_center():
    """Titik pusat lampu (tempat asal berkas cahaya)."""
    bx, by = BEACON_BASE
    pole_top = by - BEACON_POLE_HEIGHT
    return (bx, pole_top + 4.0 - BEACON_LAMP_SIZE[1] / 2.0)


def beacon_beam_polygon(t):
    """Poligon berkas cahaya lampu peringatan pada sudut waktu tertentu."""
    cx, cy = beacon_lamp_center()
    angle = t * 3.0
    length = 62
    half = 0.22
    local = [
        (0.0, 0.0),
        (math.cos(-half) * length, math.sin(-half) * length),
        (math.cos(half) * length, math.sin(half) * length),
    ]
    return [translate_point(rotate_point(p, angle, (0, 0)), cx, cy)
            for p in local]


def draw_beacon(surface, t, lamp_image=None):
    bx, by = BEACON_BASE
    pole_top = by - BEACON_POLE_HEIGHT

    # Tiang tebal dari lantai naik ke dasar lampu
    half_w = BEACON_POLE_WIDTH / 2.0
    pygame.draw.rect(surface, STEEL_DARK,
                     (round(bx - half_w), round(pole_top),
                      BEACON_POLE_WIDTH, round(by - pole_top)))
    dda_line(surface, (bx - half_w + 2, pole_top + 4),
             (bx - half_w + 2, by - 10), STEEL)
    # Alas tiang di lantai
    pygame.draw.rect(surface, STEEL,
                     (round(bx - half_w - 4), round(by - 9),
                      BEACON_POLE_WIDTH + 8, 9), border_radius=3)

    # Berkas cahaya berputar memakai rotate_point() (rotasi). Digambar
    # lebih dulu agar seolah keluar dari belakang rumah lampu.
    fill_shape(surface, beacon_beam_polygon(t), BEACON_LIGHT_COLOR)

    if lamp_image is not None:
        rect = lamp_image.get_rect(
            midbottom=(round(bx), round(pole_top + 4)))
        surface.blit(lamp_image, rect)
        return

    # Fallback prosedural bila sprite lampu tidak ditemukan.
    cx, cy = beacon_lamp_center()
    pulse = 1.0 + 0.18 * math.sin(t * 5.0)
    glow = [translate_point(scale_point(p, pulse, pulse), cx, cy)
            for p in make_ngon_vertices(14, 14)]
    fill_shape(surface, glow, BEACON_LIGHT_COLOR)
    midpoint_circle(surface, (cx, cy), 11, INK)
    pygame.draw.circle(surface, (150, 40, 36), (cx, cy), 10)
    pygame.draw.circle(surface, RED, (cx, cy), 7)
    pygame.draw.circle(surface, YELLOW_LIGHT, (cx, cy), 3)


def draw_floor_reflection(surface, t):
    reflected = []
    for p in beacon_beam_polygon(t):
        mirrored = reflect_point(p, "x", (0, FLOOR_Y))
        compressed = scale_point(mirrored, 1.0, 0.15, (0, FLOOR_Y))
        reflected.append(compressed)
    fill_shape(surface, reflected, BEACON_LIGHT_COLOR)


def draw_blower_fan(surface, t):
    """Kipas blower ruangan dengan bilah berputar memakai rotate_point()."""
    cx, cy = BLOWER_CENTER
    radius = 52

    # Rumah kipas
    pygame.draw.circle(surface, INK, (cx, cy), radius + 4)
    pygame.draw.circle(surface, (70, 82, 94), (cx, cy), radius)

    # Bilah berputar
    blade_local = [(8, -6), (radius - 8, -18), (radius - 4, -4),
                   (radius - 10, 8), (8, 6)]
    spin = t * 2.6
    for k in range(4):
        base_angle = spin + k * (math.pi / 2)
        points = [translate_point(rotate_point(p, base_angle, (0, 0)), cx, cy)
                  for p in blade_local]
        pts = [(round(p[0]), round(p[1])) for p in points]
        pygame.draw.polygon(surface, STEEL_LIGHT, pts)
        pygame.draw.polygon(surface, STEEL_DARK, pts, 1)

    # Hub tengah
    pygame.draw.circle(surface, STEEL_MID, (cx, cy), 12)
    pygame.draw.circle(surface, INK, (cx, cy), 5)

    # Kisi pengaman (cincin konsentris + palang)
    for r in (radius, int(radius * 0.66), int(radius * 0.33)):
        pygame.draw.circle(surface, (150, 166, 178), (cx, cy), r, 2)
    for a in (0.4, 1.97):
        p1 = translate_point((math.cos(a) * radius, math.sin(a) * radius), cx, cy)
        p2 = translate_point((-math.cos(a) * radius, -math.sin(a) * radius), cx, cy)
        pygame.draw.line(surface, (150, 166, 178),
                         (round(p1[0]), round(p1[1])),
                         (round(p2[0]), round(p2[1])), 2)


def draw_hanging_cable(surface, t):
    """Kabel bergelantungan di dinding (kurva Bezier kubik yang berayun)."""
    sway = math.sin(t * 1.3) * 18
    p0 = (480.0, 158.0)
    p3 = (710.0, 158.0)
    p1 = (540.0, 245.0 + sway)
    p2 = (650.0, 245.0 - sway)
    # Titik kurva dihitung dengan cubic_bezier(); render garisnya cepat
    # memakai pygame agar animasi tetap ringan.
    pts = [(round(x), round(y))
           for x, y in sample_cubic_bezier(p0, p1, p2, p3, samples=32)]
    pygame.draw.lines(surface, (60, 72, 84), False, pts, 4)
    for anchor in (p0, p3):
        pygame.draw.circle(surface, STEEL_DARK,
                           (round(anchor[0]), round(anchor[1])), 4)


def draw_factory_ambient(surface, t):
    """Elemen ambient yang menempel di dinding (z-order paling belakang)."""
    draw_hanging_cable(surface, t)
    draw_blower_fan(surface, t)


# ====================================================================
# BAGIAN 10 - GAME LOOP UTAMA
# ====================================================================

def handle_event(event, controller):
    """Proses satu event. Mengembalikan False bila aplikasi harus keluar.

    Animasi berjalan otomatis penuh, jadi tidak ada kontrol keyboard.
    Aplikasi hanya berhenti ketika jendela ditutup.
    """
    if event.type == pygame.QUIT:
        return False
    return True


def draw_frame(surface, assets, controller, conveyor, ambient_time):
    surface.blit(assets.background, (0, 0))
    draw_factory_ambient(surface, ambient_time)
    draw_work_area_guides(surface)
    draw_floor_reflection(surface, ambient_time)
    draw_conveyor(surface, conveyor)
    draw_beacon(surface, ambient_time, assets.lights)
    draw_truck(surface, controller.truck, assets)
    draw_pedestal(surface)
    draw_robot_arm(surface, controller.robot)

    if controller.active_box is not None:
        draw_image_center(surface, assets.crate, controller.active_box)
    draw_gripper(surface, controller.robot)


def run_game():
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    assets = load_assets()
    robot = RobotState()
    update_robot_joints(robot)
    controller = create_controller(robot)
    conveyor = ConveyorState()
    ambient_time = 0.0
    start_animation(controller)

    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if not handle_event(event, controller):
                running = False
        scaled_dt = dt * ANIMATION_SPEED
        ambient_time += scaled_dt
        update_controller(controller, scaled_dt)
        if conveyor_should_move(controller):
            update_conveyor(conveyor, scaled_dt)
        draw_frame(screen, assets, controller, conveyor, ambient_time)
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    run_game()
