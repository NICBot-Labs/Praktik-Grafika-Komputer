
import matplotlib.pyplot as plt

# Daftar titik (vertex) poligon segi-lima
vertex = [(1, 1), (4, 1), (5, 3), (3, 5), (1, 3)]

# Pisahkan koordinat x dan y
x = [p[0] for p in vertex + [vertex[0]]]
y = [p[1] for p in vertex + [vertex[0]]]

# Membuat gambar poligon
plt.figure(figsize=(6, 5))

# Garis poligon
plt.plot(x, y, 'b-', marker='o', lw=2)

# Mengisi area poligon
plt.fill(x, y, 'lightskyblue', alpha=0.4)

# Pengaturan grafik
plt.xlim(0, 6)
plt.ylim(0, 6)
plt.grid(True)
plt.gca().set_aspect('equal')

# Judul dan label sumbu
plt.title('Poligon (Segi-Lima)')
plt.xlabel('X')
plt.ylabel('Y')

plt.savefig("Hasil Praktik/praktikum_poligon.png", dpi=300)
plt.show()

# Menampilkan gambar
plt.show()
