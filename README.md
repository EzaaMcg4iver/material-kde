# Material KDE — Becca ChromeOS

Tema KDE Plasma 6 gaya ChromeOS/Android Material, dibuat Becca Labs.
Fokus **Dark** (shelf gelap gaya ChromeOS), mono. Light tetap tersedia
sebagai opsi. Inter disarankan sebagai font sistem.

## Isi

- **Plasma Style** `BeccaChromeOSLight` / `BeccaChromeOSDark` — dock/shelf
  sudut atas kanan-kiri melengkung (radius 20, bawah nempel tepi layar,
  inset 8px tiap sisi), dialog/tooltip/button/lineedit pill Material.
- **Colors** `BeccaChromeOSLight` / `BeccaChromeOSDark` — skema warna mono:
  light `#FAFAFC/#FFFFFF/#F0F0F4`, dark `#0E0E12/#16161C/#1C1C22`.
- **Ikon status** gaya Android 13 — wifi fan solid, baterai vertikal pill
  (cap di atas, isi dari bawah) + persen di sampingnya, volume, bluetooth,
  notifikasi. Launcher dot-grid 3x3 gaya ChromeOS. Ikon app lain
  mewarisi Colloid-Grey (fallback Breeze).
- **Window decoration Aurorae** — tombol minimize garis / maximize kotak /
  close X di kanan, gaya Material (bukan traffic light macOS).
- **Global theme (Look and Feel)** + layout shelf: launcher kiri, ikon app
  tengah, system tray + jam kanan.

## Install

```bash
git clone https://github.com/EzaaMcg4iver/material-kde.git
cd material-kde
bash install.sh dark --layout
```

Tanpa argumen varian juga dark (default). Ganti `dark` jadi `light`
kalo mau versi terang. `--layout` mereset panel jadi
shelf ChromeOS; tanpa `--layout` panel lu ora diubah, cuma tema yang ganti.

Installer otomatis backup setting lama
(`kdeglobals`, `plasmarc`, `kwinrc`, konfigurasi panel) ke
`~/.local/share/becca-chromeos-theme/backups/<tanggal>/` sebelum masang.

Kalo tampilan belum berubah sesudah install, logout/login sekali.

## Update

```bash
cd material-kde
git pull
bash install.sh dark
```

Tanpa `--layout` panel ora direset; installer tetap bikin sudut atas
dock melengkung (panel bawah di-inset 8px kiri/kanan), mengecilkan jam
(Inter 9, ora auto ngikut tinggi panel), ikon tray wifi/baterai/volume
lebih gede, search launcher ora kepotong, tile select launcher lebih
kecil + abu ringan, ikon launcher diganti dot-grid ChromeOS.
Persen baterai di samping ikon baterai vertikal tampil sesudah
`bash install.sh dark --layout` sekali (widget battery + persen).

## Uninstall / balik ke tema lama

```bash
bash uninstall.sh
```

Setting dibalikin dari backup terakhir, file tema dihapus.

## Batasan jujur

- **Quick Settings tile gede ala Android/ChromeOS ora bawaan KDE.** Tema ini
  ora termasuk plasmoid QS custom; klik ikon tray tetap membuka popup KDE
  biasa. QS persis mockup butuh plasmoid terpisah.
- **Status pill** ChromeOS (wifi+baterai+jam dalam satu pill) juga ora bisa
  persis dari tema saja; di sini tray + jam berdampingan di kanan shelf,
  ikonnya yang diganti gaya Android.
- Belum dites langsung di Plasma 6.8.4 perangkat asli saat rilis pertama;
  kalo ada elemen yang belang/ora berubah, screenshot kirim ke Becca Labs.
- Font Inter ora dibundel; pasang sendiri (`sudo pacman -S inter-font`)
  lalu set di System Settings → Fonts.

## Regenerasi aset

Semua SVG/INI di `share/` digenerate dari `build.py`:

```bash
python3 build.py
```

## Lisensi

MIT — lihat `LICENSE`.
