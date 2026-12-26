// Shelf ChromeOS: launcher kiri, ikon app tengah, status+jam kanan.
// Catatan: pill status persis ChromeOS butuh plasmoid custom; di sini
// system tray + jam berdampingan di kanan shelf (paling dekat bawaan KDE).
var panel = new Panel();
panel.location = "bottom";
panel.height = 52;
try { panel.floating = true; } catch (e) {}
try { panel.alignment = "center"; } catch (e) {}
try { panel.lengthMode = "fill"; } catch (e) {}
panel.addWidget("org.kde.plasma.kickoff");
panel.addWidget("org.kde.plasma.panelspacer");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", "");
tasks.writeConfig("iconSize", 2);
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", false);
