import math
import os

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

LEBAR, TINGGI = 1000, 500

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FILE_TEKSTUR = {
    "kayu": "tekstur kayu.jpg",
    "bata": "tekstur batu bata.jpg",
    "batu": "tekstur batu.jpg",
    "kain": "tekstur kain.jpg",
}


def buat_tekstur(nama_file):
    lokasi = os.path.join(FOLDER, nama_file)
    if not os.path.exists(lokasi):
        raise SystemExit("File tekstur tidak ditemukan: " + lokasi)
    gambar = pygame.image.load(lokasi)
    gambar = pygame.transform.scale(gambar, (512, 512))
    lebar, tinggi = gambar.get_size()
    data = pygame.image.tostring(gambar, "RGB", True)

    tekstur = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tekstur)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, lebar, tinggi, 0,
                 GL_RGB, GL_UNSIGNED_BYTE, data)
    return tekstur

def vertex(u, v, normal, posisi):
    glTexCoord2f(u, v)       # koordinat UV pada gambar
    glNormal3f(*normal)      # arah permukaan (untuk cahaya)
    glVertex3f(*posisi)      # posisi di ruang 3D


def kubus():
    s = 0.7
    sisi = [  # (normal, 4 titik: kiri-bawah, kanan-bawah, kanan-atas, kiri-atas)
        ((0, 0, 1),  [(-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)]),
        ((0, 0, -1), [(s, -s, -s), (-s, -s, -s), (-s, s, -s), (s, s, -s)]),
        ((1, 0, 0),  [(s, -s, s), (s, -s, -s), (s, s, -s), (s, s, s)]),
        ((-1, 0, 0), [(-s, -s, -s), (-s, -s, s), (-s, s, s), (-s, s, -s)]),
        ((0, 1, 0),  [(-s, s, s), (s, s, s), (s, s, -s), (-s, s, -s)]),
        ((0, -1, 0), [(-s, -s, -s), (s, -s, -s), (s, -s, s), (-s, -s, s)]),
    ]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    glBegin(GL_QUADS)
    for normal, titik in sisi:
        for (u, v), p in zip(uv, titik):
            vertex(u, v, normal, p)
    glEnd()


def bola(r=0.85, irisan=48, tumpukan=24):
    for j in range(tumpukan):
        glBegin(GL_QUAD_STRIP)
        for i in range(irisan + 1):
            bujur = 2 * math.pi * i / irisan
            for k in (j + 1, j):
                lintang = -math.pi / 2 + math.pi * k / tumpukan
                n = (math.cos(lintang) * math.sin(bujur),
                     math.sin(lintang),
                     math.cos(lintang) * math.cos(bujur))
                vertex(2 * i / irisan, k / tumpukan, n,
                       (r * n[0], r * n[1], r * n[2]))
        glEnd()


def silinder(r=0.75, h=1.6, irisan=48):
    glBegin(GL_QUAD_STRIP)                      # selimut
    for i in range(irisan + 1):
        a = 2 * math.pi * i / irisan
        x, z = math.sin(a), math.cos(a)
        u = 3 * i / irisan                      # tekstur diulang 3 kali
        vertex(u, 1, (x, 0, z), (r * x, h, r * z))
        vertex(u, 0, (x, 0, z), (r * x, 0, r * z))
    glEnd()

    glBegin(GL_POLYGON)                         # tutup atas
    for i in range(irisan):
        a = 2 * math.pi * i / irisan
        x, z = math.sin(a), math.cos(a)
        vertex(0.5 + 0.5 * x, 0.5 - 0.5 * z, (0, 1, 0), (r * x, h, r * z))
    glEnd()


def kerucut(r=0.85, h=1.8, irisan=48):
    panjang = math.hypot(r, h)
    glBegin(GL_TRIANGLES)
    for i in range(irisan):
        titik = []
        for k in (i, i + 1, i + 0.5):           # 2 titik alas + arah puncak
            a = 2 * math.pi * k / irisan
            x, z = math.sin(a), math.cos(a)
            n = (x * h / panjang, r / panjang, z * h / panjang)
            titik.append((3 * k / irisan, n, x, z))
        for u, n, x, z in titik[:2]:
            vertex(u, 0, n, (r * x, 0, r * z))
        u, n, _, _ = titik[2]
        vertex(u, 1, n, (0, h, 0))              # puncak
    glEnd()

def gambar_objek(tekstur, x, y, sudut, bentuk):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glRotatef(sudut, 0, 1, 0)
    glBindTexture(GL_TEXTURE_2D, tekstur)   # pilih tekstur, lalu gambar objek
    bentuk()
    glPopMatrix()


def gambar_scene(tekstur, sudut):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    gambar_objek(tekstur["kayu"], -3.6, 0.7, sudut + 35, kubus)
    gambar_objek(tekstur["bata"], -1.2, 0.85, sudut, bola)
    gambar_objek(tekstur["batu"], 1.2, 0, sudut, silinder)
    gambar_objek(tekstur["kain"], 3.6, 0, sudut, kerucut)

def inisialisasi():
    pygame.init()
    pygame.display.set_mode((LEBAR, TINGGI), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Praktikum 2: Texture Mapping")

    glClearColor(0.25, 0.27, 0.30, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    glMatrixMode(GL_PROJECTION)
    gluPerspective(26, LEBAR / TINGGI, 0.1, 100)
    glMatrixMode(GL_MODELVIEW)
    gluLookAt(0, 4.2, 10,   0, 0.8, 0,   0, 1, 0)

    glLightfv(GL_LIGHT0, GL_POSITION, (-3, 5, 7, 1))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.5, 0.5, 0.5, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.9, 0.9, 0.9, 1))
    # material putih agar warna asli tekstur tidak berubah
    glMaterialfv(GL_FRONT, GL_AMBIENT_AND_DIFFUSE, (1, 1, 1, 1))


def simpan_screenshot():
    glPixelStorei(GL_PACK_ALIGNMENT, 1)
    data = glReadPixels(0, 0, LEBAR, TINGGI, GL_RGB, GL_UNSIGNED_BYTE)
    gambar = pygame.image.frombuffer(data, (LEBAR, TINGGI), "RGB")
    pygame.image.save(pygame.transform.flip(gambar, False, True), "Hasil Praktik/Praktikum 02.png")
    print("Screenshot disimpan: screenshot.png")


def main():
    inisialisasi()
    tekstur = {nama: buat_tekstur(file) for nama, file in FILE_TEKSTUR.items()}

    gambar_scene(tekstur, 0)
    simpan_screenshot()          # otomatis simpan saat program dijalankan
    pygame.display.flip()

    jam = pygame.time.Clock()
    sudut, putar, jalan = 0, False, True
    while jalan:
        simpan = False
        for event in pygame.event.get():
            if event.type == QUIT:
                jalan = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    jalan = False
                elif event.key == K_SPACE:
                    putar = not putar
                elif event.key == K_s:
                    simpan = True

        if putar:
            sudut += 1
        gambar_scene(tekstur, sudut)
        if simpan:
            simpan_screenshot()
        pygame.display.flip()
        jam.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()