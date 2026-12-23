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

def stickman(d, x, t, a):
    pose, mood = a.get("pose", "diam"), a.get("mood", "netral")
    if pose not in POSE:
        sys.exit(f"Pose tidak dikenal: {pose}. Pilihan: {', '.join(POSE)}")
    y = 1570 + math.sin(t * 2.5) * 5
    pinggul, bahu = (x, y - 250), (x, y - 470 + (20 if pose == "sedih" else 0))
    ayun = math.sin(t * 7) * 60 if pose == "jalan" else 0

    def anggota(titik, tebal=22):
        d.line(titik, fill=INK, width=tebal, joint="curve")
        for px, py in (titik[0], titik[-1]):
            d.ellipse([px - tebal / 2, py - tebal / 2, px + tebal / 2, py + tebal / 2], fill=INK)

    anggota([pinggul, (x - 45 + ayun / 2, y - 125), (x - 75 + ayun, y)])
    anggota([pinggul, (x + 45 - ayun / 2, y - 125), (x + 75 - ayun, y)])
    d.rounded_rectangle([x - 65, bahu[1] - 20, x + 65, pinggul[1] + 20], 60, fill=a.get("warna", "#3f8efc"), outline=INK, width=8)
    for sisi, (siku, telapak) in zip((-1, 1), POSE[pose]):
        o = (x + sisi * 55, bahu[1] + 20)
        anggota([o, (o[0] + siku[0], o[1] + siku[1]), (o[0] + telapak[0], o[1] + telapak[1])])
    kx, ky = x, bahu[1] - 145
    d.rounded_rectangle([kx - 130, ky - 130, kx + 130, ky + 130], 105, fill="white", outline=INK, width=10)
    rambut = a.get("rambut", "#2a1c14")
    if rambut:
        d.chord([kx - 135, ky - 150, kx + 135, ky + 60], 180, 360, fill=rambut)
    kedip = (t % 3.2) < 0.12
    for sisi in (-1, 1):
        ex, ey = kx + sisi * 48, ky + 5
        r = 22 if mood == "kaget" else 14
        d.ellipse([ex - r, ey - (3 if kedip else r), ex + r, ey + (3 if kedip else r)], fill=INK)
        if mood in ("sedih", "cemas"):  # alis naik di bagian dalam
            d.line([ex - sisi * 25, ey - 52, ex + sisi * 25, ey - 32], fill=INK, width=10)
    m = ky + 70
    if mood == "senang":
        d.arc([kx - 45, m - 45, kx + 45, m + 20], 20, 160, fill=INK, width=11)
    elif mood == "sedih":
        d.arc([kx - 40, m, kx + 40, m + 55], 200, 340, fill=INK, width=11)
    elif mood == "kaget":
        d.ellipse([kx - 20, m - 15, kx + 20, m + 30], fill=INK)
    elif mood == "cemas":
        d.line([(kx - 40 + i * 20, m + (10 if i % 2 else -2)) for i in range(5)], fill=INK, width=9)
    else:
        d.line([kx - 30, m, kx + 30, m], fill=INK, width=10)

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
            lapis = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            stickman(ImageDraw.Draw(lapis), 540, lokal, b)
            daftar.append((tx, lapis.crop((240, 850, 840, 1650))))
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
