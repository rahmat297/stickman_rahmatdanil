---
name: ceritastickman-rahmatdanil
description: Buat video cerita stickman 3D 9:16 (Reels/Shorts) dari cerita pilihan pengguna, suara narasi, dan transkrip JSON bertiming kata. Pakai saat pengguna minta video stickman.
---

# Cerita Stickman (Rahmat Danil)

Cerita ditentukan pengguna. Jangan memaksakan tema.

## Alur
1. Tanyakan cerita atau naskahnya (kalau belum ada, bantu tulis sesuai tema pengguna).
2. Minta file suara dan transkrip JSON bertiming kata (ElevenLabs atau `{"words":[{"text","start","end"}]}`).
3. Tulis `cerita.json` (format: `contoh/cerita.json`).
4. Cek beberapa frame: `python scripts/buat_video.py cerita.json transkrip.json --preview 1,8,20`
5. Render: `python scripts/buat_video.py cerita.json transkrip.json suara.mp3 -o hasil.mp4`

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
