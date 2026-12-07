# Laporan Proyek Grafika Komputer

**Nama:** M Niko Nur Cahyono
**NIM:** 2555201014
**Mata Kuliah:** Grafika Komputer (UTS)

---

## Preview Animasi

![Demo Animasi Robot Pemindah Barang](assets/demo.gif)

## Video Penjelasan & Demonstrasi

| Jenis Video | Link | Deskripsi |
|---|---|---|
| **Video Penjelasan Singkat** | [Tonton video penjelasan](ISI_LINK_VIDEO_PENJELASAN) | Penjelasan singkat mengenai konsep grafika komputer yang dipakai (algoritma DDA, Midpoint Circle, Scanline Fill, transformasi geometri), penerapan Inverse Kinematics 2D, serta alur Finite State Machine pada animasi pick & place. |
| **Video Demonstrasi Hasil** | [Tonton video demonstrasi](ISI_LINK_VIDEO_DEMONSTRASI) | Demonstrasi langsung program saat dijalankan (`python main.py`): robot mengambil kotak dari conveyor, memindahkannya ke bak truk, dan siklus berulang otomatis hingga truk penuh lalu berangkat. |

> Ganti `ISI_LINK_VIDEO_PENJELASAN` dan `ISI_LINK_VIDEO_DEMONSTRASI` dengan URL video (YouTube/Google Drive) yang sebenarnya.

---

## a. Judul Proyek

**Robot Pemindah Barang di Industri (Automated Pick & Place Robot)**
Animasi 2D berbasis Pygame yang menampilkan lengan robot industri dua segmen lengkap dengan conveyor, truk pengangkut, lampu peringatan, dan efek ambient pabrik.

---

## b. Deskripsi dan Tujuan Animasi

### Deskripsi
Proyek ini merupakan animasi simulasi sebuah lengan robot industri (robotic arm) yang bekerja secara otomatis memindahkan kotak barang dari ujung sebuah conveyor ke bak truk pengangkut. Seluruh proses berjalan tanpa interaksi pengguna (full automatic loop) selama jendela aplikasi terbuka.

Alur animasi secara berulang adalah:

1. **FEED** – Kotak barang muncul di ujung kiri conveyor dan meluncur ke titik pengambilan (*pick point*).
2. **APPROACH** – Lengan robot bergerak menuju kotak.
3. **GRIP** – Gripper menutup menjepit kotak.
4. **LIFT** – Lengan mengangkat kotak ke atas.
5. **TRANSFER** – Lengan memindahkan kotak di atas bak truk.
6. **LOWER** – Lengan menurunkan kotak ke bak truk.
7. **RELEASE** – Gripper membuka dan melepaskan kotak.
8. **RETURN** – Lengan kembali ke posisi awal (*home*).
9. **WAIT** – Menunggu truk tersedia, lalu siklus berulang.

Ketika bak truk penuh (kapasitas 6 kotak), truk otomatis berangkat meninggalkan layar, kembali kosong, dan proses pengisian dimulai lagi.

### Tujuan
- Mengimplementasikan konsep-konsep inti **grafika komputer** (algoritma raster, transformasi geometri, kurva, filling) pada sebuah studi kasus nyata.
- Mensimulasikan sistem robotika industri (pick & place) secara visual dan atraktif.
- Menerapkan **Inverse Kinematics (IK)** dua link untuk pergerakan lengan robot yang realistis.
- Membangun animasi berbasis **Finite State Machine (FSM)** dengan transisi fase yang mulus menggunakan fungsi easing.
- Menerapkan efek visual seperti cahaya berputar, refleksi lantai, dan elemen ambient untuk memperkaya tampilan.

---

## c. Konsep Grafika Komputer yang Digunakan

| Konsep | Implementasi dalam proyek |
|---|---|
| **Algoritma Garis DDA** | Menggambar garis tepi poligon, kabel, dan marka (`dda_line`). |
| **Algoritma Midpoint Circle** | Menggambar lingkaran sendi robot, roller conveyor, dan lampu (`midpoint_circle`). |
| **Scanline Polygon Fill** | Mengisi bidang poligon (pedestal, bayangan, badan link) (`scanline_fill_polygon`). |
| **Rasterisasi Piksel** | Penulisan piksel langsung ke surface lewat `put_pixel`. |
| **Sistem Koordinat 2D** | Koordinat layar dengan sumbu Y mengarah ke bawah. |
| **Transaksi Citra (Blitting)** | Menempel sprite background, kotak, dan truk dengan `pygame.blit`. |
| **Scaling Citra** | `pygame.transform.smoothscale` untuk menyesuaikan ukuran aset. |
| **Z-Order / Layering** | Urutan penggambaran dari background hingga gripper agar tampak berlapis. |
| **Kurva Bezier Kubik** | Kabel bergelantungan yang berayun (`cubic_bezier`, `sample_cubic_bezier`). |
| **Geometri Primitif** | Pembentukan poligon segmen lengan (`segment_polygon`) dan poligon-n beraturan (`make_ngon_vertices`). |
| **Interpolasi & Easing** | `lerp_point` dan `smoothstep` untuk gerak halus. |
| **Inverse Kinematics 2D** | Perhitungan sudut bahu dan siku agar ujung lengan mencapai target (`solve_ik_2d`). |
| **Animasi Berbasis Waktu** | Delta time (`dt`) agar kecepatan animasi konsisten antar frame. |

---

## d. Transformasi dan Teknik Animasi yang Diterapkan

### Transformasi Geometri
Seluruh transformasi diimplementasikan secara manual (tanpa matriks library eksternal), memperlihatkan pemahaman dasar transformasi 2D:

1. **Translasi** – `translate_point(point, tx, ty)`
   - Menggeser posisi kotak sepanjang conveyor dan memindahkan target lengan robot.
2. **Rotasi** – `rotate_point(point, angle, pivot)`
   - Memutar berkas cahaya lampu peringatan, bilah kipas blower, dan bagian gripper.
3. **Scaling** – `scale_point(point, sx, sy, pivot)`
   - Memperbesar/mengecilkan efek glow lampu, dan memampatkan refleksi cahaya di lantai.
4. **Refleksi (Pencerminan)** – `reflect_point(point, axis, origin)`
   - Menghasilkan bayangan/refleksi berkas cahaya pada lantai.

### Teknik Animasi
- **Finite State Machine (FSM)** – Animasi pick & place dikendalikan oleh state `FEED → APPROACH → GRIP → LIFT → TRANSFER → LOWER → RELEASE → RETURN → WAIT`, masing-masing dengan durasi fase tersendiri (`PHASE_DURATIONS`).
- **FSM Truk** – `PARKED → LEAVING → AWAY → RETURNING → PARKED` untuk siklus keberangkatan/kedatangan truk.
- **Inverse Kinematics 2-Link** – `solve_ik_2d` menghitung `theta1` (bahu) dan `theta2` (siku) menggunakan aturan kosinus dengan solusi *elbow-up*.
- **Easing Smoothstep** – `smoothstep(t) = t²(3 − 2t)` membuat gerakan lengan akselerasi/deakselerasi sehingga tidak tersentak.
- **Linear Interpolation (Lerp)** – `lerp_point` untuk posisi antar titik dan detail internal link.
- **Delta Time Animation** – Semua pergerakan dikalikan `dt` (detik) agar frame-rate independent, dibatasi `min(dt, 0.05)`.
- **Animasi Prosedural Berbasis Waktu** – Rotasi kipas (`t * 2.6`), ayunan kabel (`sin(t * 1.3)`), denyut lampu (`sin(t * 5.0)`), dan putaran berkas cahaya (`t * 3.0`).
- **Conveyor Scrolling** – Offset pola roller digeser modular (`offset % 42`) agar tampak bergerak kontinu.
- **Gripper Open/Close** – Nilai `gripper_gap` dianimasikan antara 46 px (terbuka) dan 19 px (tertutup).

---

## e. Library yang Digunakan

| Library | Kegunaan |
|---|---|
| **pygame** | Library utama grafika 2D: window, surface, rendering (blit, draw), event loop, clock/FPS, dan pemuatan gambar. |
| **math** (Python standard library) | Fungsi trigonometri (`sin`, `cos`, `atan2`, `acos`), `hypot`, `floor`, `ceil`, dan konstanta `pi` untuk transformasi, IK, dan kurva. |
| **dataclasses** (Python standard library) | Struktur data bersih untuk `Assets`, `RobotState`, `ConveyorState`, `TruckState`, dan `Controller`. |
| **pathlib.Path** (Python standard library) | Manajemen path aset yang portabel (`ROOT_DIR / "assets"`). |

Aset gambar yang digunakan (folder `assets/`):
- `factory_background.png` – latar pabrik
- `crate.png` – sprite kotak barang
- `truk.png` – sprite truk pengangkut
- `lights.png` – sprite lampu peringatan
- `robot_badge.png` – badge robot

---

## f. Cara Menjalankan Program

Proyek dijalankan dengan **Python 3.10+** dan library **pygame**. Bagian ini berisi cara cepat menjalankan lewat terminal maupun langkah lengkap di **PyCharm**.

### Cara Cepat (Terminal)

```bash
pip install pygame
python main.py
```

Jendela animasi berukuran **1100 × 680 piksel** akan terbuka dan animasi berjalan otomatis. Tutup jendela (tombol **X**) untuk menghentikan program.

### Langkah Lengkap di PyCharm

#### 1. Prasyarat
- **Python 3.10+** dan **PyCharm** (Community/Professional) sudah terpasang.
- Folder proyek `UTSGrafika` berisi `main.py` dan folder `assets/`.
- Cek Python lewat terminal: `python --version`.

#### 2. Membuka Proyek
1. Buka **PyCharm** → **File → Open**.
2. Pilih folder proyek **`UTSGrafika`** → **OK**.
3. Jika muncul dialog, klik **Trust Project**.

Struktur proyek yang benar:

```
UTSGrafika/
├── assets/
│   ├── crate.png
│   ├── factory_background.png
│   ├── lights.png
│   ├── robot_badge.png
│   └── truk.png
└── main.py
```

#### 3. Mengatur Interpreter
1. **File → Settings → Project: UTSGrafika → Python Interpreter**.
2. Klik **⚙ → Add... → Add Local Interpreter**.
3. Pilih **Virtualenv Environment → New** (disarankan), lalu **OK**.
4. Pastikan *Base interpreter* menunjuk ke Python 3.10 ke atas.

#### 4. Memasang `pygame`
- **Lewat Terminal PyCharm** (`Alt + F12`), pastikan prompt menampilkan `(venv)`, lalu:
  ```bash
  pip install pygame
  ```
- **Atau lewat GUI:** **Settings → Python Interpreter → `+`** → cari **pygame** → **Install Package**.

#### 5. Menjalankan
1. Buka file **`main.py`**.
2. Klik kanan di editor → **Run 'main'** (atau tekan **`Ctrl + Shift + F10`**).
3. Animasi robot langsung berjalan otomatis. Klik **⏹ Stop** atau tutup jendela untuk berhenti.

#### 6. Troubleshooting

| Masalah | Solusi |
|---|---|
| `ModuleNotFoundError: No module named 'pygame'` | Pastikan `pip install pygame` dijalankan pada interpreter/venv yang aktif. |
| `FileNotFoundError: ... assets/...` | Pastikan **Working directory** = folder `UTSGrafika` dan folder `assets/` tidak dipindah. |
| Jendela langsung tertutup | Jalankan dengan **Run**, bukan lewat Python Console interaktif. |
| Python tidak terdeteksi | Ulangi langkah pengaturan interpreter. |

### Catatan
- Pastikan folder `assets/` berada di lokasi yang sama dengan `main.py`. Jika `lights.png` tidak ditemukan, program tetap berjalan memakai lampu prosedural sebagai fallback.
- Animasi berjalan penuh otomatis tanpa kontrol keyboard; hanya event *quit* (menutup jendela) yang diproses.

---

*Dibuat sebagai laporan UTS mata kuliah Grafika Komputer.*
