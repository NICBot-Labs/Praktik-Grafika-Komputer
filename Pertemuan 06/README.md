# Praktikum Pertemuan 6: Animasi Grafika 2D

**Mata Kuliah:** Grafika Komputer

## Daftar Isi

- [Tujuan Praktikum](#tujuan-praktikum)
- [Praktik 1: Animasi Translasi dan Rotasi](#praktik-1-animasi-translasi-dan-rotasi)
- [Praktik 2: Animasi Transformasi Geometri Rumah](#praktik-2-animasi-transformasi-geometri-rumah)
- [Mini Project: Animasi Rudal dengan Kurva Bezier](#mini-project-animasi-rudal-dengan-kurva-bezier)
- [Cara Menjalankan Program](#cara-menjalankan-program)
- [Kesimpulan](#kesimpulan)

---

## Tujuan Praktikum

1. Memahami pembuatan animasi 2D menggunakan `matplotlib.animation.FuncAnimation`.
2. Mengimplementasikan animasi translasi dan rotasi pada objek.
3. Menerapkan transformasi geometri (scaling, rotasi, dan translasi) pada objek rumah.
4. Membuat animasi objek yang bergerak mengikuti kurva Bezier.
5. Menyimpan hasil animasi ke dalam file GIF menggunakan `PillowWriter`.

---

## Praktik 1: Animasi Translasi dan Rotasi

**Kode:** [`Praktik01.py`](./Praktik01.py)

**Penjelasan:**

- Program membuat dua objek animasi, yaitu bola yang bergerak secara translasi dan roda yang berputar (rotasi).
- Bola bergerak horizontal berdasarkan nilai `frame` dikalikan `kecepatan_translasi`.
- Roda terdiri dari lingkaran luar dan 6 ruji yang diputar menggunakan sudut `theta`.
- `FuncAnimation` digunakan untuk memperbarui posisi bola dan rotasi roda pada setiap frame.
- Animasi disimpan menjadi GIF melalui `animation.PillowWriter` dengan 100 frame dan 30 FPS.

**Hasil Praktik 1**

![Animasi Translasi dan Rotasi](./Output/Animasi_Translasi_Rotasi.gif)

File hasil: `Output/Animasi_Translasi_Rotasi.gif`

---

## Praktik 2: Animasi Transformasi Geometri Rumah

**Kode:** [`Praktik02.py`](./Praktik02.py)

**Penjelasan:**

- Objek rumah dibentuk dari beberapa poligon, yaitu dinding, atap, pintu, jendela, serta bagian samping rumah.
- Program menggunakan matriks transformasi homogen untuk melakukan scaling, rotasi, dan translasi.
- Animasi dibagi menjadi tiga tahap:
  - Frame 0–20: scaling dari ukuran awal menjadi 0,8 kali.
  - Frame 21–40: rotasi hingga 30 derajat.
  - Frame 41–69: translasi sebesar (+3, +1).
- Keterangan tahap transformasi ditampilkan pada area grafik melalui objek teks `info`.
- Hasil animasi disimpan sebagai GIF dengan 70 frame dan 20 FPS.

**Hasil Praktik 2**

![Animasi Transformasi Geometri Rumah](./Output/Animasi_Transformasi_Rumah.gif)

File hasil: `Output/Animasi_Transformasi_Rumah.gif`

---

## Mini Project: Animasi Rudal dengan Kurva Bezier

**Kode:** [`Mini Project.py`](./Mini%20Project.py)

**Penjelasan:**

- Mini project membuat animasi rudal yang bergerak mengikuti kurva Bezier kubik dengan empat titik kontrol `P0`, `P1`, `P2`, dan `P3`.
- Fungsi `bezier_curve(t)` menghitung posisi rudal, sedangkan `bezier_derivative(t)` digunakan untuk menentukan arah hadap rudal.
- Posisi dan rotasi rudal diperbarui setiap frame menggunakan `Affine2D().rotate_deg_around()`.
- Latar animasi dilengkapi bintang, tanah, jalur kurva Bezier, serta informasi posisi dan rotasi rudal.
- Gambar `asset/rudal.png` diperkecil menjadi 192 × 192 piksel saat dimuat agar proses pembuatan GIF lebih cepat.
- Animasi berdurasi 10 detik dengan 15 FPS (150 frame) dan disimpan sebagai GIF. Program juga menyimpan gambar preview dalam format PNG.

**Hasil Mini Project**

![Animasi Rudal dengan Kurva Bezier](./Output/Animasi_Rudal_Kurva.gif)

Preview hasil animasi:

![Preview Animasi Rudal](./Output/Preview_Rudal_Kurva.png)

File hasil:

- `Output/Animasi_Rudal_Kurva.gif`
- `Output/Preview_Rudal_Kurva.png`

---

## Cara Menjalankan Program

1. Pastikan Python 3 sudah terpasang.
2. Install library yang dibutuhkan:

```bash
pip install matplotlib numpy pillow
```

3. Buka terminal pada folder `Pertemuan 06`, lalu jalankan program:

```bash
python Praktik01.py
python Praktik02.py
python "Mini Project.py"
```

4. Setelah program selesai dijalankan, file GIF akan otomatis tersimpan di folder `Output`. Program juga akan menampilkan jendela animasi.

---

## Kesimpulan

Pada praktikum Pertemuan 6, `FuncAnimation` digunakan untuk membuat animasi 2D dengan memperbarui posisi objek pada setiap frame. Animasi translasi dan rotasi dapat dibuat dengan mengubah koordinat objek, sedangkan transformasi geometri yang lebih kompleks dapat dilakukan menggunakan matriks scaling, rotasi, dan translasi. Mini project menunjukkan penerapan kurva Bezier untuk menghasilkan gerakan rudal yang halus dan mengikuti lintasan tertentu. Seluruh animasi berhasil disimpan dalam format GIF menggunakan `PillowWriter`.
