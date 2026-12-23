# ceritastickman_rahmatdanil
Mesin video cerita stickman 3D (9:16, 1080p, 30 fps). Ceritanya bebas kamu tentukan.

Kebutuhan: Python 3.10+, `pip install -r requirements.txt`, dan ffmpeg.

```
python scripts/buat_video.py contoh/cerita.json contoh/transkrip.json -o contoh.mp4
```
Tambahkan file suara setelah transkrip untuk video bersuara. Sebagai skill Claude, unggah zip ini di menu Skills.

## Suara otomatis
```
python scripts/suara.py naskah.txt
```
Menghasilkan `suara.wav` dan `transkrip.json` memakai suara Piper Indonesia `id_ID-news_tts` (cadangan: eSpeak NG). Lisensi dataset suara ini belum dipastikan; periksa sebelum dipakai komersial. Di Claude cukup ketik: "buat video stickman tema ...".
