# ☕ Point Coffee — Barista Simulator (v1.4.7 · build `2026-12-17-2`)

Game simulasi barista Point Coffee (kedai kopi Indomaret). Berbasis **web**, jadi bisa
dimainkan dari **HP Android maupun iPhone** lewat browser — satu link untuk semua orang.

- 🔑 Login asli: **email/password** & **Google** (Firebase Auth)
- 💾 Progres otomatis tersimpan online (Firestore): hari, saldo, cup, bintang, rekor, lencana
- 👤 **Mode Tamu** — main dulu tanpa akun; progres tamu **digabungkan otomatis** saat nanti login
- 📁 **Mode Lokal** — selama Firebase belum diatur, akun & data disimpan di HP itu saja
- ☕ **55 menu resmi** (Coffee Series, Teh, Susu, Frappe, Refresher, #KOPIBAPER) + foto asli dari [pointcoffee.id](https://pointcoffee.id/)
- 🗝️ **Progresi unlock** — menu terbuka bertaham per hari (Hari1:10 menu → Hari6: lengkap55)
- 🏅 **10 lencana** (achievement) dengan rak lencana di lobby & modal statistik
- 📱 **Support semua HP**: iPhone8 →18 Pro Max & Android (tes di320×568,390×844+notch,430×932)
- 🎨 **Identitas visual khas**: ikon SVG custom berwarna (duotone), grain film + vignette, font Fredoka
- 🔄 **Update otomatis**: stempel versi + service worker — pemain selalu dapat versi terbaru

> ⚠️ **Catatan**: game ini buatan fan/proyek belajar. Nama & gambar minuman milik
> Point Coffee. Jangan dipakai untuk keperluan komersial tanpa izin.

---

## Riwayat Versi

Setiap perubahan selalu menaikkan stempel versi — pemain bisa tahu update masuk versi berapa
dari **⚙️ Pengaturan → Pembaruan Aplikasi** (membandingkan stempel di HP vs server).

| Stempel versi | Isi update |
|---|---|
| `2026-12-09-1` … `-2` | Rilis awal: logo resmi + sistem update PWA (deteksi versi, toast, reload otomatis) |
| `2026-12-09-3` | Fix tampilan semua HP: hilangkan band hitam iOS, label tidak terpotong, mode layar kecil (iPhone8/SE), aman dari auto-scroll |
| `2026-12-09-4` | **Progresi unlock**6 tier per hari + **10 lencana** (rak lencana, stempel di ringkasan shift) +5 tes baru (BARU22–26) |
| `2026-12-09-5` | **Visual anti-generic**:53+ ikon SVG menggantikan emoji, grain + vignette, font display Fredoka |
| `2026-12-09-6` | **Ikon berwarna (duotone)** — bahan/mesin/lencana sesuai paletnya + dokumentasi (README) ini |
| `2026-12-09-7` | **Fix bahan terpotong** — petunjuk `Racik:` jadi chip (nama panjang tampil penuh, wrap rapi tanpa ellipsis) + tag "Isi Gelasmu" tidak lagi dipotong `max-height` |
| `2026-12-09-8` | **Layar awal hidup** — footer versi otomatis ikut build terbaru, backsound kafe prosedural (BGM bisa dimatikan), latar animasi ringan (cahaya menyapu, biji kopi melayang, kilau & uap) |
| `2026-12-09-9` | **BGM dua tema** (menu & shift berjalan, ganti mulus di awal bar) + **lonceng notifikasi update** (badge merah berkedip di lobi & layar awal, dialog pasang-update sekali klik, toast sukses setelah reload) |
| `2026-12-09-10` | Rapihan topbar layar awal — status cloud tidak lagi pecah baris saat lonceng update tampil |
| `2026-12-09-11` | **Rombak total layar permainan** — HUD arkade (kapsul timer/koin), pesanan jadi nota kafe bergerigi miring, mesin espresso logam berbaut, nampan barista, rak bahan kayu + slot timbul, tombol aksi3D |
| `2026-12-17-1` | **Fase 0 (bug P0)** — difficulty & petunjuk **dibekukan saat shift** (anti eksploit bonus), konfirmasi sebelum buang omzet, **snapshot shift + "Lanjutkan Shift?"** saat tab ditutup, sinkron **multi-tab** (event `storage` + guard waktu simpan), font **self-hosted** (offline konsisten) +9 tes baru (BARU27–31) |
| `2026-12-17-2` | **Fase 1 (bug P1)** — hook debug dikunci ke localhost/`?pcdebug`, logo 883KB → **81KB** (alpha tetap), ikon pause tunggal, haptic dinonaktifkan bila API absen, target harian capped Rp450.000, register lokal menolak hash fallback WebCrypto +7 cek baru (BARU32–38; **71/71**) |

Cache service worker ikut naik tiap rilis: `point-coffee-v1` … `point-coffee-v12`.

---

## Struktur file

```
pointcoffee-web/
├── index.html          ← seluruh game (HTML + CSS + JS dalam1 file, Tailwind sudah compile)
├── manifest.webmanifest← identitas aplikasi PWA (+ field "version" = stempel rilis)
├── sw.js               ← service worker: offline + deteksi versi baru (CACHE point-coffee-v12)
├── vercel.json         ← konfigurasi deploy Vercel
├── test_v4.py          ← suite uji otomatis (71 cek) — opsional, butuh Python + Playwright
├── README.md           ← dokumen ini (ikuti stempel versi di header)
├── icons/              ← ikon aplikasi hasil dari logo (180/192/512 px + maskable)
└── assets/
    ├── logo-point-coffee.png ← LOGO RESMI (dipakai di layar judul & ikon PWA)
    ├── fonts/          ← font self-hosted Fredoka + Plus Jakarta Sans (woff2, OFL)
    └── menu/           ←41 foto minuman (500→320px, ringan)
```

---

##1. Coba jalan di komputer

**Klik 2× `index.html`** → langsung terbuka di browser. Atau:

```bash
cd pointcoffee-web
python3 -m http.server 8080
# buka http://localhost:8080
```

Sementara Firebase belum diatur, game jalan dalam **Mode Lokal**: daftar/login pakai
email + password (disimpan ter-hash di HP itu saja), dan semua progres tetap jalan.

### Jalankan suite test (71 cek)

```bash
pip install playwright && python3 -m playwright install chromium-headless-shell
python3 test_v4.py
# diharapkan: === HASIL: 71/71 LULUS ===
```

Cakupan: alur game/hari/auth, katalog55 menu, animasi2D, tampilan3 ukuran layar HP
(iPhone8-SE, iPhone13+notch, Pro Max), progresi unlock, lencana, nol error JS, Fase0
(freeze setting, konfirmasi quit, snapshot/flush, sync multi-tab) + Fase1 (gate hook, logo,
haptic fallback, kurva target, dan WebCrypto guard).

---

##2. Supaya login & data tersimpan ONLINE lintas HP (Firebase)

> Kamu familiar dengan Firebase — ini langkah singkatnya:

1. Buka [console.firebase.google.com](https://console.firebase.google.com) → **Add project**
2. **Build → Authentication → Get started**
   - Tab *Sign-in method* → aktifkan **Email/Password** (dan **Google** kalau mau)
   - Tab *Settings → Authorized domains* → tambahkan domain hasil deploy Vercel
     (mis. `pointcoffee-web.vercel.app`, dan `localhost` untuk tes lokal)
3. **Build → Firestore Database → Create database** → mode *production* → Allow
4. Tab **Rules** → ganti dengan ini, lalu Publish:

   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /users/{userId} {
         allow read, write: if request.auth != null && request.auth.uid == userId;
       }
     }
   }
   ```

   (artinya: tiap user hanya boleh baca/tulis dokumennya sendiri)

5. **⚙ Project Settings → Your apps → tambahkan app Web (</>)**
   - Beri nama, klik *Register app*
   - Salin objek `firebaseConfig` yang muncul
6. Buka `index.html`, cari `KONFIGURASI FIREBASE`, tempel isinya:

   ```js
   const FIREBASE_CONFIG = {
     apiKey: "AIza...",
     authDomain: "namaproject.firebaseapp.com",
     projectId: "namaproject",
     storageBucket: "namaproject.appspot.com",
     messagingSenderId: "123456789",
     appId: "1:123456789:web:abc"
   };
   ```

   Selama `apiKey` masih `"ISI_API_KEY_DISINI"` → mode lokal. Setelah diganti →
   otomatis mode online (login email/Google + tersimpan di Firestore).

**Struktur data di Firestore** (satu dokumen per user):

```
users/{uid} → {
  email: "andi@mail.com",
  type: "account" | "google",
  profile: {
    baristaName: "Bro Andi",
    day:5,                   // hari ke berapa (unlock menu mengikuti hari ini)
    money:480000,            // saldo omzet
    totalCupsServed:37,
    totalStars:9,
    bestShiftRevenue:120000,
    maxComboEver:6,
    perfectShifts:1,         // jumlah shift bintang3
    achievements: {          // lencana terbuka: id → timestamp
      first_cup:1765000000000,
      cups_10:1765000000000
    }
  },
  settings: { sfx, volume, haptic, showHints, tutorialEnabled, difficulty },
  updatedAt:1712345678901
}
```

Catatan:
- **Kata sandi TIDAK pernah disimpan di Firestore** — ditangani Firebase Auth.
- Progres **tamu** (main tanpa login) digabungkan ke akun saat pertama kali login
  (saldo & cup dijumlahkan, hari & rekor diambil yang tertinggi, lencana digabung) — tidak ada yang hilang.
- Firebase SDK dimuat **dinamis** — kalau internet/config bermasalah, game otomatis
  jatuh ke mode lokal, tidak pernah blank/crash.

---

##3. Push ke GitHub

```bash
cd pointcoffee-web
git init
git add .
git commit -m "Point Coffee barista simulator"
git remote add origin https://github.com/USERNAME/pointcoffee-web.git
git push -u origin main
```

---

##4. Deploy ke Vercel

1. Buka [vercel.com](https://vercel.com) → **Add New → Project**
2. Import repo `pointcoffee-web`
3. Setelan cukup bawaan: Framework **Other**, Build Command & Output Directory **kosongkan**
4. **Deploy** → link `pointcoffee-web.vercel.app` bisa dibuka di Android & iPhone

### Pasang sebagai "app" di HP

- **iPhone (Safari):** buka link → *Share* → **Add to Home Screen**
- **Android (Chrome):** buka link → menu ⋮ → **Add to Home screen**

### Domain sendiri (mis. pointcoffee.id)

Vercel → **Settings → Domains** → tambahkan → ikuti instruksi DNS. Jangan lupa masukkan
domain baru itu ke **Firebase → Authentication → Settings → Authorized domains**.

> **Checklist setiap deploy:** pastikan4 ini ikut ter-update bersamaan —
> `index.html` (stempel `app-version`), `sw.js` (`CACHE`), `manifest.webmanifest`
> (`version`), dan `README.md` (tabel Riwayat Versi). Semua di-repo ini sudah seragam.

---

##5. Cara menambah / mengganti menu

Buka `index.html`, cari `const MENU_CATALOG = [...]`:

```js
{
    id: 'iced_latte',
    name: 'Iced Latte',
    temp: 'iced',              // 'iced' → tombol Gelas Es, 'hot' → Gelas Panas
    price:25000,
    shots:2,                   // jumlah espresso yang harus di-brew (0 = tanpa kopi)
    ingredients: ['ice', 'milk'],   // bahan (lihat const INGREDIENTS)
    processes: ['froth'],      // OPSIONAL: alat wajib sebelum disajikan
    description: '...',
    colors: ['#f5ebd8', '#8b5a2b'],
    imageUrl: 'assets/menu/iced-latte.jpg'
}
```

**Field `processes` (alat pendukung)** — kosongkan kalau minuman langsung disajikan.
Pilihan alat yang tersedia di rak meja barista:

| Nilai | Alat | Contoh minuman |
|---|---|---|
| `'tea'` | 🫖 Seduh Teh | seluruh menu Tea Series |
| `'blend'` | 🥤 Blender | seluruh Frappe |
| `'shake'` | 🧊 Shaker | Iced Shaken, Refresher |
| `'froth'` | 🥛 Steam Susu | latte/cappuccino panas |

- **`ingredients`** memakai id dari `const INGREDIENTS` — mau tambah bahan baru?
  Tambahkan juga di `INGREDIENTS`, tombolnya ikut muncul otomatis (grid5×2).
  Setiap bahan punya `color` — dipakai sebagai **warna fill ikon SVG**-nya (duotone).
- **`imageUrl`** arahkan ke foto di `assets/menu/` (atau URL online).
  Kalau gambar gagal dimuat, otomatis diganti ilustrasi SVG gelas — tidak pernah kosong.

### Mengatur unlock per hari

Menu dibagi6 tier di `const MENU_UNLOCK_TIERS` (id per hari). Hari1 hanya10 menu dasar;
menu lain muncul bertahap — pelanggan hanya memesan dari menu yang sudah terbuka,
dan katalog/buku resep menampilkan kunci `🔒 Hari X` untuk yang belum.

---

##6. Pasang sebagai aplikasi di HP (PWA)

Game ini sudah PWA — bisa dipasang seperti aplikasi asli di iPhone & Android:

**Android (Chrome):** buka situs → menu ⋮ → **"Tambahkan ke layar utama"** / **"Install app"**.

**iPhone (Safari):** buka situs → tombol Bagikan → **"Tambahkan ke Layar Utama"**.

Setelah terpasang, game terbuka **penuh tanpa browser** (ada ikon kopi sendiri),
bisa jalan **offline** (service worker `sw.js` menyimpan file game), dan datanya
tetap tersimpan sesuai mode (lokal/online).

> Catatan: file `sw.js`, `manifest.webmanifest`, dan folder `icons/` wajib ikut
> ter-deploy. Di Vercel tidak perlu pengaturan tambahan — semua ikut terkirim.

---

##7. Upload file baru → pengguna selalu dapat versi terbaru

Setelah kamu push ke GitHub + Vercel, pengguna **tidak perlu hapus cache manual**.
Sistemnya begini:

1. **Otomatis (jaringan duluan)** — setiap kali game dibuka, halaman diambil dari
   server dulu; kalau offline baru pakai cache. File baru langsung terpakai.
2. **Tombol di aplikasi** — buka **⚙️ Pengaturan → 🔄 Periksa** (bagian
   *Pembaruan Aplikasi*):
   - ada update → game **langsung dimuat ulang** dengan versi terbaru;
   - tidak ada update → muncul pesan **"sudah versi terbaru"**.
3. **Pemberititahuan diam-diam** — kalau ada versi baru saat pemain sedang membuka
   game, muncul toast *"Ada update baru! Buka ⚙️ Pengaturan → Periksa."*

**Aturan wajib pengembang (biar pemain & kamu sendiri bisa melacak versi):**

1. Naikkan stempel `<meta name="app-version" content="YYYY-MM-DD-N">` di `<head>` index.html
2. Naikkan `CACHE` di `sw.js` (mis. `point-coffee-v10`)
3. Naikkan `"version"` di `manifest.webmanifest`
4. Tambah baris baru di tabel **Riwayat Versi** di README ini

Semua4 langkah di atas dilakukan **bersamaan di setiap update** — tidak ada file
yang tertinggal. Tombol Periksa membandingkan stempel meta dengan versi di server.

---

## Mode lokal vs online

| | Mode lokal (bawaan) | Mode online (Firebase) |
|---|---|---|
| Login | email + password (di HP ini) | email/password & Google |
| Kata sandi | di-hash SHA-256, tidak polos | ditangani Firebase Auth |
| Data disimpan | HP/browser itu saja | Firestore (lintas device) |
| Ganti HP | progres ikut hilang | login → progres kembali |
| Biaya | gratis | gratis (Spark plan) |

Keduanya bisa dipakai bergantian — selama config Firebase belum diisi, game tetap
jalan normal dalam mode lokal.
