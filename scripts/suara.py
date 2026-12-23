#!/usr/bin/env python3
"""Suara otomatis bahasa Indonesia (Piper neural; cadangan eSpeak NG):  python suara.py naskah.txt  ->  suara.wav + transkrip.json"""
import argparse, ctypes as C, json, re, sys, wave
from array import array

def mesin():
    try:
        import espeakng_loader as L
        lib, data = C.CDLL(str(L.get_library_path())), str(L.get_data_path()).encode()
    except ImportError:
        from ctypes.util import find_library
        nama = find_library("espeak-ng")
        if not nama:
            sys.exit("Mesin suara belum ada. Jalankan: pip install espeakng-loader")
        lib, data = C.CDLL(nama), None
    laju = lib.espeak_Initialize(2, 0, data, 0)  # 2 = keluaran sinkron ke callback
    if laju <= 0 or lib.espeak_SetVoiceByName(b"id") != 0:
        sys.exit("eSpeak NG gagal dimulai.")
    return lib, laju

MODEL = "vits-piper-id_ID-news_tts-medium"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{MODEL}.tar.bz2"

def neural(lambat):
    """Fungsi teks -> (PCM 16-bit, laju). Model (~64 MB) diunduh sekali."""
    import os, tarfile, urllib.request
    from piper import PiperVoice, SynthesisConfig
    rumah = os.path.join(os.path.expanduser("~"), ".cache", "stickman_suara")
    berkas = os.path.join(rumah, MODEL, "id_ID-news_tts-medium.onnx")
    if not os.path.exists(berkas):
        os.makedirs(rumah, exist_ok=True)
        arsip = os.path.join(rumah, "model.tar.bz2")
        urllib.request.urlretrieve(URL, arsip)
        with tarfile.open(arsip) as t:
            t.extractall(rumah)
        os.remove(arsip)
    suara = PiperVoice.load(berkas)
    atur = SynthesisConfig(length_scale=lambat)

    def ucap(teks):
        hasil = list(suara.synthesize(teks, syn_config=atur))
        return b"".join(h.audio_int16_bytes for h in hasil), hasil[0].sample_rate
    return ucap

def robot(kecepatan):
    lib, laju = mesin()
    potongan = bytearray()

    @C.CFUNCTYPE(C.c_int, C.POINTER(C.c_short), C.c_int, C.c_void_p)
    def terima(wav, n, events):
        if wav and n > 0:
            potongan.extend(C.string_at(wav, n * 2))
        return 0

    lib.espeak_SetSynthCallback(terima)
    lib.espeak_SetParameter(1, kecepatan, 0)

    def ucap(teks):
        potongan.clear()
        isi = teks.encode("utf-8")
        lib.espeak_Synth(isi, C.c_size_t(len(isi) + 1), 0, 1, 0, 1, None, None)
        lib.espeak_Synchronize()
        return bytes(potongan), laju
    ucap.simpan = terima
    return ucap

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("naskah")
    p.add_argument("--lambat", type=float, default=1.05, help="1.0 normal, lebih besar lebih pelan")
    a = p.parse_args()
    teks = open(a.naskah, encoding="utf-8").read()
    frasa = [f for f in re.split(r'(?<=[.!?])["”]?\s+', teks.strip()) if f]
    if not frasa:
        sys.exit("Naskah kosong.")
    try:
        ucap = neural(a.lambat)
        print("Suara: Piper (natural)")
    except Exception as e:
        ucap = robot(150)
        print(f"PERINGATAN: suara natural gagal ({e}); memakai suara robot eSpeak.")
    semua, kata, laju = bytearray(), [], 0
    for f in frasa:
        pcm, laju = ucap(f)
        if not semua:
            semua.extend(bytes(int(laju * 0.1) * 2))
        sampel = array("h", pcm)
        bunyi = [i for i, v in enumerate(sampel) if abs(v) > 300]
        if not bunyi:
            continue
        sampel = sampel[bunyi[0]:bunyi[-1] + 1]
        mulai, lama = len(semua) / 2 / laju, len(sampel) / laju
        daftar = f.split()
        total = sum(len(k) + 1 for k in daftar)
        t = mulai
        for k in daftar:  # waktu per kata diperkirakan dari panjang kata
            d = lama * (len(k) + 1) / total
            kata.append({"text": k, "start": round(t, 3), "end": round(t + d * 0.92, 3)})
            t += d
        semua.extend(sampel.tobytes())
        semua.extend(bytes(int(laju * (0.45 if f.rstrip('"”')[-1] in ".!?" else 0.2)) * 2))
    with wave.open("suara.wav", "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(laju)
        w.writeframes(bytes(semua))
    json.dump({"words": kata}, open("transkrip.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Selesai: suara.wav ({len(semua) / 2 / laju:.1f} detik), transkrip.json")

if __name__ == "__main__":
    main()
