import colorsys
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

LEBAR, TINGGI = 1000, 500

# ---------- 1. Inisialisasi lingkungan grafika ----------
def inisialisasi():
    pygame.init()
    pygame.display.set_mode((LEBAR, TINGGI), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Praktikum 1: Material dan Warna Objek")

    glClearColor(0.25, 0.27, 0.30, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_NORMALIZE)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glMatrixMode(GL_PROJECTION)
    gluPerspective(30, LEBAR / TINGGI, 0.1, 100)
    glMatrixMode(GL_MODELVIEW)
    gluLookAt(0, 3.5, 11,   0, 0.6, 0,   0, 1, 0)   # posisi kamera

    glLightfv(GL_LIGHT0, GL_POSITION, (-4, 6, 6, 1))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1, 1, 1, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1, 1, 1, 1))

# ---------- 2. Model warna HSV -> RGB ----------
def hsv(h, s, v):
    return colorsys.hsv_to_rgb(h / 360, s, v)

# ---------- 3. Parameter material ----------
def material(warna, diffuse, specular, shininess, ambient=0.25, alpha=1.0):
    r, g, b = warna
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT,
                 (r * ambient, g * ambient, b * ambient, alpha))
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE,
                 (r * diffuse, g * diffuse, b * diffuse, alpha))
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR,
                 (specular[0], specular[1], specular[2], alpha))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)   # 0 - 128

# ---------- 4. Objek geometris ----------
def bola():
    gluSphere(gluNewQuadric(), 0.8, 48, 48)

def kubus():
    s = 0.65
    sisi = [  # (normal, 4 titik sudut)
        ((0, 0, 1),  [(-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)]),
        ((0, 0, -1), [(s, -s, -s), (-s, -s, -s), (-s, s, -s), (s, s, -s)]),
        ((1, 0, 0),  [(s, -s, s), (s, -s, -s), (s, s, -s), (s, s, s)]),
        ((-1, 0, 0), [(-s, -s, -s), (-s, -s, s), (-s, s, s), (-s, s, -s)]),
        ((0, 1, 0),  [(-s, s, s), (s, s, s), (s, s, -s), (-s, s, -s)]),
        ((0, -1, 0), [(-s, -s, -s), (s, -s, -s), (s, -s, s), (-s, -s, s)]),
    ]
    glBegin(GL_QUADS)
    for normal, titik in sisi:
        glNormal3fv(normal)
        for t in titik:
            glVertex3fv(t)
    glEnd()

def silinder():
    q = gluNewQuadric()
    glRotatef(-90, 1, 0, 0)               # berdirikan ke sumbu Y
    gluCylinder(q, 0.7, 0.7, 1.5, 48, 48)
    glTranslatef(0, 0, 1.5)
    gluDisk(q, 0, 0.7, 48, 8)             # tutup atas

def kerucut():
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 0.8, 0.0, 1.7, 48, 48)

def lantai():
    material((0.55, 0.55, 0.55), 0.8, (0, 0, 0), 1)
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    for x in range(-7, 7):
        for z in range(-3, 3):
            for dx, dz in ((0, 0), (0, 1), (1, 1), (1, 0)):
                glVertex3f(x + dx, -0.01, z + dz)
    glEnd()

# ---------- 5. Tampilkan semua objek dalam satu scene ----------
def gambar_scene():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    lantai()

    # 1) Bola plastik matte: specular sangat kecil
    glPushMatrix()
    glTranslatef(-4.2, 0.8, 0)
    material(hsv(0, 0.85, 0.90), 0.9, (0.05, 0.05, 0.05), 5)
    bola()
    glPopMatrix()

    # 2) Bola logam: diffuse rendah, specular tinggi
    glPushMatrix()
    glTranslatef(-2.1, 0.8, 0)
    material(hsv(220, 0.05, 0.75), 0.45, (0.95, 0.95, 0.95), 90)
    bola()
    glPopMatrix()

    # 3) Silinder kayu: diffuse murni
    glPushMatrix()
    glTranslatef(2.1, 0, 0)
    material(hsv(28, 0.70, 0.65), 0.9, (0, 0, 0), 1)
    silinder()
    glPopMatrix()

    # 4) Kerucut plastik glossy: specular tinggi
    glPushMatrix()
    glTranslatef(4.2, 0, 0)
    material(hsv(220, 0.90, 0.90), 0.8, (0.8, 0.8, 0.8), 60)
    kerucut()
    glPopMatrix()

    # 5) Kubus kaca: transparan (alpha 0.35), digambar paling akhir
    glPushMatrix()
    glTranslatef(0, 0.66, 0)
    glRotatef(30, 0, 1, 0)
    material(hsv(190, 0.30, 1.00), 0.6, (1, 1, 1), 110, alpha=0.35)
    glDepthMask(GL_FALSE)
    glEnable(GL_CULL_FACE)
    glCullFace(GL_FRONT)      # sisi belakang dulu
    kubus()
    glCullFace(GL_BACK)       # lalu sisi depan
    kubus()
    glDisable(GL_CULL_FACE)
    glDepthMask(GL_TRUE)
    glPopMatrix()

def simpan_screenshot():
    data = glReadPixels(0, 0, LEBAR, TINGGI, GL_RGB, GL_UNSIGNED_BYTE)
    gambar = pygame.image.frombuffer(data, (LEBAR, TINGGI), "RGB")
    pygame.image.save(pygame.transform.flip(gambar, False, True), "Hasil Praktik/Praktik 01.png")

def main():
    inisialisasi()
    jam = pygame.time.Clock()
    jalan = True

    gambar_scene()
    simpan_screenshot()          # otomatis simpan saat program dijalankan
    pygame.display.flip()

    while jalan:
        simpan = False
        for event in pygame.event.get():
            if event.type == QUIT:
                jalan = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    jalan = False
                elif event.key == K_s:
                    simpan = True

        gambar_scene()
        if simpan:
            simpan_screenshot()
        pygame.display.flip()
        jam.tick(30)
    pygame.quit()

if __name__ == "__main__":
    main()