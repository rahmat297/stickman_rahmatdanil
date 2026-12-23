---
name: ceritastickman-rahmatdanil
description: Buat video cerita stickman 3D 9:16 (Reels/Shorts) dari tema atau cerita pilihan pengguna, dengan suara otomatis atau suara milik pengguna. Pakai saat pengguna minta video stickman.
---

# Cerita Stickman (Rahmat Danil)

Cerita ditentukan pengguna. Jangan memaksakan tema.

## Alur
Pengguna cukup memberi tema. Langsung buat videonya tanpa banyak bertanya.
1. `pip install -r requirements.txt` (sekali).
2. Tulis naskah 60-80 kata sesuai tema ke `naskah.txt`. Tulis angka dengan huruf.
3. Kalau pengguna TIDAK mengunggah suara: `python scripts/suara.py naskah.txt` (menghasilkan `suara.wav` dan `transkrip.json`).
   Kalau pengguna mengunggah suara dan transkrip JSON, pakai file mereka.
4. Tulis `cerita.json` (format: `contoh/cerita.json`).
5. Cek beberapa frame: `python scripts/buat_video.py cerita.json transkrip.json --preview 1,8,20`
6. Render: `python scripts/buat_video.py cerita.json transkrip.json suara.wav -o hasil.mp4`, lalu berikan file MP4.

Suara otomatis memakai Piper (model diunduh sekali dari GitHub). Kalau unduhan gagal, skrip memakai suara robot; beri tahu pengguna.

## Isi cerita.json
- `mulai`, `pada`: frasa persis dari transkrip, atau angka detik.
- `latar`: kamar, jalan, warung, malam, chat, polos.
- `pose`: diam, jalan, tunjuk, pikir, kaget, angkat, sedih, senang.
- `mood`: netral, senang, sedih, kaget, cemas.
- `x`: posisi 0–1. `warna`: warna baju. `rambut`: warna, atau "" untuk botak.
- `kartu`: teks di layar, tampil maksimal 3 sekaligus.

## Templat
Untuk cerita dilema/pilihan, salin `contoh/templat.json` lalu isi bagian kosong: nama, `mulai`, `pada`, dan `teks`. Pakai `{tokoh}` dan `{teman}` di teks. Gerak kamera 3D: dekat, jauh, geser (memutar), diam. `dari` (0–1) membuat tokoh berjalan masuk.

## Hemat credit
Cek 3 frame, render sekali, perbaiki hanya adegan yang salah, balas singkat.
