"""Perender 3D mini: kamera perspektif + poligon (urutan pelukis) + tokoh sebagai papan gambar."""
import math
from PIL import Image, ImageDraw

W, H, SS, F, DEKAT = 1080, 1920, 1.5, 1700, 0.3
INK = (27, 27, 34)

def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))

class Kamera:
    def __init__(self, yaw, pitch, jarak, target=(0, 1.55, 0)):
        a, b = math.radians(yaw), math.radians(pitch)
        self.pos = (target[0] + jarak * math.sin(a) * math.cos(b), target[1] + jarak * math.sin(b),
                    target[2] + jarak * math.cos(a) * math.cos(b))
        self.r = (math.cos(a), 0, -math.sin(a))
        self.u = (-math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b))
        self.f = (-math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b))

    def lihat(self, p):
        v = [p[i] - self.pos[i] for i in range(3)]
        return tuple(sum(v[i] * s[i] for i in range(3)) for s in (self.r, self.u, self.f))

    def layar(self, q):
        return ((540 + F * q[0] / q[2]) * SS, (1050 - F * q[1] / q[2]) * SS)

def potong(titik):
    """Potong poligon pada bidang dekat kamera."""
    hasil = []
    for a, b in zip(titik, titik[1:] + titik[:1]):
        if a[2] >= DEKAT:
            hasil.append(a)
        if (a[2] >= DEKAT) != (b[2] >= DEKAT):
            t = (DEKAT - a[2]) / (b[2] - a[2])
            hasil.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
    return hasil

def poli(d, kam, titik, warna, garis=True):
    q = potong([kam.lihat(p) for p in titik])
    if len(q) > 2:
        d.polygon([kam.layar(p) for p in q], fill=warna, outline=INK if garis else None, width=4 if garis else 1)

def kotak(x, z, l, t, p, warna, y=0):
    """Balok sebagai daftar sisi (titik, warna)."""
    x0, x1, y0, y1, z0, z1 = x - l / 2, x + l / 2, y, y + t, z - p / 2, z + p / 2
    c = rgb(warna)
    g = lambda k: tuple(min(255, int(v * k)) for v in c)
    return [([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], g(1.0), (0, 0, 1)),
            ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], g(0.78), (-1, 0, 0)),
            ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], g(0.78), (1, 0, 0)),
            ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], g(1.18), (0, 1, 0))]

def dinding(z, x0, x1, y0, y1, warna):
    return ([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], warna)

def susun(nama):
    """(langit, lantai, cangkang, benda) untuk tiap latar."""
    dalam = {"kamar": ("#f3d9b1", "#b98358"), "polos": ("#fff4e4", "#e8cfa8"), "chat": ("#6d83b3", "#8c98b8")}
    cangkang, benda = [], []
    if nama in dalam:
        tembok, lantai = dalam[nama]
        c = rgb(tembok)
        cangkang.append(dinding(-2.6, -4.2, 4.2, 0, 6, c))
        for sx in (-4.2, 4.2):
            cangkang.append(([(sx, 0, -2.6), (sx, 0, 7), (sx, 6, 7), (sx, 6, -2.6)], tuple(int(v * 0.85) for v in c)))
        cangkang.append(dinding(-2.59, -4.2, 4.2, 0, 0.22, tuple(int(v * 0.7) for v in c)))
        if nama == "kamar":
            cangkang += [dinding(-2.58, -2.1, -0.8, 1.7, 3.0, (255, 255, 255)), dinding(-2.57, -2.0, -0.9, 1.8, 2.9, rgb("#bfe3ff")),
                         dinding(-2.56, -1.47, -1.43, 1.8, 2.9, (255, 255, 255)), dinding(-2.55, 0.8, 1.8, 1.9, 2.7, rgb("#f7f0e0")),
                         ([(0.95, 2.0, -2.54), (1.3, 2.5, -2.54), (1.65, 2.0, -2.54)], rgb("#5fa8a8"))]
            benda += [kotak(-2.4, -1.6, 1.3, 0.75, 0.8, "#a9714b"), kotak(-2.4, -1.6, 0.3, 0.45, 0.3, "#e0b84e", 0.75),
                      kotak(2.5, -1.7, 1.5, 0.55, 0.9, "#c0655a"), kotak(2.5, -2.1, 1.5, 0.7, 0.2, "#c0655a", 0.55)]
        return None, rgb(lantai), cangkang, benda
    malam = nama == "malam"
    langit = ("#2a3766", "#6b76a8") if malam else ("#9fd0ff", "#eaf6ff")
    lantai = {"warung": "#c9b48f", "jalan": "#9a9a9a", "malam": "#7a7f9c"}[nama]
    tembok = "#5d8a94" if malam else "#7fb8b8"
    benda.append(kotak(0, -3.6, 4.2, 2.6, 1.2, tembok))
    cangkang_rumah = [([(-2.5, 2.5, -2.7), (2.5, 2.5, -2.7), (1.9, 3.5, -3.4), (-1.9, 3.5, -3.4)], rgb("#c0453c"), (0, 0, 1)),
                      dinding(-2.99, -0.5, 0.5, 0, 1.8, rgb("#c0453c")) + ((0, 0, 1),)]
    for x in (-1.75, 0.85):
        cangkang_rumah.append(dinding(-2.99, x, x + 0.9, 0.9, 1.7, rgb("#ffe58a" if malam else "#cfeaff")) + ((0, 0, 1),))
    benda[0] += cangkang_rumah
    for x, z in ((-3.4, -2.0), (3.5, -3.0)):
        benda.append(kotak(x, z, 0.28, 1.1, 0.28, "#8a5a38") + kotak(x, z, 1.3, 1.2, 1.1, "#4e8f55", 1.1))
    benda.append(kotak(2.0, -0.9, 0.8, 0.6, 0.7, "#c48a4a"))
    return tuple(map(rgb, langit)), rgb(lantai), cangkang, benda

def render(nama, kam, tokoh):
    """tokoh: daftar (x_dunia, gambar RGBA 600x800 dengan kaki di (300, 720))."""
    langit, lantai, cangkang, benda = susun(nama)
    uk = (int(W * SS), int(H * SS))
    im = Image.new("RGB", uk, lantai)
    d = ImageDraw.Draw(im)
    if langit:
        cakrawala = kam.layar(kam.lihat((0, 0, -60)))[1]
        for i in range(24):
            warna = tuple(int(a + (b - a) * i / 23) for a, b in zip(*langit))
            d.rectangle([0, cakrawala * i / 24, uk[0], cakrawala * (i + 1) / 24 + 2], fill=warna)
    else:
        im.paste(cangkang[0][1], (0, 0, *uk))
    lantai_luar = 40 if langit else 4.2
    poli(d, kam, [(-lantai_luar, 0, -2.6 if not langit else -40), (lantai_luar, 0, -2.6 if not langit else -40),
                  (lantai_luar, 0, 14), (-lantai_luar, 0, 14)], lantai, False)
    urat = tuple(int(v * 0.84) for v in lantai)
    for i in range(-8, 9):
        poli(d, kam, [(i * 0.6, 0.002, -2.6), (i * 0.6 + 0.025, 0.002, -2.6), (i * 0.6 + 0.025, 0.002, 9), (i * 0.6, 0.002, 9)], urat, False)
    for titik, warna in cangkang:
        poli(d, kam, titik, warna, False)

    benda_urut = []
    for sisi in benda:
        pusat = [sum(p[i] for s in sisi[:4] for p in s[0]) / 16 for i in range(3)]
        benda_urut.append((kam.lihat(pusat)[2], "balok", sisi))
    for x, gambar in tokoh:
        benda_urut.append((kam.lihat((x, 0.9, 0))[2], "tokoh", (x, gambar)))
    for _, jenis, isi in sorted(benda_urut, key=lambda b: -b[0]):
        if jenis == "balok":
            for titik, warna, normal in isi:
                if sum(normal[i] * (kam.pos[i] - titik[0][i]) for i in range(3)) > 0:
                    poli(d, kam, titik, warna)
            continue
        x, gambar = isi
        bayang = [(x + 0.4 * math.cos(k / 12 * math.tau), 0.005, 0.22 * math.sin(k / 12 * math.tau)) for k in range(12)]
        poli(d, kam, bayang, tuple(int(v * 0.68) for v in lantai), False)
        q = kam.lihat((x, 0, 0))
        if q[2] < DEKAT:
            continue
        skala = F * SS / q[2] / 340
        s2 = skala / 2
        kecil = gambar.resize((max(1, int(1200 * s2)), max(1, int(1600 * s2))), Image.LANCZOS)
        kx, ky = kam.layar(q)
        im.paste(kecil, (int(kx - 300 * skala), int(ky - 720 * skala)), kecil)
        d = ImageDraw.Draw(im)
    if nama == "warung":  # papan nama
        q = kam.lihat((0, 2.95, -2.75))
        from buat_video import teks
        px, py = kam.layar(q)
        teks(d, "WARUNG", px, py, int(F * SS * 0.42 / q[2]), "white", lebar=2000)
    return im.resize((W, H), Image.BILINEAR)
