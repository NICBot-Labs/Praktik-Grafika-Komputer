
import matplotlib.pyplot as plt
segitiga = [(1, 1), (3, 5), (5, 1), (1, 1)]
persegi = [(1, 1), (1, 5), (5, 5), (5, 1), (1, 1)]

segilima = [
    (3, 5), (5, 3), (4, 1),
    (2, 1), (1, 3), (3, 5)
]

# 2. Fungsi menggambar poligon
def gambar_poligon(ax, titik, judul, warna):
    x = [p[0] for p in titik]
    y = [p[1] for p in titik]
    # Menggambar garis dan vertex
    ax.plot(x, y, color='blue',
            marker='o', linewidth=2)
    # Mengisi area poligon
    ax.fill(x, y, color=warna, alpha=0.5)
    # Pengaturan grafik
    ax.set_title(judul)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.grid(True)
    ax.set_aspect('equal')
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 6)

fig, axes = plt.subplots(1, 3, figsize=(13, 5))
gambar_poligon(axes[0], segitiga,
               "Segitiga", "yellow")
gambar_poligon(axes[1], persegi,
               "Persegi", "lightblue")
gambar_poligon(axes[2], segilima,
               "Segi Lima", "lightgreen")
plt.suptitle("Tugas Praktikum Menggambar Poligon",
             fontsize=14)

plt.tight_layout()

plt.savefig("Hasil Praktik/Tugas Praktikum poligon.png", dpi=300)
plt.show()
