// Shelf ChromeOS: launcher kiri, ikon app tengah, status+jam kanan.
// Catatan: pill status persis ChromeOS butuh plasmoid custom; di sini
// system tray + jam berdampingan di kanan shelf (paling dekat bawaan KDE).
var panel = new Panel();
panel.location = "bottom";
panel.height = 46;
// Sudut atas dock melengkung: panel dikasih inset 10px kiri/kanan biar
// ora nempel tepi layar (kalo nempel, Plasma bikin sudutnya kotak).
// Bawah tetap nempel tepi bawah, ora floating.
try { panel.floating = false; } catch (e) {}
try { panel.alignment = "center"; } catch (e) {}
try {
  var geo = screenGeometry(panel.screen);
  panel.lengthMode = "custom";
  panel.length = geo.width - 20;
} catch (e) {}
// Launcher gaya ChromeOS: Application Dashboard (grid app + search di
// atas), bukan menu sidebar Kickoff.
var kickoff = panel.addWidget("org.kde.plasma.kickerdash");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "becca-launcher");
panel.addWidget("org.kde.plasma.panelspacer");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", "");
tasks.writeConfig("iconSize", 2);
panel.addWidget("org.kde.plasma.panelspacer");
var tray = panel.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("scaleIconsToFit", false);
tray.writeConfig("iconSpacing", 2);
// Baterai cukup satu, di dalam tray persis samping Wi-Fi (ora ada
// widget standalone samping jam = dobel). showAllItems=false biar
// hiddenItems beneran kepake (kalo true, semua item dipaksa tampil).
tray.writeConfig("showAllItems", false);
tray.writeConfig("shownItems", ["org.kde.kdeconnect",
  "org.kde.plasma.notifications", "org.kde.plasma.bluetooth",
  "org.kde.plasma.volume", "org.kde.plasma.networkmanagement",
  "org.kde.plasma.battery"]);
// Default hide: weather, keyboard layout, clipboard, Cachy updates,
// display configuration, brightness, camera indicator, dwell clicker,
// disk and devices, input method.
tray.writeConfig("hiddenItems", ["org.kde.plasma.weather",
  "org.kde.plasma.keyboardlayout", "org.kde.plasma.clipboard",
  "org.cachyos.updates", "org.kde.plasma.cachyosupdates",
  "org.cachyos.cachyosupdates", "org.kde.kscreen",
  "org.kde.plasma.brightness", "org.kde.plasma.cameraindicator",
  "org.kde.plasma.dwellclicker", "org.kde.plasma.dwellclick",
  "org.kde.plasma.devicenotifier", "org.kde.plasma.kimpanel",
  "org.kde.plasma.inputmethod"]);
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", false);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "MMM d");
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Inter");
clock.writeConfig("fontSize", 10);
clock.writeConfig("fontWeight", 500);
clock.writeConfig("boldText", false);
