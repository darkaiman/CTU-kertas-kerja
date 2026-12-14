# Log Suntingan Video CTU: FOMO

Video akhir: 10:49, 1920x1080 30fps. Render dengan HyperFrames, audio dicampur semula dengan ffmpeg.

## Susunan
| Masa | Bahagian |
|---|---|
| 0:00 | Tajuk "FOMO" (notifikasi telefon dan huruf hentak) |
| 0:05 | Video asal bahagian 1 (Mini Podcast, REC, Pesanan kepada orang FOMO) |
| 3:03 | Kad "Eksperimen Sosial" |
| 3:06 | Temu bual Responden #1 (penuh, 92 s) |
| 4:39 | Temu bual Responden #2 (penuh, 104 s), dengan kad soalan |
| 6:22 | Kad "Data" dan survey (29 responden, 4 dapatan) |
| 6:59 | Video asal bahagian 2 (Episod 2: FOMO atau Minat?) |
| 10:30 | Penutup: senarai semak, Surah Al-Furqan 25:67 (parafrasa), Terima kasih |

## Audio
- Temu bual: suara diasingkan daripada lagu latar (UVR-MDX-NET-Voc_FT, offline). Suara diratakan dan dijelaskan, lagu diturunkan dan dikecilkan lagi bila ada orang bercakap (`tools/voice_boost.sh`).
- Semua bahagian disamakan pada kira-kira -14.5 LUFS. Bahagian grafik guna muzik latar daripada video asal (`tools/mix.py`).
- SFX: CC0, SFX Kit oleh Wyzowl (pakej npm `@fastmotion/sfx`).

## Perlu disemak atau diisi sendiri
- Caption temu bual: tidak dibuat, kumpulan tambah sendiri.
- Kredit penutup: teks lalai "PROJEK KERTAS KERJA CTU". Tukar pemboleh ubah `credit` di `compositions/outro.html` untuk nama ahli kumpulan, pensyarah dan kod kursus.
- Kad soalan Responden #2 ialah parafrasa daripada bunyi soalan.
- Ayat Al-Furqan 25:67 ialah parafrasa. Semak dengan terjemahan rasmi jika perlu.

## Bina semula
`python3 tools/build.py <projek> plan.json`, kemudian `hyperframes render`, kemudian `python3 tools/mix.py <projek> beds.json mix.wav`, kemudian mux.
Fail media tidak disimpan dalam repo (terlalu besar).
