# Praktikum Pertemuan 8: Material, Pencahayaan, dan Texture Mapping 3D

Praktikum ini menggunakan `pygame` sebagai pengelola jendela/event dan `PyOpenGL` untuk merender objek 3D. Instalasi dependensi:

```bash
python -m pip install pygame PyOpenGL
```

## Praktikum 1: Material dan Warna Objek

**Kode:** [`Praktikum 01.py`](./Praktikum%2001.py)

**Penjelasan Kode:**

- `inisialisasi()` membuat jendela OpenGL `1000 x 500`, mengaktifkan `GL_DEPTH_TEST`, `GL_LIGHTING`, `GL_LIGHT0`, `GL_NORMALIZE`, dan `GL_BLEND` dengan `glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)` agar objek transparan bisa dirender.
- Kamera diatur dengan `gluPerspective(30, ...)` lalu `gluLookAt(0, 3.5, 11, 0, 0.6, 0, ...)`, dan satu lampu `GL_LIGHT0` diberi posisi, `DIFFUSE`, serta `SPECULAR` bernilai putih.
- Fungsi `hsv(h, s, v)` mengubah warna HSV (hue 0–360) menjadi RGB memakai `colorsys.hsv_to_rgb`, sehingga warna objek mudah diatur.
- Fungsi `material(...)` mengisi parameter material OpenGL: `GL_AMBIENT`, `GL_DIFFUSE`, `GL_SPECULAR`, dan `GL_SHININESS`. Nilai `ambient` memperlembut bayangan dan `alpha` dipakai untuk transparansi.
- Objek geometris dibuat dengan `gluSphere` (bola), `GL_QUADS` untuk kubus, sedangkan `silinder` dan `kerucut` memakai `gluCylinder` + `gluDisk` yang diputar `-90°` pada sumbu X agar berdiri tegak.
- `lantai()` menggambar bidang datar abu-abu melalui `GL_QUADS` dengan normal menghadap ke atas `(0, 1, 0)`.
- `gambar_scene()` menampilkan lima variasi material:
  - Bola plastik matte: `specular` sangat kecil (`0.05`) dan `shininess` rendah (`5`).
  - Bola logam: `diffuse` rendah (`0.45`) tetapi `specular` tinggi (`0.95`) dan `shininess` `90`.
  - Silinder kayu: `diffuse` penuh dan tanpa `specular`, sehingga hanya bergantung pada warna diffuse.
  - Kerucut plastik glossy: `specular` `0.8` dengan `shininess` `60`.
  - Kubus kaca transparan (`alpha = 0.35`) digambar paling akhir dengan `glDepthMask(GL_FALSE)` lalu dirender dua kali menggunakan `GL_CULL_FACE` (sisi belakang dahulu, kemudian sisi depan) supaya efek tembus pandang terlihat benar.
- `simpan_screenshot()` membaca buffer layar dengan `glReadPixels`, membalik gambar secara vertikal lewat `pygame.transform.flip`, lalu menyimpannya ke `Hasil Praktik/Praktik 01.png`.
- Loop utama menangani `QUIT`/`ESC` untuk keluar dan tombol `S` untuk menyimpan screenshot.

**Hasil Praktikum 1**

![Praktik 01 - Material dan Warna Objek](./Hasil%20Praktik/Praktik%2001.png)

## Praktikum 2: Texture Mapping pada Objek 3D

**Kode:** [`Praktikum 02.py`](./Praktikum%2002.py)

**Penjelasan Kode:**

- `FILE_TEKSTUR` memetakan nama tekstur ke file gambar, yaitu `tekstur kayu.jpg`, `tekstur batu bata.jpg`, `tekstur batu.jpg`, dan `tekstur kain.jpg` di folder `assets`.
- `buat_tekstur()` memuat gambar dengan `pygame.image.load`, memperbesar ke `512 x 512`, lalu mengambil data piksel memakai `pygame.image.tostring(gambar, "RGB", True)` (parameter `True` membalik gambar agar orientasi UV benar di OpenGL).
- Tekstur dibuat lewat `glGenTextures` dan `glTexImage2D`, dengan `GL_TEXTURE_WRAP_S/T = GL_REPEAT` serta filter `GL_LINEAR` agar hasil halus dan bisa diulang.
- `vertex(u, v, normal, posisi)` menjadi pembantu untuk mengirim koordinat tekstur (`glTexCoord2f`), normal (`glNormal3f`), dan posisi (`glVertex3f`) sekaligus.
- Bentuk objek dibangun manual dengan UV:
  - `kubus()`: enam sisi `GL_QUADS`, tiap sisi memakai UV `(0,0)`, `(1,0)`, `(1,1)`, `(0,1)`.
  - `bola()`: `GL_QUAD_STRIP` per tumpukan, UV dihitung dari indeks bujur/lintang.
  - `silinder()`: selimut memakai `GL_QUAD_STRIP` dengan tekstur diulang tiga kali, lalu tutup atas berupa `GL_POLYGON`.
  - `kerucut()`: `GL_TRIANGLES`, normal dihitung dari kemiringan sisi.
- `gambar_objek()` memakai `glTranslatef`, `glRotatef`, dan `glBindTexture` untuk memilih tekstur lalu menggambar bentuk pada posisinya.
- `gambar_scene()` menampilkan empat objek berjajar: kubus kayu, bola bata, silinder batu, dan kerucut kain.
- Material diset putih `(1, 1, 1, 1)` agar warna asli tekstur tidak berubah oleh pencahayaan.
- `simpan_screenshot()` menyimpan hasil ke `Hasil Praktik/Praktikum 02.png`. Loop utama mendukung tombol `SPASI` untuk memutar objek, `S` untuk screenshot, dan `ESC` untuk keluar.

**Hasil Praktikum 2**

![Praktikum 02 - Texture Mapping](./Hasil%20Praktik/Praktikum%2002.png)

## Mini Project: Showcase Material dan Tekstur (Kursi Taman + Meja)

**Kode:** [`Miniproject.py`](./Miniproject.py)

**Penjelasan Kode:**

- `FILE_KURSI` dan `FILE_MEJA` menunjuk ke `assets/Object 3D Models/Kursi Taman.obj` dan `Meja.obj`. `FILE_TEKSTUR` mendata delapan tekstur (`kayu`, `batu`, `bata`, `kain`, `marmer`, `kainLemek`, `lempung`, `rumput`) yang semuanya dimuat ke `TEKSTUR`.
- `baca_obj()` membaca file OBJ baris per baris: `v` (vertex), `vt` (UV), `vn` (normal), `usemtl` (nama material), dan `f` (face). Face disimpan per material agar tiap bagian model bisa diberi material berbeda, dan indeks negatif (relatif terhadap akhir daftar) juga ditangani.
- `buat_model()` menyusun semua face ke dalam satu display list (`glGenLists`/`glNewList`) agar render berulang menjadi cepat. Material tiap bagian diatur oleh `material(**bagian.get(nama, bawaan))`.
- `material()` memilih tekstur lewat `glBindTexture` dan mengatur `GL_AMBIENT_AND_DIFFUSE`, `GL_SPECULAR`, serta `GL_SHININESS`; tekstur `None` memakai tekstur putih 1x1 sehingga objek tampil dengan warna material saja.
- Konfigurasi material per bagian:
  - `BAGIAN_KURSI`: `lambert2SG` (dudukan) memakai tekstur `kayu` dengan `specular` rendah, sedangkan `blinn1SG` (rangka) memakai warna logam `(0.30, 0.32, 0.35)` dengan `specular` tinggi `0.85` dan `shininess` `80`.
  - `BAGIAN_MEJA`: material `wire_255255255` memakai tekstur `marmer`.
- `ukuran_meja()` menghitung lebar, kedalaman, dan tinggi meja setelah diskalakan `SKALA_MEJA = 7.0`, sekaligus menghitung `geser` agar meja berada di tengah dan menapak di lantai. `POSISI_MEJA = (0, 0, 6.5)` menempatkan meja di depan kursi.
- Objek geometris tambahan dibuat sendiri:
  - `putar_profil()` membentuk benda putar (surface of revolution) dari daftar `(radius, tinggi)` memakai `GL_QUAD_STRIP`; dipakai untuk vas dan cangkir.
  - `bola()` membuat bola dengan UV lengkap dan alas di `y = 0`; `kubus()` membuat kubus bertekstur dengan alas di `y = 0`.
  - `pegangan()` membuat pegangan cangkir setengah torus, `bidang()` membuat bidang datar yang dibagi rapat agar pencahayaan halus, dan `taplak()` membuat kain bergelombang dengan normal miring.
- Kumpulan objek pada meja (`ISI_MEJA`): kotak kayu, vas keramik glossy berisi daun, bola lempung, bola logam, cangkir plastik merah berisi kopi, dan gelas kaca transparan (digambar terakhir).
  - `bola_logam()` memakai `GL_SPHERE_MAP` (`GL_TEXTURE_GEN_S/T`) untuk memantulkan tekstur lingkungan buatan dari `gambar_lingkungan()`.
  - `gelas_kaca()` memakai `alpha = 0.28`, `glDepthMask(GL_FALSE)`, dan `GL_CULL_FACE` dua sisi agar transparan dan tembus pandang.
  - `bayangan()` menggambar bayangan lembut gelap memakai `GL_TRIANGLE_FAN` dengan warna ber-alpha.
- `gambar_lingkungan_scene()` membuat lantai bertekstur `rumput` dan dinding bertekstur `bata` yang dibagi menjadi banyak kotak agar cahaya tampak halus.
- `gambar_scene()` mengatur kamera berdasarkan ukuran meja dan nilai `zoom`, memasang dua lampu (`GL_LIGHT0` hangat dan `GL_LIGHT1` kebiruan), lalu menggambar lingkungan, kursi, meja, taplak, dan semua objek di atas meja. Seluruh kelompok diputar bersama berdasarkan `sudut` dengan poros di pusat meja.
- Label objek dihitung posisi layarnya memakai `gluProject` (menggabungkan matriks modelview, proyeksi, dan viewport), lalu `gambar_label()` menggambarnya dengan `glDrawPixels` menggunakan font `pygame`.
- `inisialisasi()` mengaktifkan depth test, tekstur, dua lampu, normalisasi, blending, `GL_LIGHT_MODEL_TWO_SIDE`, dan `GL_SEPARATE_SPECULAR_COLOR` agar kilap tetap terlihat di atas tekstur. Antialiasing memakai multisample 4x dengan fallback bila tidak didukung.
- Kontrol: panah kiri/kanan untuk memutar (dibatasi `-60°` sampai `60°`), panah atas/bawah untuk zoom (`0.6`–`1.6`), `L` untuk menampilkan/menyembunyikan label, `S` untuk screenshot, dan `ESC` untuk keluar. Screenshot otomatis disimpan ke `Hasil Praktik/Mini project.png` saat program dijalankan.

**Hasil Mini Project**

![Mini Project - Showcase Material dan Tekstur](./Hasil%20Praktik/Mini%20project.png)
