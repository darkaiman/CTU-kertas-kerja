# Prompt untuk Claude Code: Enhance Video CTU dengan HyperFrames

> **Cara guna:** Buka Claude Code dalam satu folder kosong kat komputer sendiri (contoh `ctu-video/`), kemudian copy SEMUA teks dalam kotak di bawah (dari `MULA PROMPT` sampai `TAMAT PROMPT`) dan paste sebagai mesej pertama.
>
> **Sebelum mula, pastikan:**
> 1. Keempat-empat fail Google Drive di-share sebagai **"Anyone with the link → Viewer"**. Kalau tak, download tak jalan.
> 2. Komputer ada **Node.js 22.19+** dan **FFmpeg** (`node -v`, `ffmpeg -version`).
> 3. Python 3 ada (untuk `gdown` dan `whisper`).

---

```text
==================== MULA PROMPT ====================

Kau editor video aku untuk projek subjek CTU (kertas kerja / pembentangan universiti).
Video utama aku DAH SIAP. Tugas kau: ENHANCE video tu jadi lebih menarik, kemas
dan "viral-style" guna HyperFrames (HTML → MP4 by HeyGen), dan blend-in 3 klip
tambahan (gaya social experiment) ke dalam video utama. Buat semua kerja sampai
siap render MP4 akhir. Jangan berhenti tanya benda kecil, guna judgement sendiri;
tanya aku hanya kalau betul-betul tersekat.

## 0. Setup

1. Install HyperFrames skills dulu, lepas tu BACA skill `/hyperframes` sebelum
   tulis apa-apa composition (dia ada render contract + work loop):
     npx skills add heygen-com/hyperframes      # pilih "Core Skills"
     # atau tanpa picker:  npx hyperframes skills update
   Skill penting: /hyperframes, /hyperframes-cli, /hyperframes-registry,
   /media-use. Guna /hyperframes-registry SEBELUM bina apa-apa visual sendiri
   (transitions, kinetic captions, titles, overlays, camera moves dah ada).
2. Init projek:
     npx hyperframes init ctu-enhanced
     cd ctu-enhanced
3. Install tools:
     pip install gdown openai-whisper
   (Kalau whisper berat sangat, guna `faster-whisper` atau model `small`.)

## 1. Download semua footage

Simpan dalam `ctu-enhanced/assets/raw/`:

  # VIDEO UTAMA (dah siap, kena improve)
  gdown "https://drive.google.com/uc?id=1t4u2ZW-Llnbz4j8ebJI_e1J3lQ5ZBkS7" -O assets/raw/main.mp4

  # KLIP SOCIAL EXPERIMENT (untuk blend masuk video utama)
  gdown "https://drive.google.com/uc?id=12x3FYfgZQQyfAhba73CLv9lXOPUUA8DK" -O assets/raw/extra1.mp4
  gdown "https://drive.google.com/uc?id=1hgdu8qPgVH7wEnKOTDkIPhLgpt6LJQBI" -O assets/raw/extra2.mp4
  gdown "https://drive.google.com/uc?id=1GtDUxnrKlSBXOh8n_HFWhgcuvhwDZzQ7" -O assets/raw/extra3.mp4

Kalau gdown gagal (permission), BERHENTI dan suruh aku set share
"Anyone with the link". Kalau extension sebenar bukan .mp4 (contoh .mov),
rename ikut `ffprobe`.

## 2. Faham footage dulu (WAJIB sebelum edit)

Untuk SETIAP fail:
- `ffprobe` → durasi, resolusi, fps, orientasi (portrait 9:16 atau landscape 16:9), ada audio ke tak.
- Transcribe guna Whisper (bahasa Melayu, `--language ms`, keluarkan word-level
  timestamps / .srt + .json) → simpan dalam `assets/transcripts/`.
- Extract contact sheet (1 frame setiap 2–3 saat) dengan ffmpeg dan TENGOK
  gambar tu betul-betul — faham apa jadi dalam setiap scene: siapa cakap,
  reaksi orang, moment lawak, moment serius, moment "wow".
- Tulis `PLAN.md` yang ada:
  a) Ringkasan isi video utama + topik CTU yang dibentang.
  b) Senarai scene dengan timestamp (mula–tamat) + mood setiap scene
     (serius / lawak / terkejut / sedih / insight).
  c) Untuk setiap klip extra: apa isi dia, dan DI MANA paling sesuai
     masuk dalam video utama (padankan ikut topik/ayat yang tengah dicakap).
  d) Senarai "moment" untuk effect: di mana nak letak reaction/meme/zoom/SFX.
  Format akhir: ikut orientasi video utama (jangan tukar aspect ratio
  melainkan perlu).

## 3. Arah kreatif (gaya edit)

Tema: video ilmiah CTU tapi GAYA content creator / social experiment —
engaging macam TikTok/YouTube, tapi masih sopan dan sesuai untuk
assignment universiti (subjek CTU = nilai, etika, tamadun, Islam).
Jangan buat benda yang menghina, lucah, atau mempersendakan agama.

### A. Hook pembuka (3–5 saat pertama)
- Cold open: ambil moment paling menarik / soalan paling "kena" dari
  social experiment, letak di depan sebagai teaser dengan teks besar
  (contoh: "APA ORANG AWAM JAWAB? 🤔").
- Lepas tu title card beranimasi: tajuk projek + kod subjek CTU +
  nama ahli kumpulan (ambil dari video kalau ada; kalau tak jumpa,
  letak placeholder `[NAMA AHLI]` dan senaraikan dalam laporan akhir).

### B. Blend-in 3 klip social experiment
- Jangan tampal mentah-mentah. Blend ikut konteks:
  - B-roll potong masuk bila presenter cakap tentang benda berkaitan.
  - Picture-in-picture / split-screen (presenter vs respon orang awam).
  - Label kecil "📍 EKSPERIMEN SOSIAL" + nombor responden ("Responden #1").
  - Transition yang sesuai dari registry (whip, zoom cut, glitch ringan) —
    konsisten, jangan guna 10 jenis transition berbeza.
- Audio: duck audio video utama bila klip extra bercakap; crossfade
  pendek di setiap cut supaya tak ada "pop".
- Trim bahagian mati / senyap / blur dalam klip extra.

### C. Reaction & meme effects (bahagian "cool" dia)
Letak ikut EMOSI scene sebenar (berdasarkan transcript + frame yang kau
tengok), bukan rawak. Contoh:
- Moment terkejut / jawapan power → punch-in zoom laju + camera shake
  sikit + teks "WOW 😳" / "FUH!" + SFX whoosh/impact.
- Jawapan lawak / awkward → freeze frame + teks "💀" / "bruh..." /
  "eh kejap..." + SFX record scratch / "bonk".
- Jawapan salah / blur → overlay "❌ SALAH" ringan atau "🤨" + SFX buzzer.
- Jawapan betul / insight → "✅ BETUL!" / "💡 POINT!" + SFX ding.
- Moment sedih / menyentuh hati → slow zoom, vignette, warna sedikit
  desaturate, teks lembut, tiada meme.
- Sesekali "zoom ke muka" + teks "👀" bila orang berfikir lama.
- Emoji pop / sticker beranimasi, speech bubble, arrow menunjuk.
PENTING: buat meme-style guna TEKS + EMOJI + ANIMASI sendiri
(HTML/CSS/GSAP dalam HyperFrames). JANGAN download gambar meme /
template meme berhak cipta dari internet. SFX guna sumber bebas
(royalty-free) melalui skill /media-use.
Jangan over — kira-kira 1 effect besar setiap 8–15 saat, supaya isi
ilmiah masih jadi fokus.

### D. Kapsyen (subtitle) animasi
- Kapsyen Bahasa Melayu, word-by-word / kinetic (guna blok captions
  dari registry), highlight kata kunci CTU (contoh: "akhlak", "adab",
  "tamadun", "nilai", "etika", "masyarakat") dengan warna aksen.
- Betulkan ejaan hasil Whisper (nama, istilah Arab/Islam, istilah CTU).
- Kapsyen jangan tutup muka; letak di 1/3 bawah, ada stroke/shadow
  supaya jelas.

### E. Grafik ilmiah (bagi nampak "kertas kerja")
- Lower-third untuk setiap penyampai (nama + peranan).
- Bila sebut fakta / statistik / dalil / definisi → kad info beranimasi
  (quote card, key point, nombor naik/count-up, chart ringkas kalau ada data).
- Section header antara bahagian (Pengenalan → Objektif → Dapatan
  Eksperimen → Analisis → Kesimpulan) — ikut struktur sebenar video.
- Progress bar nipis di bawah (pilihan).

### F. Look & audio
- Colour grade ringan & konsisten untuk SEMUA klip supaya extra footage
  tak nampak lain sangat (warmth, contrast, saturation sikit).
- Normalize audio (loudnorm ~ -14 LUFS), kurangkan noise kalau ada.
- Muzik latar: perlahan, ambient/nasyid instrumental bebas royalti,
  di-duck bawah suara. Buat SATU versi dengan muzik dan SATU versi
  TANPA muzik (sesetengah pensyarah CTU lebih suka tanpa muzik).

### G. Penutup
- Rumusan / kesimpulan dalam 2–3 key point beranimasi.
- Credit: nama ahli, kod subjek, nama pensyarah (placeholder kalau tak tahu),
  universiti, "Terima kasih".
- Optional: blooper ringkas dari klip extra (5–8 saat) kalau ada moment lawak.

## 4. Cara bina dalam HyperFrames

- Ikut contract dalam skill /hyperframes (composition HTML, timing,
  animasi seekable, track/layer). Jangan teka API — rujuk skill & docs.
- Struktur projek yang kemas:
    assets/raw/          footage asal (jangan ubah)
    assets/proxy/        versi dipotong/trim/graded (ffmpeg)
    assets/sfx/          sound effects
    assets/transcripts/  whisper output
    compositions/        satu fail per bahagian (hook, title, scene-01..., outro)
    PLAN.md, EDIT_LOG.md
- Komponen reusable (reaction pop, meme caption, lower-third, label
  eksperimen) supaya gaya konsisten.
- Pre-trim footage dengan ffmpeg ke `assets/proxy/` dulu supaya render laju.

## 5. Kitaran kerja & QA

1. Bina bahagian demi bahagian. Lepas setiap bahagian: lint/check
   (`/hyperframes-cli`), extract beberapa frame dan TENGOK sendiri —
   pastikan teks tak terpotong, tak tutup muka, timing ngam dengan
   suara, emoji/meme kena dengan emosi scene.
2. `npx hyperframes preview` untuk check, kemudian `npx hyperframes render`.
3. Lepas render, tonton semula (sample frame setiap ~2 saat + check
   audio sync & loudness). Betulkan apa-apa yang pelik, render semula.
4. Output akhir dalam `ctu-enhanced/output/`:
   - `CTU_final_muzik.mp4`
   - `CTU_final_tanpa_muzik.mp4`
   - (bonus) `CTU_teaser_30s_9x16.mp4` untuk IG/TikTok
5. Tulis `EDIT_LOG.md`: senarai semua perubahan dengan timestamp
   (effect apa, di mana, kenapa), placeholder yang aku kena isi,
   dan bahagian yang kau tak pasti.

## 6. Checklist sebelum kata "siap"

- [ ] Semua 4 video di-download dan ditranscribe
- [ ] PLAN.md ditulis berdasarkan footage SEBENAR (bukan teka)
- [ ] Hook 3–5 saat + title card
- [ ] 3 klip social experiment di-blend ikut konteks, bukan ditampal
- [ ] Reaction/meme effect ikut emosi scene, tak berlebihan, sopan
- [ ] Kapsyen BM animasi, ejaan dibetulkan
- [ ] Lower-third, section header, kad info
- [ ] Colour & audio konsisten, tiada pop/klik, loudness ok
- [ ] Outro + credit
- [ ] 2 versi render (muzik / tanpa muzik) + EDIT_LOG.md
- [ ] Tiada gambar meme berhak cipta; SFX/muzik bebas royalti

Mula sekarang dengan Langkah 0. Update aku ringkas setiap kali satu fasa siap.

==================== TAMAT PROMPT ====================
```

---

## Prompt susulan (kalau nak adjust lepas tengok hasil)

- `Effect terlalu banyak / terlalu sikit — kurangkan/tambah jadi 1 setiap N saat, render semula.`
- `Kat minit 1:23 letak reaction "WOW 😳" + zoom, kat 2:10 buang meme tu.`
- `Tukar warna aksen kapsyen jadi hijau/emas, font lebih tebal.`
- `Buat versi 9:16 penuh untuk TikTok, reframe ikut muka.`
- `Isi placeholder: nama ahli = ..., pensyarah = ..., kod subjek = CTU...`
