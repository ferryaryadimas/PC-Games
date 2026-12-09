# ☕ Point Coffee — Barista Simulator (v1.3)

Game simulasi barista Point Coffee (kedai kopi Indomaret). Berbasis **web**, jadi bisa
dimainkan dari **HP Android maupun iPhone** lewat browser — satu link untuk semua orang.

- 🔑 Login asli: **email/password** & **Google** (Firebase Auth)
- 💾 Progres otomatis tersimpan online (Firestore): hari, saldo, cup, bintang, rekor
- 👤 **Mode Tamu** — main dulu tanpa akun; progres tamu **digabungkan otomatis** saat nanti login
- 📁 **Mode Lokal** — selama Firebase belum diatur, akun & data disimpan di HP itu saja
- ☕ 12 menu Coffee Series + foto asli dari [pointcoffee.id/coffee-menu](https://pointcoffee.id/coffee-menu/)

> ⚠️ **Catatan**: game ini buatan fan/proyek belajar. Nama & gambar minuman milik
> Point Coffee. Jangan dipakai untuk keperluan komersial tanpa izin.

---

## Struktur file

```
pointcoffee-web/
├── index.html          ← seluruh game (HTML + CSS + JS dalam 1 file, Tailwind sudah compile)
├── manifest.webmanifest← identitas aplikasi untuk mode PWA (pasang ke layar HP)
├── sw.js               ← service worker: game tetap jalan & bisa dibuka offline
├── vercel.json         ← konfigurasi deploy Vercel
├── test_v4.py          ← suite uji otomatis (38 cek) — opsional, butuh Python + Playwright
├── README.md
├── icons/              ← ikon aplikasi hasil dari logo (180/192/512 px + maskable)
└── assets/
    ├── logo-point-coffee.png ← LOGO RESMI (dipakai di layar judul & ikon PWA)
    └── menu/           ← 41 foto minuman (500→320px, ringan)
```

---

## 1. Coba jalan di komputer

**Klik 2× `index.html`** → langsung terbuka di browser. Atau:

```bash
cd pointcoffee-web
python3 -m http.server 8080
# buka http://localhost:8080
```

Sementara Firebase belum diatur, game jalan dalam **Mode Lokal**: daftar/login pakai
email + password (disimpan ter-hash di HP itu saja), dan semua progres tetap jalan.

---

## 2. Supaya login & data tersimpan ONLINE lintas HP (Firebase)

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
    day: 5,                  // hari ke berapa
    money: 480000,           // saldo omzet
    totalCupsServed: 37,
    totalStars: 9,
    bestShiftRevenue: 120000,
    maxComboEver: 6
  },
  settings: { sfx, volume, haptic, showHints, tutorialEnabled, difficulty },
  updatedAt: 1712345678901
}
```

Catatan:
- **Kata sandi TIDAK pernah disimpan di Firestore** — ditangani Firebase Auth.
- Progres **tamu** (main tanpa login) digabungkan ke akun saat pertama kali login
  (saldo & cup dijumlahkan, hari & rekor diambil yang tertinggi) — tidak ada yang hilang.
- Firebase SDK dimuat **dinamis** — kalau internet/config bermasalah, game otomatis
  jatuh ke mode lokal, tidak pernah blank/crash.

---

## 3. Push ke GitHub

```bash
cd pointcoffee-web
git init
git add .
git commit -m "Point Coffee barista simulator"
git remote add origin https://github.com/USERNAME/pointcoffee-web.git
git push -u origin main
```

---

## 4. Deploy ke Vercel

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

---

## 5. Cara menambah / mengganti menu

Buka `index.html`, cari `const MENU_CATALOG = [...]`:

```js
{
    id: 'iced_latte',
    name: 'Iced Latte',
    temp: 'iced',              // 'iced' → tombol Gelas Es, 'hot' → Gelas Panas
    price: 25000,
    shots: 2,                  // jumlah espresso yang harus di-brew (0 = tanpa kopi)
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
  Tambahkan juga di `INGREDIENTS`, tombolnya ikut muncul otomatis (grid 5×2).
- **`imageUrl`** arahkan ke foto di `assets/menu/` (atau URL online).
  Kalau gambar gagal dimuat, otomatis diganti ilustrasi SVG gelas — tidak pernah kosong.

---

## 6. Pasang sebagai aplikasi di HP (PWA)

Game ini sudah PWA — bisa dipasang seperti aplikasi asli di iPhone & Android:

**Android (Chrome):** buka situs → menu ⋮ → **"Tambahkan ke layar utama"** / **"Install app"**.

**iPhone (Safari):** buka situs → tombol Bagikan → **"Tambahkan ke Layar Utama"**.

Setelah terpasang, game terbuka **penuh tanpa browser** (ada ikon kopi sendiri),
bisa jalan **offline** (service worker `sw.js` menyimpan file game), dan datanya
tetap tersimpan sesuai mode (lokal/online).

> Catatan: file `sw.js`, `manifest.webmanifest`, dan folder `icons/` wajib ikut
> ter-deploy. Di Vercel tidak perlu pengaturan tambahan — semua ikut terkirim.

---

## 7. Upload file baru → pengguna selalu dapat versi terbaru

Setelah kamu push ke GitHub + Vercel, pengguna **tidak perlu hapus cache manual**.
Sistemnya begini:

1. **Otomatis (jaringan duluan)** — setiap kali game dibuka, halaman diambil dari
   server dulu; kalau offline baru pakai cache. File baru langsung terpakai.
2. **Tombol di aplikasi** — buka **⚙️ Pengaturan → 🔄 Periksa** (bagian
   *Pembaruan Aplikasi*):
   - ada update → game **langsung dimuat ulang** dengan versi terbaru;
   - tidak ada update → muncul pesan **"sudah versi terbaru"**.
3. **Pemberitahuan diam-diam** — kalau ada versi baru saat pemain sedang membuka
   game, muncul toast *"Ada update baru! Buka ⚙️ Pengaturan → Periksa."*

**Catatan untuk pengembang:** setiap kali mengirim perubahan besar, naikkan stempel
`<meta name="app-version" content="...">` di bagian `<head>` index.html dan
versi `CACHE` di `sw.js` (mis. `point-coffee-v3`) supaya deteksi update makin
pasti. Tombol Periksa membandingkan stempel ini dengan versi di server.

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
