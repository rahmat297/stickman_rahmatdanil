#!/usr/bin/env python3
"""Video cerita stickman 2D 9:16.  python buat_video.py cerita.json transkrip.json [suara.mp3] -o hasil.mp4"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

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

def latar(nama):
    warna = {"kamar": ("#f3d9b1", "#b98358"), "jalan": ("#bfe3ff", "#9a9a9a"), "warung": ("#bfe3ff", "#c9b48f"),
             "malam": ("#1d2747", "#2c3350"), "chat": ("#1f2a40", "#1f2a40"), "polos": ("#fff4e4", "#f0dcc0")}
    if nama not in warna:
        sys.exit(f"Latar tidak dikenal: {nama}. Pilihan: {', '.join(warna)}")
    atas, bawah = warna[nama]
    im = Image.new("RGB", (W, H), atas)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1450, W, H], fill=bawah)
    if nama == "kamar":
        d.rectangle([90, 640, 350, 900], fill="#cfeaff", outline="white", width=18)
        d.line([220, 640, 220, 900], fill="white", width=12)
    if nama == "warung":
        d.rectangle([120, 760, 960, 1450], fill="#7fb8b8", outline=INK, width=7)
        d.polygon([(70, 780), (1010, 780), (920, 620), (160, 620)], fill="#c0453c", outline=INK)
        teks(d, "WARUNG", 540, 700, 80, "white")
    if nama == "malam":
        d.ellipse([780, 140, 930, 290], fill="#fff1b0")
    return im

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
    y = 1620 + math.sin(t * 2.5) * 5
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
    kata, adegan = baca_kata(x.transkrip), json.load(open(x.cerita, encoding="utf-8"))["adegan"]
    t0 = 0.0
    for i, s in enumerate(adegan):
        t0 = 0.0 if i == 0 else cari(kata, s["mulai"], t0 + 0.01)
        s["_t"], s["_bg"] = t0, latar(s.get("latar", "polos"))
        for c in s.get("kartu", []):
            c["_t"] = cari(kata, c["pada"], t0) if "pada" in c else t0
    subs, durasi = potongan(kata), kata[-1][2] + 0.6

    def frame(t):
        s = [s for s in adegan if s["_t"] <= t][-1]
        im = s["_bg"].copy()
        d = ImageDraw.Draw(im)
        for a in s.get("tokoh", [{}]):
            stickman(d, a.get("x", 0.5) * W, t - s["_t"], a)
        aktif = [c for c in s.get("kartu", []) if t >= c["_t"]][-3:]
        for i, c in enumerate(aktif):
            skala = min(1, 0.6 + (t - c["_t"]) * 2.5)
            y, lw, th = 230 + i * 210, 420 * skala, 90 * skala
            d.rounded_rectangle([540 - lw, y - th, 540 + lw, y + th], 40, fill=c.get("warna", "white"), outline=INK, width=7)
            teks(d, c["teks"], 540, y, int(54 * skala), lebar=780 * skala)
        for a_, b_, s_ in subs:
            if a_ <= t <= b_ + 0.25:
                teks(d, s_, 540, 1700, 66, "white", garis=7)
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
