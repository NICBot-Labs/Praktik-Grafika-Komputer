from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.image as mpimg

from matplotlib.transforms import Affine2D

BASE_DIR = Path(__file__).resolve().parent

ASSET_DIR = BASE_DIR / "asset"
OUTPUT_DIR = BASE_DIR / "Output"

OUTPUT_DIR.mkdir(exist_ok=True)

IMAGE_PATH = ASSET_DIR / "rudal.png"

if not IMAGE_PATH.exists():
    raise FileNotFoundError(
        f"Gambar rudal tidak ditemukan: {IMAGE_PATH}"
    )

rudal_img = mpimg.imread(IMAGE_PATH)

FPS = 20
DURATION = 10
TOTAL_FRAMES = FPS * DURATION

RUDAL_WIDTH = 1.0
RUDAL_HEIGHT = 1.8

P0 = np.array([2.0, 1.0])    # Titik awal
P1 = np.array([2.5, 7.0])    # Kontrol lengkungan pertama
P2 = np.array([9.0, 8.0])    # Kontrol lengkungan kedua
P3 = np.array([10.0, 1.0])  # Titik akhir


def bezier_curve(t):
    position = (
        (1-t)**3 * P0
        + 3 * (1-t)**2 * t * P1
        + 3 * (1-t) * t**2 * P2
        + t**3 * P3
    )

    return position

def bezier_derivative(t):
    derivative = (
        3 * (1-t)**2 * (P1-P0)
        + 6 * (1-t) * t * (P2-P1)
        + 3 * t**2 * (P3-P2)
    )
    return derivative

fig, ax = plt.subplots(figsize=(11, 8))
fig.suptitle(
    "MINI PROJECT GRAFIKA KOMPUTER\n"
    "ANIMASI RUDAL MENGIKUTI KURVA BEZIER 2D",
    fontsize=14,
    fontweight="bold",
    color="#17365D"
)

ax.set_xlim(0, 12)
ax.set_ylim(0, 10)

ax.set_aspect("equal")
ax.set_facecolor("#101B35")

ax.set_xticks([])
ax.set_yticks([])

for spine in ax.spines.values():
    spine.set_visible(False)


# =========================================================
# 6. BACKGROUND
# =========================================================

np.random.seed(10)

stars_x = np.random.uniform(0, 12, 70)
stars_y = np.random.uniform(0, 10, 70)

ax.scatter(
    stars_x,
    stars_y,
    color="white",
    s=8,
    alpha=0.7,
    zorder=1
)

# Tanah
ax.fill_between(
    [0, 12],
    [0, 0],
    [0.7, 0.7],
    color="#365C37",
    zorder=2
)

ax.axhline(
    0.7,
    color="#69B957",
    linewidth=3,
    zorder=3
)


# =========================================================
# 7. MENGGAMBAR JALUR KURVA BEZIER
# =========================================================

curve_t = np.linspace(0, 1, 200)

curve_points = np.array([
    bezier_curve(t) for t in curve_t
])

# Jalur utama
ax.plot(
    curve_points[:, 0],
    curve_points[:, 1],
    color="#FFD447",
    linestyle="--",
    linewidth=2,
    alpha=0.65,
    label="Lintasan Kurva Bezier",
    zorder=4
)

# =========================================================
# 8. TITIK KONTROL BEZIER
# =========================================================

ax.scatter(
    [P1[0], P2[0]],
    [P1[1], P2[1]],
    color="cyan",
    s=35,
    zorder=5
)


# =========================================================
# 9. MEMASUKKAN GAMBAR RUDAL
# =========================================================

initial_position = bezier_curve(0)

initial_extent = [
    initial_position[0] - RUDAL_WIDTH/2,
    initial_position[0] + RUDAL_WIDTH/2,
    initial_position[1] - RUDAL_HEIGHT/2,
    initial_position[1] + RUDAL_HEIGHT/2
]

rudal = ax.imshow(
    rudal_img,
    extent=initial_extent,
    aspect="auto",
    zorder=10
)


# =========================================================
# 10. INFORMASI ANIMASI
# =========================================================

status = ax.text(
    6,
    9.4,
    "",
    ha="center",
    va="center",
    fontsize=11,
    fontweight="bold",
    color="#FFD447",
    zorder=20
)

info = ax.text(
    6,
    8.9,
    "",
    ha="center",
    va="center",
    fontsize=9,
    color="white",
    zorder=20
)


# =========================================================
# 11. FUNGSI UPDATE ANIMASI
# =========================================================

def update(frame):

    # Normalisasi waktu
    t = frame / (TOTAL_FRAMES - 1)

    # -----------------------------------------------------
    # A. TRANSLASI MENGIKUTI KURVA BEZIER
    # -----------------------------------------------------

    position = bezier_curve(t)

    x_position = position[0]
    y_position = position[1]

    # -----------------------------------------------------
    # B. ROTASI BERDASARKAN ARAH LINTASAN
    # -----------------------------------------------------

    direction = bezier_derivative(t)

    # Sudut arah gerakan terhadap sumbu X
    tangent_angle = np.degrees(
        np.arctan2(direction[1], direction[0])
    )

    # Gambar rudal diasumsikan hidungnya menghadap ke atas.
    # Sudut -90 derajat menyesuaikan arah gambar ke tangent.
    rotation_angle = tangent_angle - 90

    # -----------------------------------------------------
    # C. SCALING OBJEK
    # -----------------------------------------------------

    scale = 1.0 + 0.08 * np.sin(np.pi * t)

    current_width = RUDAL_WIDTH * scale
    current_height = RUDAL_HEIGHT * scale

    # -----------------------------------------------------
    # D. MEMPERBARUI POSISI GAMBAR
    # -----------------------------------------------------

    extent = [
        x_position - current_width / 2,
        x_position + current_width / 2,
        y_position - current_height / 2,
        y_position + current_height / 2
    ]

    rudal.set_extent(extent)

    # -----------------------------------------------------
    # E. ROTASI TERHADAP TITIK PUSAT RUDAL
    # -----------------------------------------------------

    transform = (
        Affine2D()
        .rotate_deg_around(
            x_position,
            y_position,
            rotation_angle
        )
        + ax.transData
    )

    rudal.set_transform(transform)

    return [rudal, status, info]


# =========================================================
# 12. MEMBUAT ANIMASI
# =========================================================

ani = animation.FuncAnimation(
    fig,
    update,
    frames=TOTAL_FRAMES,
    interval=1000/FPS,
    blit=False,
    repeat=True
)


# # =========================================================
# # 13. MENYIMPAN GIF DAN PNG
# # =========================================================
#
# plt.tight_layout(rect=[0, 0, 1, 0.92])
#
# gif_path = OUTPUT_DIR / "Animasi_Rudal_Kurva.gif"
# png_path = OUTPUT_DIR / "Preview_Rudal_Kurva.png"
#
# ani.save(
#     gif_path,
#     writer=animation.PillowWriter(fps=FPS)
# )
#
# update(40)
#
# fig.savefig(
#     png_path,
#     dpi=150,
#     bbox_inches="tight"
# )
#
# print("====================================")
# print("ANIMASI RUDAL BERHASIL DIBUAT")
# print("====================================")
# print("GIF:", gif_path)
# print("PNG:", png_path)

plt.show()
