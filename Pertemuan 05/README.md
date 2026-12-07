# Praktikum Pertemuan 5: Algoritma Pembentukan Lingkaran dan Poligon

## Praktikum & Tugas: Algoritma Midpoint untuk Lingkaran

**Kode:** [`Praktikum Lingkaran & Tugas Lingkaran.py`](./Praktikum%20Lingkaran%20%26%20Tugas%20Lingkaran.py)

- Program menggunakan algoritma Midpoint Circle untuk menggambar lingkaran dengan jari-jari `r = 7` dan pusat `(0, 0)`.
- Nilai awal ditetapkan `x = 0`, `y = r`, dan parameter keputusan `d = 1 - r`.
- Selama `x <= y`, setiap titik dipetakan ke delapan oktan menggunakan simetri lingkaran (`(±x, ±y)` dan `(±y, ±x)`), sehingga cukup menghitung satu oktan.
- Nilai `d` diperbarui dengan `d + 2x + 3` jika `d < 0`, atau `d + 2(x - y) + 5` jika tidak, lalu `y` dikurangi satu.
- Hasil digambar sebagai kumpulan titik merah dengan skala sumbu X dan Y yang sama (`axis('equal')`) dan disimpan sebagai `Hasil Praktik/Praktikum & Tugas Lingkarann.png`.

**Hasil Praktikum**

![Lingkaran Midpoint](./Hasil%20Praktik/Praktikum%20%26%20Tugas%20Lingkarann.png)

## Praktikum: Menggambar Poligon

**Kode:** [`Praktikum Poligon.py`](./Praktikum%20Poligon.py)

- Poligon segi lima dibentuk dari daftar vertex `(1,1)`, `(4,1)`, `(5,3)`, `(3,5)`, dan `(1,3)`.
- Daftar vertex ditutup kembali dengan vertex pertama agar garis poligon tersambung sempurna.
- Koordinat X dan Y dipisahkan, lalu digambar dengan `plt.plot` bermarker titik dan diberi isian warna `lightskyblue` menggunakan `plt.fill`.
- Batas sumbu diatur `0–6` pada X dan Y, grid diaktifkan, dan aspek rasio dibuat sama.
- Hasil disimpan sebagai `Hasil Praktik/praktikum_poligon.png`.

**Hasil Praktikum**

![Poligon Segi Lima](./Hasil%20Praktik/praktikum_poligon.png)

## Tugas Praktikum: Menggambar Beberapa Poligon

**Kode:** [`Tugas Praktikum Poligon.py`](./Tugas%20Praktikum%20Poligon.py)

- Program menggambar tiga poligon sekaligus dalam satu baris subplot (`1 x 3`): segitiga, persegi, dan segi lima.
- Setiap poligon didefinisikan sebagai daftar vertex yang sudah ditutup kembali ke titik awal.
- Fungsi `gambar_poligon(ax, titik, judul, warna)` menggambar garis poligon bermarker titik, mengisi area dengan warna tertentu, serta mengatur judul, label sumbu, grid, dan batas `0–6`.
- Warna isian berbeda untuk tiap bentuk: kuning (segitiga), biru muda (persegi), dan hijau muda (segi lima).
- Hasil disimpan sebagai `Hasil Praktik/Tugas Praktikum poligon.png`.

**Hasil Tugas Praktikum**

![Tugas Praktikum Poligon](./Hasil%20Praktik/Tugas%20Praktikum%20poligon.png)
