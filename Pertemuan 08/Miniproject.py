# Tombol  : panah kiri/kanan = putar, panah atas/bawah = zoom,
# L = label, S = screenshot, ESC = keluar
import math
import os

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

LEBAR, TINGGI = 1200, 700
FOLDER = os.path.dirname(os.path.abspath(__file__))
FOLDER_MODEL = os.path.join(FOLDER, "assets", "Object 3D Models")
FILE_KURSI = os.path.join(FOLDER_MODEL, "Kursi Taman.obj")
FILE_MEJA = os.path.join(FOLDER_MODEL, "Meja.obj")

FILE_TEKSTUR = {
    "kayu": "tekstur kayu.jpg",
    "batu": "tekstur batu.jpg",
    "bata": "tekstur batu bata.jpg",
    "kain": "tekstur kain.jpg",
    "marmer": "tekstur marmer.jpg",
    "kainLemek" : "tekstur kain lemek.jpg",
    "lempung" : "tekstur lempung.jpg",
    "rumput" : "tekstur rumput.jpg",
}

BAGIAN_KURSI = {
    "lambert2SG": dict(tekstur="kayu", warna=(1.00, 1.00, 1.00),
                       specular=0.10, shininess=8),
    "blinn1SG":   dict(tekstur=None, warna=(0.30, 0.32, 0.35),
                       specular=0.85, shininess=80),
}

BAGIAN_MEJA = {
    "wire_255255255": dict(tekstur="marmer", warna=(1.00, 1.00, 1.00),
                           specular=0.25, shininess=24),
}

SKALA_MEJA = 7.0
POSISI_MEJA = (0.0, 0.0, 6.5)   # di depan kursi (+Z)

TEKSTUR = {}                    # diisi saat program dijalankan


# ================= Membaca model OBJ =================
def cek_file(lokasi):
    if not os.path.exists(lokasi):
        raise SystemExit("File tidak ditemukan: " + lokasi)
    return lokasi

def baca_obj(lokasi):
    v, vt, vn = [], [], []
    wajah = {}                        # nama material -> daftar face
    material = None
    with open(cek_file(lokasi), errors="ignore") as f:
        for baris in f:
            d = baris.split()
            if not d:
                continue
            if d[0] == "v":           # posisi vertex
                v.append([float(x) for x in d[1:4]])
            elif d[0] == "vt":        # koordinat UV
                vt.append([float(x) for x in d[1:3]])
            elif d[0] == "vn":        # normal
                vn.append([float(x) for x in d[1:4]])
            elif d[0] == "usemtl":
                material = d[1]
            elif d[0] == "f":         # face: v/vt/vn
                titik = []
                for t in d[1:]:
                    bagian = t.split("/")
                    iv = int(bagian[0])
                    it = int(bagian[1]) if len(bagian) > 1 and bagian[1] else 0
                    jn = int(bagian[2]) if len(bagian) > 2 and bagian[2] else 0
                    iv = iv + len(v) if iv < 0 else iv - 1
                    it = it + len(vt) if it < 0 else (it - 1 if it > 0 else 0)
                    jn = jn + len(vn) if jn < 0 else (jn - 1 if jn > 0 else 0)
                    titik.append([iv, it, jn])
                wajah.setdefault(material, []).append(titik)
    return v, vt, vn, wajah

# ================= Tekstur =================
def buat_tekstur(gambar):
    gambar = pygame.transform.scale(gambar, (512, 512))
    data = pygame.image.tostring(gambar, "RGB", True)
    tekstur = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tekstur)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, 512, 512, 0,
                 GL_RGB, GL_UNSIGNED_BYTE, data)
    return tekstur


def gambar_lingkungan():
    """Gambar studio sederhana untuk pantulan pada bola logam."""
    s = pygame.Surface((256, 256))
    for y in range(256):
        if y < 135:                                   # langit
            c = (90 + y // 2, 120 + y // 2, 170 + y // 3)
        else:                                         # lantai
            c = (150 - (y - 135) // 2, 105 - (y - 135) // 3, 75 - (y - 135) // 4)
        pygame.draw.rect(s, c, (0, y, 256, 1))
    pygame.draw.rect(s, (255, 255, 245), (60, 45, 45, 55), border_radius=12)
    pygame.draw.rect(s, (230, 235, 245), (175, 70, 22, 60), border_radius=8)
    return s


def muat_semua_tekstur():
    for nama, file in FILE_TEKSTUR.items():
        lokasi = cek_file(os.path.join(FOLDER, "assets", file))
        TEKSTUR[nama] = buat_tekstur(pygame.image.load(lokasi))
    putih = pygame.Surface((4, 4))
    putih.fill((255, 255, 255))
    TEKSTUR[None] = buat_tekstur(putih)               # untuk objek tanpa gambar
    TEKSTUR["lingkungan"] = buat_tekstur(gambar_lingkungan())


# ================= Material =================
def material(tekstur=None, warna=(1, 1, 1), specular=0.1, shininess=8, alpha=1.0):
    glBindTexture(GL_TEXTURE_2D, TEKSTUR[tekstur])
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (*warna, alpha))
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (specular, specular, specular, 1))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


# ================= Model kursi dan meja =================
def buat_model(v, vt, vn, wajah, bagian):
    bawaan = dict(tekstur=None, warna=(0.6, 0.6, 0.6), specular=0.2, shininess=16)
    daftar = glGenLists(1)
    glNewList(daftar, GL_COMPILE)
    for nama, faces in wajah.items():
        material(**bagian.get(nama, bawaan))
        for face in faces:
            glBegin(GL_POLYGON)
            for iv, it, jn in face:
                if vt:
                    glTexCoord2f(*vt[it])
                if vn:
                    glNormal3f(*vn[jn])
                glVertex3f(*v[iv])
            glEnd()
    glEndList()
    return daftar


def ukuran_meja(v):
    """Hitung ukuran meja agar objek bisa diletakkan tepat di atasnya."""
    minimum = [min(p[i] for p in v) * SKALA_MEJA for i in range(3)]
    maksimum = [max(p[i] for p in v) * SKALA_MEJA for i in range(3)]
    return dict(
        lebar=maksimum[0] - minimum[0],
        dalam=maksimum[2] - minimum[2],
        tinggi=maksimum[1] - minimum[1],
        # geseran supaya meja berada di tengah dan menapak di lantai
        geser=(-(minimum[0] + maksimum[0]) / 2, -minimum[1],
               -(minimum[2] + maksimum[2]) / 2),
    )


# ================= Objek geometris buatan sendiri (dengan UV) =================
def putar_profil(profil, irisan=48, ulang=1):
    """Buat benda putar dari daftar titik (radius, tinggi)."""
    for j in range(len(profil) - 1):
        (r1, y1), (r2, y2) = profil[j], profil[j + 1]
        panjang = math.hypot(r2 - r1, y2 - y1) or 1
        nr, ny = (y2 - y1) / panjang, -(r2 - r1) / panjang
        glBegin(GL_QUAD_STRIP)
        for i in range(irisan + 1):
            a = 2 * math.pi * i / irisan
            x, z = math.sin(a), math.cos(a)
            for r, y, k in ((r2, y2, j + 1), (r1, y1, j)):
                glTexCoord2f(ulang * i / irisan, k / (len(profil) - 1))
                glNormal3f(nr * x, ny, nr * z)
                glVertex3f(r * x, y, r * z)
        glEnd()


def bola(r, ulang=2):
    """Bola dengan alas di y = 0."""
    n = 32
    for j in range(n):
        glBegin(GL_QUAD_STRIP)
        for i in range(49):
            a = 2 * math.pi * i / 48
            for k in (j + 1, j):
                b = -math.pi / 2 + math.pi * k / n
                nx = math.cos(b) * math.sin(a)
                ny = math.sin(b)
                nz = math.cos(b) * math.cos(a)
                glTexCoord2f(ulang * i / 48, k / n)
                glNormal3f(nx, ny, nz)
                glVertex3f(r * nx, r + r * ny, r * nz)
        glEnd()


def kubus(s):
    """Kubus bersisi s dengan alas di y = 0."""
    h = s / 2
    sisi = [
        ((0, 0, 1),  [(-h, 0, h), (h, 0, h), (h, s, h), (-h, s, h)]),
        ((0, 0, -1), [(h, 0, -h), (-h, 0, -h), (-h, s, -h), (h, s, -h)]),
        ((1, 0, 0),  [(h, 0, h), (h, 0, -h), (h, s, -h), (h, s, h)]),
        ((-1, 0, 0), [(-h, 0, -h), (-h, 0, h), (-h, s, h), (-h, s, -h)]),
        ((0, 1, 0),  [(-h, s, h), (h, s, h), (h, s, -h), (-h, s, -h)]),
    ]
    glBegin(GL_QUADS)
    for normal, titik in sisi:
        glNormal3f(*normal)
        for uv, p in zip(((0, 0), (1, 0), (1, 1), (0, 1)), titik):
            glTexCoord2f(*uv)
            glVertex3f(*p)
    glEnd()


def pegangan(R=0.28, r=0.07):
    """Pegangan cangkir berbentuk setengah torus."""
    for i in range(20):
        glBegin(GL_QUAD_STRIP)
        for j in range(17):
            b = 2 * math.pi * j / 16
            for k in (i, i + 1):
                a = -math.pi / 2 + math.pi * k / 20
                glNormal3f(math.cos(b) * math.cos(a), math.cos(b) * math.sin(a),
                           math.sin(b))
                t = R + r * math.cos(b)
                glVertex3f(t * math.cos(a), t * math.sin(a), r * math.sin(b))
        glEnd()


def bidang(lebar, tinggi, bagi, ulang_u, ulang_v, posisi, normal):
    """Bidang datar yang dibagi kecil-kecil agar cahaya terlihat halus."""
    glBegin(GL_QUADS)
    glNormal3f(*normal)
    for i in range(bagi):
        for j in range(bagi):
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                a, b = (i + di) / bagi, (j + dj) / bagi
                glTexCoord2f(a * ulang_u, b * ulang_v)
                glVertex3f(*posisi((a - 0.5) * lebar, b * tinggi))
    glEnd()


# ----- 1. Kayu (diffuse + tekstur) -----
def kotak_kayu():
    material("kayu", specular=0.05, shininess=4)
    kubus(1.0)


# ----- 2. Logam (metallic, memantulkan lingkungan) -----
def bola_logam():
    material("lingkungan", (0.95, 0.95, 0.97), specular=1.0, shininess=110)
    glEnable(GL_TEXTURE_GEN_S)
    glEnable(GL_TEXTURE_GEN_T)
    glTexGeni(GL_S, GL_TEXTURE_GEN_MODE, GL_SPHERE_MAP)
    glTexGeni(GL_T, GL_TEXTURE_GEN_MODE, GL_SPHERE_MAP)
    bola(0.6)
    glDisable(GL_TEXTURE_GEN_S)
    glDisable(GL_TEXTURE_GEN_T)


# ----- 3. Keramik (glossy) berisi tanaman -----
def vas_keramik():
    material(None, (0.93, 0.91, 0.86), specular=0.7, shininess=60)
    putar_profil([(0, 0.01), (0.34, 0.01), (0.46, 0.25), (0.50, 0.55),
                  (0.42, 0.85), (0.36, 0.95), (0.30, 0.95), (0.0, 0.90)])
    for i in range(14):                                   # daun
        material(None, (0.13, 0.38 + 0.03 * (i % 4), 0.12), 0.15, 12)
        glPushMatrix()
        glTranslatef(0, 0.9, 0)
        glRotatef(i * 137, 0, 1, 0)
        glRotatef(12 + (i % 5) * 11, 1, 0, 0)
        panjang = 0.75 + 0.12 * (i % 3)
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, 0.3, 1)
        for x, y in ((0, 0), (0.13, 0.45), (0.09, 0.75), (0, 1.0),
                     (-0.09, 0.75), (-0.13, 0.45)):
            glVertex3f(x, y * panjang, 0)
        glEnd()
        glPopMatrix()


# ----- 4. Batu (tekstur batu, kasar) -----
def bola_lempung():
    material("lempung", specular=0.02, shininess=2)
    bola(0.65)


# ----- 5. Plastik merah (glossy) -----
def cangkir_plastik():
    material(None, (0.80, 0.05, 0.05), specular=0.9, shininess=90)
    putar_profil([(0, 0.01), (0.40, 0.01), (0.45, 0.95), (0.39, 0.95),
                  (0.36, 0.10), (0, 0.10)])
    glPushMatrix()
    glTranslatef(0.42, 0.50, 0)
    pegangan()
    glPopMatrix()
    material(None, (0.22, 0.10, 0.04), specular=0.6, shininess=70)   # kopi
    putar_profil([(0.38, 0.75), (0, 0.75)])


# ----- 6. Kaca (transparan) -----
def gelas_kaca():
    glDepthMask(GL_FALSE)
    material(None, (0.75, 0.90, 0.95), specular=1.0, shininess=120, alpha=0.28)
    glEnable(GL_CULL_FACE)
    for sisi in (GL_FRONT, GL_BACK):          # sisi belakang dulu, lalu depan
        glCullFace(sisi)
        putar_profil([(0, 0.02), (0.34, 0.02), (0.43, 1.15),
                      (0.39, 1.15), (0.31, 0.12), (0, 0.12)])
    glDisable(GL_CULL_FACE)
    material(None, (1, 1, 1), specular=1.0, shininess=100, alpha=0.7)
    putar_profil([(0.43, 1.14), (0.43, 1.17), (0.39, 1.17)])   # bibir gelas
    glDepthMask(GL_TRUE)


# ----- Kain (tekstur kain, sedikit bergelombang) -----
def taplak(lebar, dalam):
    material("kainLemek", specular=0.02, shininess=2)
    n = 30
    for i in range(n):
        glBegin(GL_QUAD_STRIP)
        for j in range(n + 1):
            for k in (i, i + 1):
                x = (k / n - 0.5) * lebar
                z = (j / n - 0.5) * dalam
                y = 0.025 + 0.012 * math.sin(k * 0.9 + j * 0.35)
                miring = 0.012 * math.cos(k * 0.9 + j * 0.35)
                glTexCoord2f(2 * k / n, 2 * j / n)
                glNormal3f(-miring * n * 0.9 / lebar, 1, -miring * n * 0.35 / dalam)
                glVertex3f(x, y, z)
        glEnd()


def bayangan(radius):
    """Bayangan lembut di bawah objek."""
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glDepthMask(GL_FALSE)
    glBegin(GL_TRIANGLE_FAN)
    glColor4f(0, 0, 0, 0.55)
    glVertex3f(0.15, 0, -0.1)
    glColor4f(0, 0, 0, 0.0)
    for i in range(33):
        a = 2 * math.pi * i / 32
        glVertex3f(0.15 + radius * math.sin(a), 0, -0.1 + radius * math.cos(a))
    glEnd()
    glDepthMask(GL_TRUE)
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)

ISI_MEJA = [
    (kotak_kayu,      -0.34, -0.20,  30, 0.95, "Kayu (diffuse)"),
    (vas_keramik,     -0.04, -0.24,   0, 0.80, "Keramik (glossy)"),
    (bola_lempung,        0.27, -0.20,   0, 0.85, "bola lempung"),
    (bola_logam,      -0.23,  0.20,   0, 0.80, "Logam (metallic)"),
    (cangkir_plastik,  0.28,  0.20, -20, 0.65, "Plastik (glossy)"),
    (gelas_kaca,       0.04,  0.22,   0, 0.55, "Kaca (transparan)"),  # terakhir
]


def skala_objek(meja):
    return min(meja["lebar"] / 6.0, meja["dalam"] / 3.4)


def gambar_lingkungan_scene():
    material("rumput", (0.75, 0.75, 0.75), specular=0.05, shininess=4)     # lantai
    bidang(36, 30, 40, 9, 8, lambda x, t: (x, -0.02, 20 - t), (0, 1, 0))
    material("bata", specular=0.03, shininess=2)                         # dinding
    bidang(36, 15, 40, 8, 4, lambda x, t: (x, t - 0.02, -7), (0, 0, 1))


def gambar_scene(kursi, model_meja, meja, sudut, zoom):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    pusat_z = POSISI_MEJA[2]
    atas = meja["tinggi"]
    jarak = max(meja["lebar"] * 1.2, 8.0) * zoom

    glLoadIdentity()
    gluLookAt(0, atas + jarak * 0.72, pusat_z + jarak,
              0, atas - 0.3, pusat_z - 1.0,   0, 1, 0)
    # cahaya utama (hangat) dan cahaya pengisi (kebiruan)
    glLightfv(GL_LIGHT0, GL_POSITION, (-8, 14, 16, 1))
    glLightfv(GL_LIGHT1, GL_POSITION, (12, 7, 8, 1))

    glPushMatrix()
    glTranslatef(0, 0, pusat_z)
    glRotatef(sudut, 0, 1, 0)
    glTranslatef(0, 0, -pusat_z)

    gambar_lingkungan_scene()
    glCallList(kursi)

    glPushMatrix()                                   # meja
    glTranslatef(*POSISI_MEJA)
    glTranslatef(*meja["geser"])
    glScalef(SKALA_MEJA, SKALA_MEJA, SKALA_MEJA)
    glCallList(model_meja)
    glPopMatrix()

    s = skala_objek(meja)
    glPushMatrix()                                   # kain di atas meja
    glTranslatef(meja["lebar"] * 0.17, atas, pusat_z + meja["dalam"] * 0.04)
    glRotatef(-8, 0, 1, 0)
    taplak(meja["lebar"] * 0.42, meja["dalam"] * 0.60)
    glPopMatrix()

    label = [("Kain (tekstur)", (meja["lebar"] * 0.54, atas,
                                 pusat_z + meja["dalam"] * 0.04))]
    for fungsi, fx, fz, rotasi, r, teks in ISI_MEJA:
        x, z = fx * meja["lebar"], pusat_z + fz * meja["dalam"]
        glPushMatrix()
        glTranslatef(x, atas + 0.045, z)
        glScalef(s, s, s)
        bayangan(r)
        glRotatef(rotasi, 0, 1, 0)
        fungsi()
        glPopMatrix()
        if fz < 0:                     # baris belakang: label di atas objek
            tinggi = 2.00 if fungsi is vas_keramik else 1.55
            label.append((teks, (x, atas + tinggi * s, z)))
        else:                          # baris depan: label di bawah objek
            label.append((teks, (x, atas, z + 0.80 * s)))

    # hitung posisi label di layar
    model = glGetDoublev(GL_MODELVIEW_MATRIX)
    proyeksi = glGetDoublev(GL_PROJECTION_MATRIX)
    area = glGetIntegerv(GL_VIEWPORT)
    layar = [(teks, gluProject(*p, model, proyeksi, area)) for teks, p in label]
    glPopMatrix()
    return layar


def gambar_label(font, label):
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    for teks, (x, y, _) in label:
        isi = font.render(teks, True, (25, 25, 25))
        kotak = pygame.Surface((isi.get_width() + 16, isi.get_height() + 8))
        kotak.fill((255, 250, 225))
        kotak.blit(isi, (8, 4))
        lebar, tinggi = kotak.get_size()
        glWindowPos2d(max(0, x - lebar / 2), max(0, y))
        glDrawPixels(lebar, tinggi, GL_RGB, GL_UNSIGNED_BYTE,
                     pygame.image.tostring(kotak, "RGB", True))
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)


# ================= Inisialisasi =================
def inisialisasi():
    pygame.init()
    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    try:                                             # anti-aliasing
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
        pygame.display.set_mode((LEBAR, TINGGI), DOUBLEBUF | OPENGL)
    except pygame.error:
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 0)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 0)
        pygame.display.set_mode((LEBAR, TINGGI), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Mini Project: Material dan Texture Showcase")

    glClearColor(0.55, 0.65, 0.75, 1.0)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    for fitur in (GL_DEPTH_TEST, GL_TEXTURE_2D, GL_LIGHTING, GL_LIGHT0,
                  GL_LIGHT1, GL_NORMALIZE, GL_BLEND):
        glEnable(fitur)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glLightModeli(GL_LIGHT_MODEL_TWO_SIDE, GL_TRUE)
    # kilap ditambahkan setelah tekstur agar tetap terlihat
    glLightModeli(GL_LIGHT_MODEL_COLOR_CONTROL, GL_SEPARATE_SPECULAR_COLOR)
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.12, 0.12, 0.12, 1))

    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.25, 0.23, 0.21, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.85, 0.78, 0.66, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 0.96, 0.90, 1))
    glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.22, 0.28, 0.38, 1))
    glLightfv(GL_LIGHT1, GL_SPECULAR, (0.35, 0.40, 0.50, 1))

    glMatrixMode(GL_PROJECTION)
    gluPerspective(40, LEBAR / TINGGI, 0.1, 200)
    glMatrixMode(GL_MODELVIEW)


def simpan_screenshot():
    glPixelStorei(GL_PACK_ALIGNMENT, 1)
    data = glReadPixels(0, 0, LEBAR, TINGGI, GL_RGB, GL_UNSIGNED_BYTE)
    gambar = pygame.image.frombuffer(data, (LEBAR, TINGGI), "RGB")
    pygame.image.save(pygame.transform.flip(gambar, False, True),
                      os.path.join(FOLDER, "Hasil Praktik/Mini project.png"))
    print("Screenshot disimpan: screenshot.png")


def main():
    inisialisasi()
    muat_semua_tekstur()
    kursi = buat_model(*baca_obj(FILE_KURSI), BAGIAN_KURSI)
    data_meja = baca_obj(FILE_MEJA)
    model_meja = buat_model(*data_meja, BAGIAN_MEJA)
    meja = ukuran_meja(data_meja[0])
    font = pygame.font.SysFont("arial", 17, bold=True)

    sudut, zoom, tampil_label = 0, 1.0, True
    jam = pygame.time.Clock()
    jalan, simpan = True, True          # True: screenshot otomatis di awal
    while jalan:
        for event in pygame.event.get():
            if event.type == QUIT:
                jalan = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    jalan = False
                elif event.key == K_s:
                    simpan = True
                elif event.key == K_l:
                    tampil_label = not tampil_label

        tombol = pygame.key.get_pressed()
        sudut += 1.5 * (tombol[K_RIGHT] - tombol[K_LEFT])
        sudut = max(-60, min(60, sudut))
        zoom += 0.02 * (tombol[K_DOWN] - tombol[K_UP])
        zoom = max(0.6, min(1.6, zoom))

        label = gambar_scene(kursi, model_meja, meja, sudut, zoom)
        if tampil_label:
            gambar_label(font, label)
        if simpan:
            simpan_screenshot()
            simpan = False
        pygame.display.flip()
        jam.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()