#!/usr/bin/env bash
# Install tema Becca ChromeOS Material untuk KDE Plasma 6.
# Pemakaian: bash install.sh [light|dark] [--layout]  (default: light)
#   --layout  sekalian reset panel jadi shelf ChromeOS (launcher kiri,
#             ikon tengah, tray+jam kanan). Setting panel lama dibackup.
set -euo pipefail
cd "$(dirname "$0")"

VARIANT="${1:-light}"
LAYOUT=0
for arg in "$@"; do [ "$arg" = "--layout" ] && LAYOUT=1; done
case "$VARIANT" in
  light) NAME="BeccaChromeOSLight"; LNF="org.beccalabs.chromeos.light"
         UP="ChromeOS-light"; AUR="ChromeOS-light"; SCHEME="ChromeOSLight" ;;
  dark)  NAME="BeccaChromeOSDark";  LNF="org.beccalabs.chromeos.dark"
         UP="ChromeOS"; AUR="ChromeOS-dark"; SCHEME="ChromeOSDark" ;;
  *) echo "Varian ora dikenal: $VARIANT (pilih dark atau light)"; exit 1 ;;
esac

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_ROOT="$DATA/becca-chromeos-theme/backups"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$BACKUP_ROOT/$STAMP"
mkdir -p "$BACKUP"

echo "==> Backup setting lama ke $BACKUP"
for f in kdeglobals plasmarc kwinrc plasma-org.kde.plasma.desktop-appletsrc; do
  [ -f "$CONF/$f" ] && cp -a "$CONF/$f" "$BACKUP/$f" || true
done
echo "$VARIANT" > "$BACKUP/variant"
ln -sfn "$BACKUP" "$BACKUP_ROOT/latest"

echo "==> Copy tema ke $DATA"
mkdir -p "$DATA"
cp -a share/. "$DATA/"

apply() { command -v "$1" >/dev/null 2>&1 && "$@" || echo "   (lewati, $1 ora ada)"; }
echo "==> Terapkan $NAME"
apply plasma-apply-colorscheme "$SCHEME"
apply plasma-apply-desktoptheme "$UP"
if command -v kwriteconfig6 >/dev/null 2>&1; then
  kwriteconfig6 --file kdeglobals --group Icons --key Theme "$NAME"
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__$AUR"
  kwriteconfig6 --file kdeglobals --group General --key ColorScheme "$SCHEME"
  # Kvantum kalo terinstall: pakai tema ChromeOS upstream
  if command -v kvantummanager >/dev/null 2>&1; then
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
    mkdir -p "$CONF/Kvantum"
    printf '[General]\ntheme=%s\n' "$UP" > "$CONF/Kvantum/kvantum.kvconfig"
  fi
fi
if [ "$LAYOUT" = "1" ]; then
  echo "==> Reset panel jadi shelf ChromeOS"
  apply plasma-apply-lookandfeel -a "$LNF" --resetLayout
else
  apply plasma-apply-lookandfeel -a "$LNF"
fi
# Panel yang sudah ada (update tanpa --layout): sudut atas dock melengkung
# (inset kiri/kanan), jam kecil + ikon tray gede:
# jam ChromeOS kecil (ora ngikut tinggi panel), glyph tray digedein di tema ikon.
if command -v qdbus6 >/dev/null 2>&1; then
  qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
for (var i = 0; i < panels().length; i++) {
  var panel = panels()[i];
  panel.height = 46;
  // Sudut atas dock melengkung: inset 16px kiri/kanan biar ora nempel
  // tepi layar (kalo nempel Plasma bikin sudut atas kotak), bawah nempel.
  try {
    if (panel.location === "bottom") {
      panel.floating = false;
      panel.alignment = "center";
      var geo = screenGeometry(panel.screen);
      panel.lengthMode = "custom";
      panel.length = geo.width - 32;
    }
  } catch (e) {}
  var ws = panel.widgets();
  for (var j = 0; j < ws.length; j++) {
    var w = ws[j];
    if (w.type === "org.kde.plasma.digitalclock") {
      w.currentConfigGroup = ["Appearance"];
      w.writeConfig("showDate", false);
      w.writeConfig("dateFormat", "custom");
      w.writeConfig("customDateFormat", "MMM d");
      w.writeConfig("autoFontAndSize", false);
      w.writeConfig("fontFamily", "Inter");
      w.writeConfig("fontSize", 10);
      w.writeConfig("fontWeight", 500);
      w.writeConfig("boldText", false);
    }
    if (w.type === "org.kde.plasma.kickoff" || w.type === "org.kde.plasma.kickerdash" || w.type === "org.kde.plasma.kicker") {
      w.currentConfigGroup = ["General"];
      w.writeConfig("icon", "becca-launcher");
    }
    if (w.type === "org.kde.plasma.battery") {
      // Baterai dobel: widget standalone samping jam dihapus, sisa
      // baterai di dalam tray persis samping Wi-Fi.
      w.remove();
    }
    if (w.type === "org.kde.plasma.systemtray") {
      w.currentConfigGroup = ["General"];
      w.writeConfig("scaleIconsToFit", false);
      w.writeConfig("iconSpacing", 2);
      // showAllItems=false biar hiddenItems kepake (kalo true semua
      // item dipaksa tampil, termasuk baterai dobel + item default).
      w.writeConfig("showAllItems", false);
      w.writeConfig("shownItems", ["org.kde.kdeconnect",
        "org.kde.plasma.notifications", "org.kde.plasma.bluetooth",
        "org.kde.plasma.volume", "org.kde.plasma.networkmanagement",
        "org.kde.plasma.battery"]);
      // Default hide: weather, keyboard layout, clipboard, Cachy
      // updates, display configuration, brightness, camera
      // indicator, dwell clicker, disk and devices, input method.
      w.writeConfig("hiddenItems", ["org.kde.plasma.weather",
        "org.kde.plasma.keyboardlayout", "org.kde.plasma.clipboard",
        "org.cachyos.updates", "org.kde.plasma.cachyosupdates",
        "org.cachyos.cachyosupdates", "org.kde.kscreen",
        "org.kde.plasma.brightness", "org.kde.plasma.cameraindicator",
        "org.kde.plasma.dwellclicker", "org.kde.plasma.dwellclick",
        "org.kde.plasma.devicenotifier", "org.kde.plasma.kimpanel",
        "org.kde.plasma.inputmethod"]);
    }
  }
}' >/dev/null 2>&1 || true
fi

command -v qdbus6 >/dev/null 2>&1 && qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

echo "==> Bersihin cache ikon/Plasma (biar ikon tray baru kepake)"
rm -f "$HOME/.cache/icon-cache.kcache" "$HOME/.cache/plasma_theme_"*.kcache \
      "$HOME/.cache/plasma-svgelements-"* 2>/dev/null || true
command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true

echo "==> Restart plasmashell"
if command -v kquitapp6 >/dev/null 2>&1; then
  kquitapp6 plasmashell >/dev/null 2>&1 || true
  (kstart plasmashell >/dev/null 2>&1 &) || (plasmashell >/dev/null 2>&1 &)
fi
echo "Beres. Kalo tampilan belum berubah, logout/login sekali yak."
echo "Balik ke tema lama: bash uninstall.sh"
