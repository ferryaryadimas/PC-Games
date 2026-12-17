# 🗺️ ROADMAP — Point Coffee Barista Simulator

> Rencana perbaikan & fitur agar game naik kelas jadi **professional**.
> Disusun dari hasil audit kode (2026-12-17) terhadap `index.html` (6.851 baris),
> `sw.js`, `manifest.webmanifest`, dan suite test `test_v4.py` (55 cek).

**Cara pakai dokumen ini:**
- Kerjakan per fase, urut P0 → P1 → P2 → fitur.
- Tiap item punya **Kriteria selesai** — kalau ada test, tambahkan cek baru ke
  `test_v4.py` dengan penamaan lanjutan (BARU27, BARU28, …).
- Setelah tiap rilis: ikuti **Checklist Rilis4 langkah** (lihat bawah) —
  stempel versi wajib naik bersamaan di4 file.

---

## ✅ Status

| Fase | Isi | Status |
|---|---|---|
| 0 | Bug P0 (eksploit & kehilangan data) | ✅ Selesai (2026-12-17) — 64/64 tes LULUS |
| 1 | Bug P1 (konsistensi & keamanan) | 🟡 Sebagian —1.2 self-host font selesai (ikut Fase 0) |
| 2 | Bug P2 (a11y/perf/polish) | ⬜ Belum |
| 3 | Kontrol keyboard + layout desktop | ⬜ Belum |
| 4 | Toko & Upgrade (money sink) | ⬜ Belum |
| 5 | Mode baru (Endless / Time Attack / Daily) | ⬜ Belum |
| 6 | Pelanggan hidup + mini-game skill | ⬜ Belum |
| 7 | Progresi & sosial (quest, lencana, share) | ⬜ Belum |
| 8 | Kualitas rilis (CI, i18n, aksesibilitas, SEO) | ⬜ Belum |

---

## FASE 0 — 🐛 Bug P0: eksploit & kehilangan data (URGEN)

> Menyentuh data/keuangan pemain. Kerjakan dulu sebelum fitur apa pun.

### ✅ 0.1 Eksploit difficulty & petunjuk di tengah shift
- **Masalah:** `serveDrink()` membaca `settings.difficulty` dan
  `settings.showHints` secara **live** (`index.html` L6364-6368). Pemain bisa
  Pause → Pengaturan → ganti **Pro** sesaat sebelum tekan Sajikan → dapat bonus
  +Rp2.000/cup tanpa menanggung pelanggan yang lebih cepat habis. Sama, matikan
  "Petunjuk" detik sebelum sajikan → bonus +Rp2.000 gratis.
- **Fix:** snapshot saat `startShift()`:
  ```js
  shift.difficulty = settings.difficulty;   // bekukan
  shift.hintsOn    = settings.showHints;
  ```
  Pakai `shift.difficulty` / `shift.hintsOn` di `serveDrink()`,
  `requestNextCustomer()`, dan `startShift()` — bukan `settings.*` lagi.
- **Kriteria selesai:**
  - Ganti difficulty/hints dari modal Pengaturan saat shift berjalan **tidak**
    mengubah bonus/kesabaran shift yang sedang berjalan (berlaku di shift berikutnya).
  - Test baru: register → mulai shift → ganti ke Pro via pause → sajikan →
    tips tidak memakai `diffCfg.bonus` Pro.

### ✅ 0.2 Omzet shift hilang tanpa konfirmasi
- **Masalah:** `quitShiftToLobby()` (L5526) mengakhiri shift **tanpa
  `finishShift()`** — omzet yang terlihat di HUD lenyap sekali tap, tanpa
  peringatan.
- **Fix:** dialog konfirmasi sebelum quit:
  *"Omzet RpXX belum disimpan. Yakin kembali ke lobby?"*
  Opsi: (a) batal, (b) tutup shift (`finishShift()` dulu, baru ke lobby).
- **Kriteria selesai:** tap "Kembali ke Lobby" saat shift aktif selalu
  memunculkan konfirmasi; pilih "Selesaikan Shift" → omzet masuk & summary tampil.

### ✅ 0.3 Tab ditutup di tengah shift = hilang total
- **Masalah:** tidak ada handler `pagehide`/`beforeunload`; save settings
  debounce400ms — tab ditutup tepat setelah toggle → setting hilang; shift
  berjalan tidak pernah di-snapshots.
- **Fix:**
  1. `pagehide` → flush segera: batal debounce, panggil `saveSettingsData()`.
  2. Snapshot ringan shift (revenue, tips, servedCount, day) ke localStorage
     setiap ±10 detik saat shift aktif.
  3. Saat load, kalau snapshot shift ada & shift belum selesai → tawarkan
     *"Lanjutkan shift terakhir?"* (lanjutkan / buang).
- **Kriteria selesai:**
  - Toggle setting lalu tutup tab dalam <400ms → setting tetap tersimpan.
  - Test: mulai shift → tutup halaman → buka lagi → muncul opsi lanjutkan.

### ✅ 0.4 Dua tab saling timpa (multi-tab clobber)
- **Masalah:** nol listener event `storage`. Tab lama (Hari 3) bisa menimpa
  tab baru (Hari 5) — last-write-wins, progres mundur.
- **Fix:**
  1. Saat save, selalu tulis `updatedAt: Date.now()` (sudah ada — pastikan
     ikut di semua jalur save lokal).
  2. Listener `window.addEventListener('storage', …)`: kalau `updatedAt` di
     key lain lebih baru dari milik tab ini → tampilkan toast
     *"Progres diperbarui di tab lain"* + muat ulang data.
  3. Optional: `BroadcastChannel('pc-sync')` untuk notifikasi antar tab.
- **Kriteria selesai:** buka2 tab, main di tab A (Hari naik), tab B deteksi
  perubahan → tidak menimpa, ikut menampilkan Hari terbaru.

---

## FASE 1 — 🐛 Bug P1: konsistensi & keamanan

### 1.1 Test hook terbuka di produksi (curang via console)
- **Masalah:** `PC_TEST_REFRESH`, `PC_TEST_FINISH`, `PC_DEBUG` global
  (L2401-2403) — pemain bisa isi ulang kesabaran / akhiri shift dari console.
- **Fix:** bungkus dengan gate:
  ```js
  const DEBUG = ['localhost', '127.0.0.1'].includes(location.hostname)
             || new URLSearchParams(location.search).has('pcdebug');
  if (DEBUG) { /* daftarkan PC_TEST_* & PC_DEBUG */ }
  ```
  `test_v4.py` memang buka via `127.0.0.1` → test tetap jalan.
- **Kriteria selesai:** di host non-lokal, `window.PC_TEST_FINISH === undefined`;
  suite test tetap55/55 LULUS.

### ✅ 1.2 Google Fonts dari internet (PWA offline + console error)
- **Masalah:** font Fredoka & Plus Jakarta Sans dimuat dari
  `fonts.googleapis.com`. Offline → font sistem (tampilan berubah); jaringan
  terbatas → error console (penyebab gagalnya cek `LAMA15` saat audit).
- **Fix:** unduh CSS + file `.woff2` (subset latin) → simpan `assets/fonts/`,
  ganti `<link>` jadi `@font-face` lokal. Daftarkan folder font di `CORE`
  `sw.js`.
- **Kriteria selesai:** game dibuka tanpa internet → font identik dengan
  online; nol request keluar selain resource lokal.

### 1.3 Logo 883KB memperlambat layar judul
- **Masalah:** `assets/logo-point-coffee.png` =883.394 byte.
- **Fix:** optimasi (oxipng/pngquant atau ekspor WebP ~60-80KB) — jaga
  kualitas visual, pertahankan nama file bila tidak ingin ubah referensi.
- **Kriteria selesai:** logo <100KB, tes `LAMA02` tetap PASS (naturalWidth > 0).

### 1.4 Ikon pause kembar di modal jeda
- **Masalah:** L1666 — `<span data-icon="pause"><span data-icon="pause">⏸</span>`
  (tag bersarang dobel + karakter variation selector nyasar).
- **Fix:** bersihkan jadi satu `<span data-icon="pause">`.
- **Kriteria selesai:** modal "Shift Dijeda" menampilkan ikon pause tunggal.

### 1.5 Toggle haptic percuma di iPhone
- **Masalah:** `navigator.vibrate` tidak ada di iOS Safari — toggle tetap
  menampilkan ON tanpa efek.
- **Fix:** deteksi `typeof navigator.vibrate === 'function'`; kalau tidak
  ada → sembunyikan baris haptic **atau** tampilkan catatan "(tidak didukung
  di perangkat ini)" dan paksa state OFF.
- **Kriteria selesai:** di perangkat tanpa vibrate, UI tidak menjanjikan
  haptic yang tidak bisa jalan.

### 1.6 Target harian membentur tembok (balancing)
- **Masalah:** `getDailyTarget()` = `75.000 + (day-1)×35.000` (L5588) tumbuh
  linear tanpa batas: Hari 10 = Rp385rb dalam shift90 detik → bintang 3 hampir
  mustahil → lencana `perfect_shift` terkunci permanen.
- **Fix:** kurva melandai + cap, mis.:
  ```js
  function getDailyTarget(day) {
    return Math.min(75000 + (day - 1) * 20000, 450000);
  }
  ```
  (angka final disesuaikan lewat playtest — target: bintang3 realistis di hari
  ke-10+, tapi tetap menantang.)
- **Kriteria selesai:** playtest Hari 1/5/10 → bintang3 tercapai dengan
  performa baik; dokumentasikan angka final di README.

### 1.7 Fallback password hampir polos
- **Masalah:** `hashPassword()` jatuh ke `'local:' + pw` (L4525) saat
  `crypto.subtle` tidak ada (buka via `http://` non-loopback) → sandi
  tersimpan hampir polos.
- **Fix:** kalau WebCrypto tidak tersedia & bukan localhost → tolak
  register/login dengan pesan jelas (*"Buka lewat https untuk mendaftar"*).
- **Kriteria selesai:** tidak ada jalur penyimpanan sandi yang memuat teks
  polos di localStorage.

---

## FASE 2 — 🐛 Bug P2: a11y / perf / polish

| # | Item | Fix singkat | Estimasi |
|---|---|---|---|
| 2.1 | Data lokal bisa dibuang browser | Panggil `navigator.storage.persist()` saat pertama save; cek `navigator.storage.estimate()` & toast kalau kuota hampir penuh | 0,5 hari |
| 2.2 | Zoom pemain dimatikan (`user-scalable=no`, `maximum-scale=1`) | Hapus dari viewport meta (iOS/Android modern sudah mencegah pinch-zoom saat game) | 0,5 jam |
| 2.3 | Link share jelek (tanpa og/twitter card) | Tambah `description`, `og:title/description/image`, `twitter:card` + `assets/og-cover.png` | 0,5 hari |
| 2.4 | `vercel.json` tanpa security headers | Tambah `headers`: `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Permissions-Policy` (+CSP hati-hati — pastikan font inline/blob tidak blokir) | 1 hari |
| 2.5 | Gambar tanpa lazy-load | `loading="lazy"` + `decoding="async"` untuk foto menu non-kritis; preload logo layar judul saja | 0,5 hari |
| 2.6 | Aksesibilitas tombol game | `aria-label` di ±19 tombol ikon (hud, mesin, bahan), `aria-live` untuk toast & HUD omzet, focus-visible style | 1 hari |

---

## FASE 3 — ⌨️ Kontrol keyboard + layout desktop

> Repo bernama **PC-Games** — saat ini game hanya optimal untuk HP (max-width
> 440px, tanpa `keydown`). Ini fitur paling selaras dengan identitas repo.

### 3.1 Keyboard controls
| Tombol | Aksi |
|---|---|
| `1`–`9`, `0` | Tambah bahan (slot di rak) |
| `Q` / `W` | Gelas Es / Gelas Panas |
| `E` | Brew espresso |
| `R` | Tuang shot |
| `Enter` / `Space` | Sajikan |
| `X` | Buang gelas (trash) |
| `T` | Buka resep pesanan (peek) |
| `Esc` | Pause / tutup modal |
| `B` | Blender · `H` Shaker · `F` Steam · `G` Teh (alat) |

- **Fix:** satu handler `keydown` global (abaikan saat fokus di input),
  tombol yang bisa ditekan dapat highlight saat hover/fokus keyboard.
- **Kriteria selesai:** shift bisa dimainkan **100% tanpa mouse**; test baru:
  buka resep via `PC_DEBUG` → tekan kombinasi keyboard → pesanan terpenuhi.

### 3.2 Layout desktop
- Di lebar >768px: tampilkan dua kolom (arena kiri + panel pesanan/resep kanan),
  maksimum lebar konten ±960px, bukan memaksa 440px dengan bar hitam di samping.
- Header/lobby memakai lebar penuh yang wajar; jangan pecah layout di 1280/1920.
- **Kriteria selesai:** di 1366×768 & 1920×1080 → tidak ada scroll horizontal,
  tidak ada area kosong berlebih, test viewport baru ditambahkan di `test_v4.py`.

**Estimasi total Fase 3:3-4 hari**

---

## FASE 4 — 🛒 Toko & Upgrade (money sink)

> **Loop yang hilang:** saldo hanya numpuk (lencana Rp1jt tercapai tanpa ada
> gunanya). Toko memberi tujuan bermain jangka panjang.

### 4.1 Sistem
- **Toko Bahan & Alat** (`modal-shop`) — item dibeli sekali, efek permanen:
  | Kategori | Contoh item | Efek |
  |---|---|---|
  | Mesin | Grinder Cepat, Dual Boiler | `brewDuration` −10% / −20% |
  | Pelanggan | Kursi Empuk, Musik Kafe | kesabaran +10% / +15% |
  | Keuangan | Tip Jar Emas, Kasir Otomatis | tips +5% / omzet +3% |
  | Estetika | Tanaman, Neon Point | dekorasi lobby (visual murni, murah) |
  | Premium | Bahan Signature | buka menu rahasia terbatas |

- **Data:** tambahkan `profile.upgrades: { [itemId]: true }` — masuk payload
  save (lokal & Firestore), ikut merge saat gabung progres tamu.
- **Harga:** mulai Rp25rb → Rp1jt (kurva naik), jadi `money` benar-benar
  berputar. Bintang3 shift tetap jadi sumber utama dana.
- **UI:** tombol 🛒 di lobby (sebaris dengan Resep/Rekor/Pengaturan); modal
  gaya sama dengan modal lain; item terkunci menampilkan prasyarat (mis.
  "Hari 3").

### 4.2 Kriteria selesai
- Beli upgrade → efek terukur (mis. brew lebih cepat terlihat di shift).
- Saldo berkurang & tersimpan; reload → upgrade tetap ada.
- Test: `PC_DEBUG` set money → beli → assert efek + saldo.
- Lencana baru: `first_upgrade`, `all_upgrades`.

**Estimasi:5-7 hari** (termasuk balance & test)

---

## FASE 5 — 🎮 Mode baru

| Mode | Deskripsi | Skor |
|---|---|---|
| **Endless** | Shift tanpa batas waktu; pelanggan makin cepat; selesai saat3 pelanggan kabur | Rekor pelayanan terbanyak (disimpan) |
| **Time Attack** |60 detik, sajikan sebanyak mungkin, resep acak campuran | Cup terbanyak |
| **Daily Challenge** | Seed harian (tanggal → `mulberry32`) — semua pemain dapat shift & resep identik | Leaderboard lokal (mingguan) |

- **Fix kecil:** `finishShift()` dipakai ulang; mode ditambahkan sebagai
  opsi di layar lobby ("Pilih Mode"), bukan mengubah alur Hari biasa.
- **Kriteria selesai:** ketiga mode bisa dimainkan & selesai normal; rekor
  per-mode tampil di modal Statistik; Daily dua kali buka di hari sama →
  identik.

**Estimasi:5-7 hari**

---

## FASE 6 — 👥 Pelanggan hidup + mini-game skill

### 6.1 Pelanggan lebih hidup
- Nama & tipe acak (Mahasiswa, Office Worker, Ibu-ibu, Tourist, VIP) →
  mempengaruhi tip (VIP tip ×1,5) & kesabaran (Mahasiswa sabar, VIP peka).
- Antrian terlihat (2-3 silhouette menunggu di bar) → tekanan visual naik
  saat rush hour.
- Reaksi setelah disajikan: ucapan terima kasih / komplain singkat (sudah ada
  TTS — pakai ulang).

### 6.2 Mini-game skill (ganti nunggu progress bar)
- **Frothing/Shake/Blend:** tahan tombol → meteran bergerak → **lepas di zona
  hijau** → kualitas Perfect/Good/Miss → mempengaruhi tips (±Rp1.500).
- Masih bisa diselesaikan tanpa mini-game (kualitas "Good" default) supaya
  pemain kasual tidak terjebak.
- **Kriteria selesai:** semua `processes` (`froth`, `shake`, `blend`, `tea`)
  punya varian meteran; kualitas tercatat di ringkasan shift.

**Estimasi:7-10 hari**

---

## FASE 7 — 📈 Progresi & sosial

| # | Fitur | Catatan |
|---|---|---|
| 7.1 | Daily quest (3 misi/hari) + login streak | `profile.dailyQuests: {date, tasks[]}` |
| 7.2 | Lencana10 →30 + rak diperbarui | termasuk lencana mode baru & toko |
| 7.3 | **Share hasil shift** kartu PNG | render canvas → Web Share API (fallback unduh) |
| 7.4 | Tombol "Pasang App" otomatis | tangkap `beforeinstallprompt`, tombol di Pengaturan |
| 7.5 | Leaderboard | **butuh Firebase aktif** (langkah di README §2) — skor mingguan per mode |
| 7.6 | Koleksi/stiker minuman terjual | foto menu → stiker terkumpul di lobby |

**Estimasi:7.1-7.4 =5 hari;7.5-7.6 =5 hari (setelah Firebase aktif)**

---

## FASE 8 — 🏅 Kualitas rilis

| # | Item | Detail |
|---|---|---|
| 8.1 | **CI GitHub Actions** | Workflow: `pip install playwright` → install Chromium → `python test_v4.py` → gagal kalau ≠55/55. (Test sudah portable sejak commit `5c0125a`.) |
| 8.2 | i18n EN/ID | Kamus teks UI (strings.js terpisah), deteksi `navigator.language`, toggle di Pengaturan |
| 8.3 | Aksesibilitas lanjutan | `prefers-reduced-motion` matikan grain/animasi; ukuran teks besar; mode buta warna (bedakan status lewat ikon, bukan warna saja) |
| 8.4 | Error boundary | `window.onerror` → toast + tulis log lokal; opsional kirim ke endpoint ringan |
| 8.5 | Analytics privasi-friendly | opsi OFF by default; kalau ON → hitungan agregat (bukan per-pemain) |
| 8.6 | Audit Lighthouse | target: Performance ≥90, PWA ≥95, A11y ≥80 |
| 8.7 | Bongkar single-file? | **Opsional/tahap akhir:** `index.html`370KB sulit dirawat — pisahkan CSS/JS ke file terpisah hanya jika mulai mengganggu; TIDAK wajib |

**Estimasi:8.1-8.2 =2-3 hari;8.3-8.6 =3-4 hari**

---

## 📋 Checklist Rilis (wajib, ikut README §7)

Setiap kali mengubah game, **bersamaan di4 file**:

1. Naikkan stempel `<meta name="app-version">` di `index.html` → `YYYY-MM-DD-N`
2. Naikkan `CACHE` di `sw.js` (`point-coffee-v11`, dst.)
3. Naikkan `"version"` di `manifest.webmanifest`
4. Tambah baris di tabel **Riwayat Versi** `README.md`

Lalu: `python3 test_v4.py` harus **55/55 LULUS** (atau lebih, kalau test
ditambah) sebelum push.

---

## 🔢 Estimasi total

| Fase | Estimasi |
|---|---|
|0 Bug P0 | **3-4 hari** |
|1 Bug P1 | **3-4 hari** |
|2 Bug P2 | **3 hari** |
|3 Keyboard + desktop | **3-4 hari** |
|4 Toko/upgrade | **5-7 hari** |
|5 Mode baru | **5-7 hari** |
|6 Pelanggan + skill mini-game | **7-10 hari** |
|7 Progresi & sosial | **5-10 hari** |
|8 Kualitas rilis | **5-7 hari** |
|**Total** |**±38-56 hari kerja** (bisa diparalelkan / dijadwal mingguan) |

**Urutan rilis yang disarankan** (biar pemain selalu dapat sesuatu):
`Fase 0+1` (hotfix) → `Fase 2` (polish) → `Fase 3` (desktop) → `Fase 4`
(toko) → `Fase 8.1` (CI, mulai jaga test otomatis) → `Fase 5` → `6` → `7` → sisanya.
