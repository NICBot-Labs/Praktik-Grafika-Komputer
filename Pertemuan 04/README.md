# Praktikum Pertemuan 4: Algoritma Pembentukan Garis Digital

## Tugas 1: Algoritma DDA

**Kode:** [`Algoritma DDA.py`](./Algoritma%20DDA.py)

**Penjelasan:**

- Algoritma DDA menghitung selisih koordinat `dx` dan `dy` dari dua titik.
- Jumlah langkah (`steps`) ditentukan dari nilai terbesar antara `|dx|` dan `|dy|`.
- Nilai penambahan `x_inc` dan `y_inc` dihitung dengan membagi `dx` dan `dy` dengan `steps`.
- Setiap langkah menghasilkan koordinat piksel dengan membulatkan nilai `x` dan `y` menggunakan `round()`.
- Program mengukur waktu komputasi dengan menjalankan fungsi sebanyak 10.000 kali menggunakan `time.perf_counter()`.
- Hasil divisualisasikan dengan garis ideal berwarna biru dan piksel hasil DDA berupa kotak merah.

**Hasil Praktikum 1**

![Hasil Praktikum 1](./Hasil%20Praktik/Hasil%20Praktik%20-%20Algoridma%20DDA.jpg)

## Tugas 2: Algoritma Bresenham

**Kode:** [`Algoridma Bresenhem.py`](./Algoridma%20Bresenhem.py)

**Penjelasan:**

- Algoritma Bresenham menentukan piksel berikutnya menggunakan perhitungan bilangan bulat tanpa pembagian floating point.
- Nilai `dx` dan `dy` dihitung dalam bentuk nilai absolut, sedangkan `sx` dan `sy` menentukan arah gerakan piksel.
- Jika `dx > dy`, perulangan utama bergerak pada sumbu X; sebaliknya, perulangan bergerak pada sumbu Y.
- Variabel `p` merupakan parameter keputusan yang menentukan apakah posisi piksel perlu digeser ke arah sumbu lainnya.
- Program juga mengukur waktu komputasi sebanyak 10.000 pengujian.
- Hasil divisualisasikan dengan garis ideal berwarna biru dan piksel hasil Bresenham berupa kotak merah.

**Hasil Praktikum 2**

![Hasil Praktikum 2](./Hasil%20Praktik/Hasil%20Praktik%20-%20Algoridma%20Bresenhem.jpg)

