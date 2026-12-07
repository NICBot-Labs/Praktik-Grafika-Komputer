
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "Output"
OUTPUT_DIR.mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(8, 4))

ax.set_xlim(0, 10)
ax.set_ylim(-1, 4)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title(
    "Translasi dan Rotasi",
    fontsize=18,
    fontweight='bold',
    color='blue',
    pad=20
)

# Objek bola (translasi)
bola, = ax.plot([], [], 'o', color='red', markersize=20)

# Objek roda
theta = 0

# Koordinat lingkaran luar (100 titik)
sudut_lingkaran = np.linspace(0, 2*np.pi, 100)

# Sudut untuk 6 ruji
sudut_ruji = np.linspace(0, 2*np.pi, 7)[:-1]

# Lingkaran luar roda
roda, = ax.plot(
    [], [],
    color='gray',
    lw=6,
    solid_capstyle='round'
)

# Ruji roda
ruji = []

for i in range(6):
    garis, = ax.plot([], [], color='gray', lw=3)
    ruji.append(garis)

# Pengaturan kecepatan
kecepatan_rotasi = 5
kecepatan_translasi = 0.1

def update(frame):
    global theta

    # Translasi bola
    x = frame * kecepatan_translasi
    bola.set_data([x], [2])

    # Rotasi roda
    theta = np.deg2rad(frame * kecepatan_rotasi)

    pusat_x = 7
    pusat_y = 2
    radius = 1

    # Lingkaran luar roda
    xr = pusat_x + radius * np.cos(sudut_lingkaran + theta)
    yr = pusat_y + radius * np.sin(sudut_lingkaran + theta)

    roda.set_data(xr, yr)

    # Menggambar 6 ruji
    for i in range(6):
        x_ruji = pusat_x + radius * np.cos(sudut_ruji[i] + theta)
        y_ruji = pusat_y + radius * np.sin(sudut_ruji[i] + theta)

        ruji[i].set_data(
            [pusat_x, x_ruji],
            [pusat_y, y_ruji]
        )

    return bola, roda, *ruji

# Animasi
ani = animation.FuncAnimation(
    fig,
    update,
    frames=100,
    interval=30,
    blit=True
)

gif_path = OUTPUT_DIR / "Animasi_Translasi_Rotasi.gif"
ani.save(gif_path, writer=animation.PillowWriter(fps=30))
print("====================================")
print("ANIMASI TRANSLASI DAN ROTASI BERHASIL DIBUAT")
print("====================================")
print("GIF:", gif_path)

plt.show()
