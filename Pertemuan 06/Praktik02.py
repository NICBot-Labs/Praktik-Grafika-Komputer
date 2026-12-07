
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from matplotlib.patches import Polygon

# ==========================================
# 1. KOORDINAT OBJEK RUMAH
# ==========================================

atap = [(2, 3), (5, 5), (8, 3)]

dinding = [
    (2.7, 0), (7, 0),
    (7, 3), (2.7, 3)
]

atap_samping = [
    (7, 2.5), (10, 1.7), (7, 1.7)
]

dinding_samping = [
    (8.8, 0), (9.35, 0),
    (9.35, 1.7), (8.8, 1.7)
]

pintu = [
    (4.3, 0), (5.5, 0),
    (5.5, 1.3), (4.3, 1.3)
]

jendela_kiri = [
    (3.3, 0.5), (4, 0.5),
    (4, 1.4), (3.3, 1.4)
]

jendela_kanan = [
    (6, 0.5), (6.7, 0.5),
    (6.7, 1.4), (6, 1.4)
]

# ==========================================
# 2. MENGGABUNGKAN KOMPONEN RUMAH
# ==========================================

objek = [
    (dinding, '#c6d0d8'),
    (dinding_samping, '#c6d0d8'),
    (atap, '#ad7b00'),
    (atap_samping, '#ad7b00'),
    (pintu, '#ffbd59'),
    (jendela_kiri, 'white'),
    (jendela_kanan, 'white')
]

# ==========================================
# 3. MATRIKS TRANSFORMASI HOMOGEN
# ==========================================

# Matriks Scaling
def matriks_scaling(s):

    return np.array([
        [s, 0, 0],
        [0, s, 0],
        [0, 0, 1]
    ])


# Matriks Rotasi
def matriks_rotasi(sudut):

    rad = np.radians(sudut)

    return np.array([
        [np.cos(rad), -np.sin(rad), 0],
        [np.sin(rad),  np.cos(rad), 0],
        [0, 0, 1]
    ])


# Matriks Translasi
def matriks_translasi(tx, ty):

    return np.array([
        [1, 0, tx],
        [0, 1, ty],
        [0, 0, 1]
    ])


# ==========================================
# 4. FUNGSI TRANSFORMASI TITIK
# ==========================================

def transformasi(titik, S, R, T):

    titik = np.array(titik)

    # Mengubah koordinat menjadi homogen
    titik_homogen = np.column_stack((
        titik,
        np.ones(len(titik))
    ))

    # Scaling -> Rotasi -> Translasi
    hasil = (T @ R @ S @ titik_homogen.T).T

    return hasil[:, :2]


# ==========================================
# 5. MEMBUAT FIGURE ANIMASI
# ==========================================

fig, ax = plt.subplots(figsize=(10, 7))

ax.set_xlim(-1, 13)
ax.set_ylim(-1, 10)

ax.set_aspect('equal')

ax.set_xticks(np.arange(-1, 14, 1))
ax.set_yticks(np.arange(-1, 11, 1))

ax.grid(True, alpha=0.4)

ax.set_xlabel('Koordinat X')
ax.set_ylabel('Koordinat Y')

ax.set_title(
    'ANIMASI TRANSFORMASI GEOMETRI RUMAH',
    fontsize=14,
    fontweight='bold'
)

# ==========================================
# 6. MEMBUAT POLIGON RUMAH
# ==========================================

poligon = []

for titik, warna in objek:

    p = Polygon(
        titik,
        closed=True,
        facecolor=warna,
        edgecolor='black',
        linewidth=1.5
    )

    ax.add_patch(p)
    poligon.append(p)


# Informasi transformasi
info = ax.text(
    0.02, 0.96,
    '',
    transform=ax.transAxes,
    fontsize=11,
    fontweight='bold',
    verticalalignment='top',
    bbox=dict(
        facecolor='white',
        alpha=0.8
    )
)


# ==========================================
# 7. FUNGSI UPDATE ANIMASI
# ==========================================

def update(frame):

    # --------------------------------------
    # TAHAP 1: SCALING
    # --------------------------------------

    if frame <= 20:

        skala = 1 - (0.2 * frame / 20)

        sudut = 0
        tx = 0
        ty = 0

        keterangan = 'SCALING: 0.8x'

    # --------------------------------------
    # TAHAP 2: ROTASI
    # --------------------------------------

    elif frame <= 40:

        skala = 0.8

        sudut = 30 * (frame - 20) / 20

        tx = 0
        ty = 0

        keterangan = 'ROTASI: 30 Derajat'

    # --------------------------------------
    # TAHAP 3: TRANSLASI
    # --------------------------------------

    else:

        skala = 0.8
        sudut = 30

        tx = 3 * min((frame - 40) / 20, 1)
        ty = 1 * min((frame - 40) / 20, 1)

        keterangan = 'TRANSLASI: (+3, +1)'

    # Membuat matriks transformasi
    S = matriks_scaling(skala)
    R = matriks_rotasi(sudut)
    T = matriks_translasi(tx, ty)

    # Menerapkan transformasi ke seluruh komponen rumah
    for i, (titik, warna) in enumerate(objek):

        hasil = transformasi(titik, S, R, T)

        poligon[i].set_xy(hasil)

    # Menampilkan informasi animasi
    info.set_text(
        f'Frame: {frame}\n'
        f'{keterangan}\n'
        f'Scaling: {skala:.2f}\n'
        f'Rotasi: {sudut:.1f} Derajat\n'
        f'Translasi: ({tx:.1f}, {ty:.1f})'
    )

    return poligon + [info]


# ==========================================
# 8. MENJALANKAN ANIMASI
# ==========================================

ani = animation.FuncAnimation(
    fig,
    update,
    frames=70,
    interval=50,
    blit=True,
    repeat=True
)

plt.tight_layout()
plt.show()
