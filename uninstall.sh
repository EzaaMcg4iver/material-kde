#!/usr/bin/env bash
# Copot tema Becca ChromeOS + balikin setting dari backup terakhir.
set -euo pipefail

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP="$DATA/becca-chromeos-theme/backups/latest"

if [ -d "$BACKUP" ]; then
  echo "==> Balikin setting dari $BACKUP"
  for f in kdeglobals plasmarc kwinrc plasma-org.kde.plasma.desktop-appletsrc; do
    [ -f "$BACKUP/$f" ] && cp -a "$BACKUP/$f" "$CONF/$f" || true
  done
else
  echo "Backup ora ketemu, setting lama ora dibalikin (tema tetap dicopot)."
fi

echo "==> Hapus file tema"
rm -rf "$DATA/icons/BeccaChromeOSLight" "$DATA/icons/BeccaChromeOSDark" \
       "$DATA/plasma/desktoptheme/BeccaChromeOSLight" \
       "$DATA/plasma/desktoptheme/BeccaChromeOSDark" \
       "$DATA/plasma/look-and-feel/org.beccalabs.chromeos.light" \
       "$DATA/plasma/look-and-feel/org.beccalabs.chromeos.dark" \
       "$DATA/aurorae/themes/BeccaChromeOSLight" \
       "$DATA/aurorae/themes/BeccaChromeOSDark" \
       "$DATA/color-schemes/BeccaChromeOSLight.colors" \
       "$DATA/color-schemes/BeccaChromeOSDark.colors"

command -v plasma-apply-lookandfeel >/dev/null 2>&1 \
  && plasma-apply-lookandfeel -a org.kde.breeze.desktop || true
command -v qdbus6 >/dev/null 2>&1 && qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
if command -v kquitapp6 >/dev/null 2>&1; then
  kquitapp6 plasmashell >/dev/null 2>&1 || true
  (kstart plasmashell >/dev/null 2>&1 &) || (plasmashell >/dev/null 2>&1 &)
fi
echo "Beres. Backup tetap disimpan di $DATA/becca-chromeos-theme/backups yak."
