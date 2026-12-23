#!/usr/bin/env python3
"""Video cerita stickman 3D 9:16.  python buat_video.py cerita.json transkrip.json [suara.mp3] -o hasil.mp4"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from dunia3d import Kamera, render

W, H, FPS = 1080, 1920, 30
INK = (27, 27, 34)
FONTS = ["C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
_cache = {}

def font(size):
    if size not in _cache:
        path = next((p for p in FONTS if os.path.exists(p)), None)
        _cache[size] = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    return _cache[size]

def baca_kata(path):
    data = json.load(open(path, encoding="utf-8"))
    raw = data.get("words") or [w for s in data.get("segments", []) for w in s.get("words", [])]
    kata = [(w["text"].strip(), float(w.get("start_time", w.get("start"))), float(w.get("end_time", w.get("end"))))
            for w in raw if w.get("text", "").strip()]
    if not kata:
        sys.exit("Transkrip tidak punya waktu per kata.")
    return kata

def bersih(s):
    return re.sub(r"\W", "", s.lower())

def cari(kata, frasa, mulai=0.0):
    """Waktu mulai frasa (atau angka detik) setelah `mulai`."""
    if isinstance(frasa, (int, float)):
        return float(frasa)
    cari_ = [bersih(x) for x in frasa.split()]
    for i in range(len(kata)):
        if kata[i][1] >= mulai - 0.01 and [bersih(k[0]) for k in kata[i:i + len(cari_)]] == cari_:
            return kata[i][1]
    sys.exit(f"Frasa tidak ada di transkrip: {frasa!r}")

def teks(d, s, x, y, size, warna=INK, lebar=900, garis=0):
    f, baris = font(size), [""]
    for k in s.split():
        coba = (baris[-1] + " " + k).strip()
        if d.textlength(coba, font=f) > lebar and baris[-1]:
            baris.append(k)
        else:
            baris[-1] = coba
    for i, b in enumerate(baris):
        d.text((x, y + (i - (len(baris) - 1) / 2) * size * 1.25), b, font=f, fill=warna, anchor="mm",
               stroke_width=garis, stroke_fill=INK)

LATAR = ("kamar", "jalan", "warung", "malam", "chat", "polos")

def latar(nama):
    if nama not in LATAR:
        sys.exit(f"Latar tidak dikenal: {nama}. Pilihan: {', '.join(LATAR)}")
    return nama

# pose: (tangan kiri: siku, telapak), (tangan kanan: siku, telapak); relatif dari bahu
POSE = {
    "diam":   (((-85, 100), (-105, 210)), ((85, 100), (105, 210))),
    "jalan":  (((-80, 100), (-60, 200)), ((80, 100), (60, 200))),
    "tunjuk": (((-85, 100), (-105, 210)), ((120, 20), (240, -20))),
    "pikir":  (((-70, 110), (30, 130)), ((110, 80), (40, -40))),
    "kaget":  (((-140, -10), (-190, -130)), ((140, -10), (190, -130))),
    "angkat": (((-85, 100), (-105, 210)), ((130, 30), (170, -90))),
    "sedih":  (((-50, 120), (-55, 240)), ((50, 120), (55, 240))),
    "senang": (((-120, -60), (-170, -200)), ((120, -60), (170, -200))),
}

def stickman(t, a):
    """Papan tokoh 600x800 (digambar 2x agar halus), kaki di (300, 720)."""
    pose, mood = a.get("pose", "diam"), a.get("mood", "netral")
    if pose not in POSE:
        sys.exit(f"Pose tidak dikenal: {pose}. Pilihan: {', '.join(POSE)}")
    S = 2
    im = Image.new("RGBA", (600 * S, 800 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda *v: [c * S for c in v]

    def bulat(px, py, r, isi=INK):
        d.ellipse(P(px - r, py - r, px + r, py + r), fill=isi)

    def anggota(titik, ujung):
        d.line([(px * S, py * S) for px, py in titik], fill=INK, width=20 * S, joint="curve")
        bulat(*titik[0], 10)
        bulat(*titik[1], 10)
        ujung(*titik[-1])

    def tangan(px, py):
        bulat(px, py, 27)
        bulat(px - 7, py - 8, 7, (78, 78, 92))

    def sepatu(sisi):
        def gambar(px, py):
            d.ellipse(P(px - 34 + sisi * 12, py - 20, px + 34 + sisi * 12, py + 18), fill=INK)
            d.ellipse(P(px - 16 + sisi * 14, py - 14, px + 6 + sisi * 14, py - 4), fill=(78, 78, 92))
        return gambar

    x, y = 300, 705 + math.sin(t * 2.5) * 3
    pinggul, by = y - 215, y - 420 + (18 if pose == "sedih" else 0) + math.sin(t * 2.5 + 1) * 3
    ayun = math.sin(t * 7) * 55 if pose == "jalan" else 0
    for sisi in (-1, 1):
        g = sisi * ayun
        anggota([(x + sisi * 25, pinggul), (x + sisi * 42 - g / 2, y - 112), (x + sisi * 58 - g, y)], sepatu(sisi))

    warna = a.get("warna", "#3f8efc")
    badan = P(x - 68, by - 15, x + 68, pinggul + 22)
    d.rounded_rectangle(badan, 58 * S, fill=warna)
    gelap = tuple(int(int(warna[i:i + 2], 16) * 0.76) for i in (1, 3, 5))
    topeng = Image.new("L", im.size, 0)
    ImageDraw.Draw(topeng).rounded_rectangle(badan, 58 * S, fill=255)
    bayang = Image.new("L", im.size, 0)
    ImageDraw.Draw(bayang).rectangle(P(x + 25, by - 20, x + 80, pinggul + 30), fill=255)
    bayang.paste(0, mask=Image.eval(topeng, lambda v: 255 - v))
    im.paste(gelap, (0, 0), bayang)
    d.rounded_rectangle(badan, 58 * S, outline=INK, width=8 * S)

    for sisi, (siku, telapak) in zip((-1, 1), POSE[pose]):
        o = (x + sisi * 56, by + 30)
        goyang = math.sin(t * 3 + sisi) * 5
        anggota([o, (o[0] + siku[0], o[1] + siku[1]), (o[0] + telapak[0], o[1] + telapak[1] + goyang)], tangan)

    kx, ky = x + math.sin(t * 1.7) * 3, by - 135
    kepala = P(kx - 140, ky - 132, kx + 140, ky + 132)
    d.rounded_rectangle(kepala, 112 * S, fill=(232, 234, 240))
    d.rounded_rectangle(P(kx - 140, ky - 132, kx + 112, ky + 122), 108 * S, fill="white")
    d.rounded_rectangle(kepala, 112 * S, outline=INK, width=9 * S)

    rambut = a.get("rambut", "#2a1c14")
    if rambut:  # massa rambut berponi, bercambang, dan berkilau
        def kurva(p0, p1, p2, p3, n=14):
            return [tuple(((1 - u) ** 3 * p0[i] + 3 * (1 - u) ** 2 * u * p1[i] + 3 * (1 - u) * u * u * p2[i] + u ** 3 * p3[i] + (kx, ky)[i]) * S
                          for i in (0, 1)) for u in (j / n for j in range(n + 1))]
        bentuk = (kurva((-146, 12), (-176, -120), (-80, -182), (20, -170))
                  + kurva((20, -170), (120, -178), (168, -92), (146, 12))
                  + kurva((146, 12), (132, 8), (124, -22), (116, -52))
                  + kurva((116, -52), (76, -48), (36, -74), (18, -96))
                  + kurva((18, -96), (-12, -52), (-70, -42), (-112, -56))
                  + kurva((-112, -56), (-124, -28), (-130, 6), (-146, 12)))
        d.polygon(bentuk, fill=rambut)
        d.line(bentuk + bentuk[:1], fill=INK, width=8 * S, joint="curve")
        kilau = tuple(min(255, int(rambut[i:i + 2], 16) + 70) for i in (1, 3, 5))
        d.line(kurva((-108, -108), (-78, -148), (-30, -158), (4, -148)), fill=kilau, width=17 * S, joint="curve")
        d.line(kurva((34, -144), (48, -141), (60, -137), (70, -131)), fill=kilau, width=11 * S, joint="curve")

    kedip = (t % 3.2) < 0.12
    for sisi in (-1, 1):
        ex, ey = kx + sisi * 52, ky + 8
        if kedip:
            d.line(P(ex - 17, ey, ex + 17, ey), fill=INK, width=9 * S)
        else:
            r = 23 if mood == "kaget" else 17
            d.ellipse(P(ex - r * 0.85, ey - r, ex + r * 0.85, ey + r), fill=INK)
            bulat(ex + 5, ey - 7, 6, "white")
        naik = -18 if mood == "kaget" else 0
        miring = 11 if mood in ("sedih", "cemas") else 0
        d.line(P(ex - sisi * 22, ey - 42 + naik - miring, ex + sisi * 22, ey - 42 + naik + miring), fill=INK, width=9 * S)
    for sisi in (-1, 1):
        d.ellipse(P(kx + sisi * 94 - 17, ky + 38, kx + sisi * 94 + 17, ky + 56), fill=(255, 190, 185))
    m = ky + 70
    if mood == "senang":
        d.chord(P(kx - 40, m - 34, kx + 40, m + 28), 0, 180, fill=INK)
    elif mood == "sedih":
        d.arc(P(kx - 36, m, kx + 36, m + 46), 205, 335, fill=INK, width=10 * S)
    elif mood == "kaget":
        d.ellipse(P(kx - 19, m - 16, kx + 19, m + 30), fill=INK)
    elif mood == "cemas":
        d.line([c * S for i in range(5) for c in (kx - 36 + i * 18, m + (9 if i % 2 else -2))], fill=INK, width=8 * S, joint="curve")
    else:
        d.arc(P(kx - 30, m - 28, kx + 30, m + 12), 40, 140, fill=INK, width=9 * S)
    return im

def potongan(kata):
    hasil, grup = [], []
    for i, k in enumerate(kata):
        grup.append(k)
        if len(grup) == 3 or k[0].rstrip('"”').endswith((".", "?", "!", ",")) or i == len(kata) - 1:
            hasil.append((grup[0][1], grup[-1][2], " ".join(g[0] for g in grup)))
            grup = []
    return hasil

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cerita"), p.add_argument("transkrip"), p.add_argument("suara", nargs="?")
    p.add_argument("-o", "--output", default="hasil.mp4")
    p.add_argument("--preview", help="detik dipisah koma; simpan PNG saja")
    x = p.parse_args()
    cerita = json.load(open(x.cerita, encoding="utf-8"))
    kata, adegan = baca_kata(x.transkrip), cerita["adegan"]

    def isi(s_):
        for k, v in cerita.get("nama", {}).items():
            s_ = s_.replace("{" + k + "}", v)
        return s_.strip()
    t0 = 0.0
    for i, s in enumerate(adegan):
        t0 = 0.0 if i == 0 else (cari(kata, s["mulai"], t0 + 0.01) if s["mulai"] != "" else kata[-1][2] * i / len(adegan))
        s["_t"], s["_bg"] = t0, latar(s.get("latar", "polos"))
        for c in s.get("kartu", []):
            c["_t"] = cari(kata, c["pada"], t0) if c.get("pada") else t0 + 0.4
    subs, durasi = potongan(kata), kata[-1][2] + 0.6

    halus = lambda v: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, v)))

    def dunia(i, t):
        s = adegan[i]
        lokal = t - s["_t"]
        akhir = adegan[i + 1]["_t"] if i + 1 < len(adegan) else durasi
        u = halus(lokal / max(0.5, akhir - s["_t"]))
        gerak = s.get("kamera", ["dekat", "geser", "jauh"][i % 3])
        yaw, pitch, jarak = {"dekat": (-14 + 14 * u, 8, 5.8 - 1.6 * u), "jauh": (10 - 6 * u, 6 + 7 * u, 4.4 + 1.4 * u),
                             "geser": (-24 + 48 * u, 9, 5.2), "diam": (0, 8, 5.0)}[gerak]
        kam = Kamera(yaw + math.sin(t * 0.9) * 0.8, pitch + math.cos(t * 0.7) * 0.5, jarak)
        daftar = []
        for a in s.get("tokoh", [{}]):
            tx = (a.get("x", 0.5) - 0.5) * 3
            b = dict(a)
            if "dari" in a and lokal < 1.8:  # berjalan masuk
                mulai = (a["dari"] - 0.5) * 6
                tx = mulai + (tx - mulai) * halus(lokal / 1.8)
                b["pose"] = "jalan"
            daftar.append((tx, stickman(lokal, b)))
        return render(s["_bg"], kam, daftar)

    def frame(t):
        i = [j for j, s in enumerate(adegan) if s["_t"] <= t][-1]
        s = adegan[i]
        im = dunia(i, t)
        p = (t - s["_t"]) / 0.3
        if i and p < 1:  # transisi geser cepat
            g = int(W * halus(p))
            lama = dunia(i - 1, s["_t"])
            campur = Image.new("RGB", (W, H))
            campur.paste(lama, (-g, 0))
            campur.paste(im, (W - g, 0))
            kecil = campur.resize((int(W / (1 + 14 * math.sin(math.pi * p))), H), Image.BILINEAR)
            im = kecil.resize((W, H), Image.BILINEAR)
        d = ImageDraw.Draw(im)
        aktif = [c for c in s.get("kartu", []) if t >= c["_t"] and isi(c["teks"])]
        n = 0
        for c in aktif[-4:]:
            u = min(1, (t - c["_t"]) / 0.3)
            sk = 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2  # muncul membal
            if sk <= 0.05:
                continue
            posisi = c.get("posisi")
            if posisi:
                cx, cy, lw, th = (285 if posisi == "kiri" else 795), 520, 235 * sk, 140 * sk
            else:
                cx, cy, lw, th = 540, 250 + n * 200, 420 * sk, 85 * sk
                n += 1
            d.rounded_rectangle([cx - lw, cy - th, cx + lw, cy + th], 40, fill=c.get("warna", "white"), outline=INK, width=7)
            teks(d, isi(c["teks"]), cx, cy, max(1, int(54 * sk)), lebar=max(1, int(lw * 1.85)))
        for a_, b_, s_ in subs:
            if a_ <= t <= b_ + 0.25:
                teks(d, s_, 540, 1680, 66, "white", garis=7)
                break
        return im

    if x.preview:
        for v in x.preview.split(","):
            frame(float(v)).save(f"preview_{v}.png")
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if x.suara:
        cmd += ["-i", x.suara, "-c:a", "aac", "-af", "apad", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", x.output]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(durasi * FPS)):
        proc.stdin.write(frame(n / FPS).tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg gagal")
    print("Selesai:", x.output)

if __name__ == "__main__":
    main()
