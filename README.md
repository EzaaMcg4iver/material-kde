# Material KDE — Becca ChromeOS

Tema KDE Plasma 6.8.4 gaya ChromeOS/Android Material, dibuat Becca Labs.
**v2.4.0: notifikasi lonceng polos** (tanpa coret; coret cuma buat
varian disabled) **+ semua ikon tray tinggi visual sama rata 30**
di kanvas 48 (wifi/baterai/bluetooth/notifikasi/volume digedein
sejajar, KDE Connect/brightness/clipboard disamain). v2.3.0: ikon bluetooth+notifikasi kiriman user (zip
`stat_sys_data_bluetooth`/`stat_sys_ringer_silent`, ditrace jadi SVG +
besar disesuaikan sejajar wifi/baterai) **+ sudut atas taskbar rounded
beneran kepake** (panel-background desktoptheme upstream yang aktif
ditimpa shelf rounded Becca radius 24, inset panel 16px tiap sisi —
sebelumnya panel upstream kotak, makanya ora rounded). v2.2.3: background abu app aktif dihilangin, cukup titik bawah aja
(semua state tasks tanpa kotak/pill abu). v2.2.2: indikator app aktif satu titik kecil. v2.2.1: baterai dobel dibenerin (widget standalone samping jam dihapus, sisa baterai tray persis samping Wi-Fi; default hide tray:
weather, keyboard layout, clipboard, Cachy updates, display
configuration, brightness, camera indicator, dwell clicker, disk
and devices, input method). v2.2.0: ikon wifi+baterai kiriman user (zip `stat_sys_*`
Android, ditrace jadi SVG + di-recolor ngikut tema; baterai vertikal
filled persis di kanan Wi-Fi + persen, panah tray ora di antara
wifi-baterai, app aktif indikator titik di bawah ikon, jam satu baris
Inter 10 Medium). Basisnya adaptasi full [vinceliuice/ChromeOS-kde](https://github.com/vinceliuice/ChromeOS-kde)**
(Plasma Style, Aurorae, Colors, Look-and-Feel, Kvantum — folder
`upstream-full/`, GNU GPL v3, lihat `LICENSE-GPL-3.0.txt` + `upstream-full/AUTHORS`)
dipadukan shelf/layout + ikon tray Becca Labs.
Fokus **Light** (shelf putih gaya ChromeOS), mono. Dark tetap tersedia
sebagai opsi. Inter disarankan sebagai font sistem.

## Isi

- **Plasma Style** `BeccaChromeOSLight` / `BeccaChromeOSDark` — dock/shelf
  sudut atas kanan-kiri melengkung (radius 24, bawah nempel tepi layar,
  inset 16px tiap sisi), panel launcher/dialog rounded gede (radius 28),
  search pill, tile app rounded, tooltip/button/lineedit pill Material.
- **Colors** `BeccaChromeOSLight` / `BeccaChromeOSDark` — skema warna mono:
  light `#FAFAFC/#FFFFFF/#F0F0F4`, dark `#0E0E12/#16161C/#1C1C22`.
- **Ikon status tray** (wifi/sinyal, baterai, volume, notifikasi, device,
  KDE Connect, clipboard) diambil dari
  [vinceliuice/ChromeOS-kde](https://github.com/vinceliuice/ChromeOS-kde)
  (folder `upstream/` + `upstream-full/`). Ikon tray diekstrak ke tema ikon
dengan nama persis permintaan Plasma 6 (`network-wireless-connected-100`,
`battery-070-charging`, dll) — tray ora ngambil dari Plasma Style `icons/`.
Installer bersihin cache ikon/Plasma biar ikon baru langsung kepake. — wifi fan solid, baterai vertikal
  pill + persen di sampingnya, volume, bluetooth, notifikasi. Launcher
  dot-grid 3x3 gaya ChromeOS. Ikon app lain mewarisi Colloid-Grey
  (fallback Breeze).
- **Window decoration Aurorae** — tombol minimize garis / maximize kotak /
  close X di kanan, gaya Material (bukan traffic light macOS).
- **Global theme (Look and Feel)** + layout shelf: launcher kiri
  (Application Dashboard: grid app + search di atas, gaya ChromeOS),
  ikon app tengah, kanan system tray (wifi/volume/bluetooth) + baterai
  vertikal user + persen + jam satu baris.

## Install

```bash
git clone https://github.com/EzaaMcg4iver/material-kde.git
cd material-kde
bash install.sh light --layout
```

Tanpa argumen varian juga light (default). Ganti `light` jadi `dark`
kalo mau versi gelap. `--layout` mereset panel jadi
shelf ChromeOS; tanpa `--layout` panel lu ora diubah, cuma tema yang ganti.

Installer otomatis backup setting lama
(`kdeglobals`, `plasmarc`, `kwinrc`, konfigurasi panel) ke
`~/.local/share/becca-chromeos-theme/backups/<tanggal>/` sebelum masang.

Kalo tampilan belum berubah sesudah install, logout/login sekali.

## Update

```bash
cd material-kde
git pull
bash install.sh light
```

Tanpa `--layout` panel ora direset; installer tetap bikin sudut atas
dock melengkung (panel bawah di-inset 16px kiri/kanan), jam satu baris kecil
(Inter 10, ora auto ngikut tinggi panel), ikon tray wifi/baterai/volume
lebih gede, search launcher ora kepotong, tile select launcher lebih
kecil + abu ringan, ikon launcher diganti dot-grid ChromeOS.
Persen baterai di samping ikon baterai vertikal tampil sesudah
`bash install.sh light --layout` sekali (widget battery + persen).

## Uninstall / balik ke tema lama

```bash
bash uninstall.sh
```

Setting dibalikin dari backup terakhir, file tema dihapus.

## Batasan jujur

- **Quick Settings tile gede ala Android/ChromeOS ora bawaan KDE.** Tema ini
  ora termasuk plasmoid QS custom; klik ikon tray tetap membuka popup KDE
  biasa. QS persis mockup butuh plasmoid terpisah.
- **Status pill** ChromeOS (tanggal/jam/wifi/baterai dalam satu pill
  abu) ora bisa persis dari tema saja; di sini tray + baterai + tanggal/jam
  berdampingan di kanan shelf tanpa latar pill bersama, ikonnya gaya
  Android. Satu pill persis butuh plasmoid custom terpisah.
- **Launcher** ChromeOS panel tengah melayang juga ora persis: yang
  dipakai Application Dashboard KDE (grid app + search di atas, layar
  penuh), paling dekat bawaan KDE tanpa plasmoid custom.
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

Kode tema Becca Labs: MIT — lihat `LICENSE`.

Ikon status di `upstream/` dan salinannya di
`share/plasma/desktoptheme/*/icons/` berasal dari
[vinceliuice/ChromeOS-kde](https://github.com/vinceliuice/ChromeOS-kde)
karya vinceliuice, berlisensi **GNU GPL v3** — lihat `LICENSE-GPL-3.0.txt`.
Ikon-ikon tersebut tetap di bawah GPL v3.
