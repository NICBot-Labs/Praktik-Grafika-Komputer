# Praktikum Pertemuan 3: Visualisasi Grafika 2D dengan Matplotlib

## Tugas 1: Menggambar Titik Koordinat

**Kode:** [`Tugas 01.py`](./Tugas%2001.py)

- Data titik disimpan dalam list `titik` dengan format `(x, y, label, warna)`.
- Koordinat `x`, `y`, label, dan warna dipisahkan menggunakan list comprehension.
- `plt.scatter()` digunakan untuk menggambar titik dengan warna yang berbeda-beda.
- `plt.annotate()` menambahkan keterangan nama dan koordinat di samping setiap titik.
- `plt.xlim()`, `plt.ylim()`, dan `plt.xticks()`/`plt.yticks()` mengatur batas serta skala sumbu.
- `plt.grid()` menampilkan garis bantu agar posisi titik lebih mudah dibaca.

**Hasil Praktikum 1**

![Hasil Praktikum 1](./Hasil%20Praktik/Hasil%20Praktik%20-%20Tugas%201.jpg)

## Tugas 2: Visualisasi Poligon

**Kode:** [`Tugas 02.py`](./Tugas%2002.py)

- Setiap poligon didefinisikan melalui daftar koordinat titik sudutnya.
- Fungsi `get_xy()` memisahkan koordinat `x` dan `y` dari setiap titik.
- `plt.fill()` digunakan untuk mengisi bagian dalam poligon dengan warna tertentu.
- `plt.plot()` menggambar garis tepi poligon, kemudian menambahkan kembali titik pertama di akhir agar bentuk tertutup.
- `plt.text()` memberi keterangan nama bangun pada area grafik.

**Hasil Praktikum 2**

![Hasil Praktikum 2](./Hasil%20Praktik/Hasil%20Praktik%20-%20Tugas%202.jpg)

## Tugas 3: Komposisi Objek Rumah dan Pohon

**Kode:** [`Tugas 03.py`](./Tugas%2003.py)

- Objek rumah dan pohon dibentuk dari beberapa poligon yang disusun berdasarkan koordinat.
- Fungsi `gambar_poligon()` digunakan agar proses menggambar setiap bentuk lebih ringkas dan dapat digunakan berulang.
- Batang pohon dibuat dengan poligon persegi panjang, sedangkan daun pohon dibuat menyerupai lingkaran menggunakan perhitungan `np.cos()` dan `np.sin()`.
- Bagian rumah terdiri dari atap, dinding, atap samping, dinding samping, pintu, dan dua jendela.
- `MultipleLocator(0.5)` digunakan untuk menambahkan grid minor setiap 0,5 satuan sehingga posisi objek lebih mudah diamati.

**Hasil Praktikum 3**

![Hasil Praktikum 3](./Hasil%20Praktik/Hasil%20Praktik%20-%20Tugas%203.jpg)

