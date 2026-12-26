#!/usr/bin/env python3
"""Generate tema KDE ChromeOS Material (Plasma 6) — Becca Labs.
Semua aset SVG/INI digenerate dari sini biar gampang dirawat."""
import json, math, os, re, shutil
import xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.abspath(__file__))
SHARE = os.path.join(ROOT, "share")

LIGHT = dict(name="Light", bg="#FAFAFC", surface="#FFFFFF", surface2="#F0F0F4",
             border="#E4E4EA", text="#111114", muted="#5F6368", accent="#111114",
             on_accent="#FFFFFF", panel="#FFFFFF", panel_text="#111114", hover="#E8EAED")
DARK = dict(name="Dark", bg="#0E0E12", surface="#16161C", surface2="#1C1C22",
            border="#2C2C35", text="#F5F5F7", muted="#9AA0A6", accent="#F5F5F7",
            on_accent="#111114", panel="#16161C", panel_text="#F5F5F7", hover="#2C2C35")

def w(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def svg(body, vb="0 0 48 48"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>\n'

# ---------- ikon status gaya Android/ChromeOS ----------
def wifi_icon(col, level):  # Android 13: fan solid, apex bawah, band melengkung
    cx, cy = 24, 41  # apex fan
    def pt(r, deg):  # deg dari vertikal, - kiri + kanan
        a = math.radians(deg)
        return f"{cx + r * math.sin(a):.1f} {cy - r * math.cos(a):.1f}"
    def band(ro, ri):
        return (f"M{pt(ro, -46)} A{ro} {ro} 0 0 1 {pt(ro, 46)} "
                f"L{pt(ri, 46)} A{ri} {ri} 0 0 0 {pt(ri, -46)} Z")
    parts = []
    for i, (ro, ri) in enumerate([(30, 24.5), (22, 16.5), (14, 9)]):
        op = 1 if level >= 4 - i else 0.25
        parts.append(f'<path d="{band(ro, ri)}" fill="{col}" opacity="{op}"/>')
    wedge_op = 1 if level >= 1 else 0.25
    parts.append(f'<path d="M{cx} {cy} L{pt(6.5, -46)} A6.5 6.5 0 0 1 {pt(6.5, 46)} Z" '
                 f'fill="{col}" opacity="{wedge_op}"/>')
    return svg("".join(parts))

def battery_icon(col, pct, charging=False):
    # Android 13: baterai VERTIKAL pill, cap kecil di atas, isi dari bawah.
    # Persen tampil di sampingnya lewat widget battery (showPercentage).
    fillh = max(0, min(25, 25 * pct / 100))
    bolt = (f'<path d="M26.5 15 L19.5 27 h4 L21.5 38 L29 25.5 h-4 Z" fill="{col}"/>'
            if charging else "")
    inner = "" if charging or fillh == 0 else (
        f'<rect x="18.5" y="{39.5 - fillh:.1f}" width="11" height="{fillh:.1f}" rx="3.5" fill="{col}"/>')
    return svg(f'<rect x="20.5" y="4" width="7" height="4.5" rx="2.25" fill="{col}"/>'
               f'<rect x="15" y="9.5" width="18" height="34" rx="6" fill="none" stroke="{col}" stroke-width="3"/>'
               f'{inner}{bolt}')

def launcher_icon(col):
    # Launcher ChromeOS: dot-grid 3x3 (ganti logo Apple sisa tema macOS)
    dots = "".join(f'<circle cx="{13 + i * 11}" cy="{13 + j * 11}" r="3.4" fill="{col}"/>'
                   for i in range(3) for j in range(3))
    return svg(dots)

def volume_icon(col, level):  # 0 mute .. 3 high
    parts = [f'<path d="M8 19 v10 h6 l10 8 V11 L14 19 Z" fill="{col}"/>']
    if level == 0:
        parts.append(f'<path d="M30 19 l10 10 M40 19 L30 29" stroke="{col}" stroke-width="4" stroke-linecap="round"/>')
    for i, r in enumerate((7, 13)):
        if i < level:
            parts.append(f'<path d="M31 {24-r*0.7:.0f} A{r} {r} 0 0 1 31 {24+r*0.7:.0f}" fill="none" '
                         f'stroke="{col}" stroke-width="4" stroke-linecap="round"/>')
    return svg(f'<g transform="translate(1.2 1.2) scale(0.95)">{"".join(parts)}</g>')

def simple_icon(col, kind):
    return svg(f'<g transform="translate(-2.9 -2.9) scale(1.12)">{_simple_body(col, kind)}</g>')

def _simple_body(col, kind):
    if kind == "bluetooth":
        return (f'<path d="M24 6 v36 M24 6 l12 10 -12 8 12 8 -12 10 M24 24 L13 15 M24 24 L13 33" fill="none" '
                   f'stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "bell":
        return (f'<path d="M24 7 a13 13 0 0 1 13 13 c0 9 3 12 5 14 H6 c2-2 5-5 5-14 a13 13 0 0 1 13-13Z" fill="{col}"/>'
                   f'<circle cx="24" cy="40" r="4" fill="{col}"/>')
    if kind == "wired":
        return (f'<rect x="9" y="12" width="30" height="20" rx="4" fill="none" stroke="{col}" stroke-width="4"/>'
                   f'<path d="M17 39 h14 M24 32 v7" stroke="{col}" stroke-width="4" stroke-linecap="round"/>')
    if kind == "moon":
        return f'<path d="M38 30 A16 16 0 1 1 18 8 a13 13 0 0 0 20 22Z" fill="{col}"/>'
    return f'<circle cx="24" cy="24" r="10" fill="{col}"/>'

def icon_theme(theme, glyph, inherit):
    base = os.path.join(SHARE, "icons", theme)
    w(os.path.join(base, "index.theme"),
      f"[Icon Theme]\nName={theme}\nComment=Ikon status ChromeOS Material (Becca Labs)\n"
      f"Inherits={inherit},breeze,hicolor\nDirectories=scalable/status,scalable/devices,scalable/actions,scalable/apps\n\n"
      + "".join(f"[scalable/{d}]\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={c}\n\n"
                for d, c in (("status", "Status"), ("devices", "Devices"),
                             ("actions", "Actions"), ("apps", "Applications"))))
    for d in ("actions", "apps"):
        for n in ("becca-launcher", "start-here", "start-here-kde", "applications-all"):
            w(os.path.join(base, "scalable", d, n + ".svg"), launcher_icon(glyph))
    st = os.path.join(base, "scalable", "status")
    for lvl, names in [(0, ["network-wireless-signal-none", "network-wireless-connected-00"]),
                       (1, ["network-wireless-signal-weak", "network-wireless-connected-25"]),
                       (2, ["network-wireless-signal-ok", "network-wireless-connected-50"]),
                       (3, ["network-wireless-signal-good", "network-wireless-connected-75"]),
                       (4, ["network-wireless-signal-excellent", "network-wireless-connected-100",
                            "network-wireless", "network-wireless-on"])]:
        for n in names:
            w(os.path.join(st, n + ".svg"), wifi_icon(glyph, lvl))
    w(os.path.join(st, "network-wireless-offline.svg"), wifi_icon(glyph, 0))
    w(os.path.join(st, "network-wired.svg"), simple_icon(glyph, "wired"))
    w(os.path.join(st, "network-wired-activated.svg"), simple_icon(glyph, "wired"))
    for pct in range(0, 101, 10):
        w(os.path.join(st, f"battery-{pct:03d}.svg"), battery_icon(glyph, pct))
        w(os.path.join(st, f"battery-{pct:03d}-charging.svg"), battery_icon(glyph, pct, True))
    for n, p in [("battery-full", 100), ("battery-good", 80), ("battery-low", 20),
                 ("battery-caution", 10), ("battery-empty", 0), ("battery-missing", 0)]:
        w(os.path.join(st, n + ".svg"), battery_icon(glyph, p))
    for lvl, names in [(0, ["audio-volume-muted"]), (1, ["audio-volume-low"]),
                       (2, ["audio-volume-medium"]), (3, ["audio-volume-high", "audio-volume"])]:
        for n in names:
            w(os.path.join(st, n + ".svg"), volume_icon(glyph, lvl))
    for n in ("bluetooth-active", "bluetooth", "bluetooth-paired"):
        w(os.path.join(st, n + ".svg"), simple_icon(glyph, "bluetooth"))
    w(os.path.join(st, "bluetooth-disabled.svg"), simple_icon(glyph, "bluetooth"))
    for n in ("notifications", "notification", "preferences-system-notifications"):
        w(os.path.join(st, n + ".svg"), simple_icon(glyph, "bell"))
    w(os.path.join(st, "night-light.svg"), simple_icon(glyph, "moon"))
    w(os.path.join(st, "redshift-status-on.svg"), simple_icon(glyph, "moon"))


# ---------- ekstrak ikon upstream ke icon theme ----------
# Tray Plasma 6 ngambil ikon dari ICON THEME (nama network-wireless-
# connected-100, battery-070-charging, dst), BUKAN dari desktoptheme
# icons/*.svg (itu cuma element-id buat plasmoid lama). Makanya ikon
# ChromeOS-kde yang cuma ditaruh di desktoptheme ora pernah kepake di
# tray: yang tampil tetap ikon custom lama di icon theme. Di sini tiap
# <g id=...> upstream diekstrak jadi file SVG standalone di icon theme
# dengan nama persis yang diminta applet tray.
NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", "http://www.w3.org/2000/svg")
ET.register_namespace("inkscape", "http://www.inkscape.org/namespaces/inkscape")
ET.register_namespace("sodipodi", "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd")

def _xform(t):
    """(scale, tx, ty) dari transform translate/matrix sederhana."""
    if not t: return 1.0, 0.0, 0.0
    m = re.search(r"matrix\(([\d.,\s-]+)\)", t)
    if m:
        v = [float(x) for x in re.split(r"[,\s]+", m.group(1).strip())]
        return v[0], v[4], v[5]
    m = re.search(r"translate\(([\d.,\s-]+)\)", t)
    if m:
        v = [float(x) for x in re.split(r"[,\s]+", m.group(1).strip())]
        return 1.0, v[0], (v[1] if len(v) > 1 else 0.0)
    return 1.0, 0.0, 0.0

def extract_icon(variant_dir, fname, gid, glyph, bolt=False):
    root = ET.parse(os.path.join(variant_dir, fname)).getroot()
    grp = next((e for e in root.iter(NS + "g") if e.attrib.get("id") == gid), None)
    if grp is None: return None
    # rect tak-terlihat 22x22 = penanda kotak ikon di dalam grup
    rect = next((e for e in grp.iter(NS + "rect")
                 if e.attrib.get("width") == "22" and e.attrib.get("height") == "22"), None)
    scale, tx, ty = _xform(grp.attrib.get("transform"))
    rx = float(rect.attrib.get("x", 0)) if rect is not None else 0.0
    ry = float(rect.attrib.get("y", 0)) if rect is not None else 0.0
    ox, oy = scale * rx + tx, scale * ry + ty
    size = 22 * scale
    style = (f'<defs><style id="current-color-scheme" type="text/css">'
             f'.ColorScheme-Text{{color:{glyph}}}.ColorScheme-Highlight{{color:{glyph}}}'
             f'.ColorScheme-NegativeText{{color:#da4453}}</style></defs>')
    bolt_svg = (f'<path d="M{size*0.58:.1f} {size*0.18:.1f} L{size*0.36:.1f} {size*0.55:.1f} '
                f'h{size*0.13:.1f} L{size*0.42:.1f} {size*0.86:.1f} L{size*0.68:.1f} {size*0.46:.1f} '
                f'h-{size*0.13:.1f} Z" fill="{glyph}"/>') if bolt else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size:g} {size:g}">'
            f'{style}<g transform="translate({-ox:g} {-oy:g})">'
            f'{ET.tostring(grp, encoding="unicode")}</g>{bolt_svg}</svg>\n')

def upstream_icons(theme, variant, glyph):
    up = os.path.join(ROOT, "upstream", variant)
    st = os.path.join(SHARE, "icons", theme, "scalable", "status")
    def put(name, fname, gid, bolt=False):
        out = extract_icon(up, fname, gid, glyph, bolt)
        if out: w(os.path.join(st, name + ".svg"), out)
    for lvl in (0, 20, 40, 60, 80, 100):
        put(f"network-wireless-connected-{lvl:02d}" if lvl < 100 else "network-wireless-connected-100",
            "network.svg", f"network-wireless-connected-{lvl:02d}" if lvl < 100 else "network-wireless-connected-100")
    for alias, lvl in [("network-wireless-connected-25", 20), ("network-wireless-connected-50", 60),
                       ("network-wireless-connected-75", 80),
                       ("network-wireless-signal-none", 0), ("network-wireless-signal-weak", 20),
                       ("network-wireless-signal-ok", 40), ("network-wireless-signal-good", 80),
                       ("network-wireless-signal-excellent", 100), ("network-wireless", 100)]:
        put(alias, "network.svg", f"network-wireless-connected-{lvl:02d}" if lvl < 100 else "network-wireless-connected-100")
    put("network-wireless-on", "network.svg", "network-wireless-on")
    put("network-wireless-offline", "network.svg", "network-wireless-disconnected")
    put("network-wired", "network.svg", "network-wired")
    put("network-wired-activated", "network.svg", "network-wired-activated")
    put("bluetooth", "network.svg", "network-bluetooth-activated")
    put("bluetooth-active", "network.svg", "network-bluetooth-activated")
    put("bluetooth-paired", "network.svg", "network-bluetooth-activated")
    for pct in range(0, 101, 10):
        put(f"battery-{pct:03d}", "battery.svg", f"Fill{pct}")
        put(f"battery-{pct:03d}-charging", "battery.svg", f"Fill{pct}", bolt=True)
    for alias, pct in [("battery-full", 100), ("battery-good", 80), ("battery-low", 20),
                       ("battery-caution", 10), ("battery-empty", 0), ("battery-missing", 0)]:
        put(alias, "battery.svg", f"Fill{pct}")
    for lvl in ("high", "medium", "low", "muted"):
        put(f"audio-volume-{lvl}", "audio.svg", f"audio-volume-{lvl}")
    put("audio-volume", "audio.svg", "audio-volume-high")
    for alias in ("notifications", "notification", "preferences-system-notifications"):
        put(alias, "notification.svg", "notification-inactive")
    put("klipper", "klipper.svg", "klipper")
    put("kdeconnect", "kdeconnect.svg", "kdeconnect")
    put("device-notifier", "device.svg", "device-notifier")

# ---------- Plasma Style (desktoptheme) ----------
def frame_svg(fill, stroke="none", radius=14, margin=6):
    # Frame 9-slice Plasma: center + tepi + sudut + hint margin
    s = 64; m = radius
    def rect(i, x, y, wd, ht, f):
        return f'<rect id="{i}" x="{x}" y="{y}" width="{wd}" height="{ht}" fill="{f}"/>'
    body = (rect("center", m, m, s-2*m, s-2*m, fill)
            + rect("top", m, 0, s-2*m, m, fill) + rect("bottom", m, s-m, s-2*m, m, fill)
            + rect("left", 0, m, m, s-2*m, fill) + rect("right", s-m, m, m, s-2*m, fill)
            + f'<path id="topleft" d="M0 {m} A{m} {m} 0 0 1 {m} 0 L{m} {m} Z" fill="{fill}"/>'
            + f'<path id="topright" d="M{s-m} 0 A{m} {m} 0 0 1 {s} {m} L{s-m} {m} Z" fill="{fill}"/>'
            + f'<path id="bottomleft" d="M0 {s-m} L{m} {s-m} L{m} {s} A{m} {m} 0 0 1 0 {s-m} Z" fill="{fill}"/>'
            + f'<path id="bottomright" d="M{s-m} {s-m} L{s} {s-m} A{m} {m} 0 0 1 {s-m} {s} Z" fill="{fill}"/>'
            + rect("hint-top-margin", 0, 0, s, margin, "none") + rect("hint-bottom-margin", 0, s-margin, s, margin, "none")
            + rect("hint-left-margin", 0, 0, margin, s, "none") + rect("hint-right-margin", s-margin, 0, margin, s, "none"))
    if stroke != "none":
        body += f'<rect x="0.5" y="0.5" width="{s-1}" height="{s-1}" rx="{radius}" fill="none" stroke="{stroke}"/>'
    return svg(body, f"0 0 {s} {s}")


def panel_background_svg(fill):
    # Dock/shelf ChromeOS: sudut ATAS kanan-kiri melengkung radius 24,
    # bawah kotak nempel tepi bawah layar. Frame default + prefix south-
    # (panel bawah). Panel ora boleh nempel tepi kiri/kanan layar, kalo
    # nempel Plasma matiin border kiri/kanan dan sudut atas jadi kotak;
    # makanya layout/installer ngasih inset 10px tiap sisi.
    def frame(pre):
        def r(i, x, y, wd, ht):
            return f'<rect id="{pre}{i}" x="{x}" y="{y}" width="{wd}" height="{ht}" fill="{fill}"/>'
        def hint(i, x, y, wd, ht):
            return f'<rect id="{pre}hint-{i}-margin" x="{x}" y="{y}" width="{wd}" height="{ht}" fill="none"/>'
        return (r("center", 24, 24, 24, 36) + r("top", 24, 0, 24, 24)
                + r("bottom", 24, 60, 24, 12) + r("left", 0, 24, 24, 36)
                + r("right", 48, 24, 24, 36)
                + f'<path id="{pre}topleft" d="M0 24 A24 24 0 0 1 24 0 L24 24 Z" fill="{fill}"/>'
                + f'<path id="{pre}topright" d="M48 0 A24 24 0 0 1 72 24 L48 24 Z" fill="{fill}"/>'
                + r("bottomleft", 0, 60, 24, 12) + r("bottomright", 48, 60, 24, 12)
                + hint("top", 0, 0, 72, 6) + hint("bottom", 0, 66, 72, 6)
                + hint("left", 0, 0, 12, 72) + hint("right", 60, 0, 12, 72))
    return svg(frame("") + frame("south-"), "0 0 72 72")

def tasks_svg(t):
    groups = ""
    for state, fill in [("normal", "none"), ("hover", t["hover"]), ("focus", t["hover"]),
                        ("attention", t["hover"]), ("minimized", "none")]:
        groups += (f'<g id="{state}-center"><rect x="16" y="16" width="32" height="32" rx="11" fill="{fill}"/></g>'
                   f'<g id="{state}-top"/><g id="{state}-bottom"/><g id="{state}-left"/><g id="{state}-right"/>'
                   f'<g id="{state}-topleft"/><g id="{state}-topright"/><g id="{state}-bottomleft"/>'
                   f'<g id="{state}-bottomright"/>')
    return svg(groups, "0 0 64 64")

def plasma_style(t):
    name = "BeccaChromeOS" + t["name"]
    base = os.path.join(SHARE, "plasma", "desktoptheme", name)
    w(os.path.join(base, "metadata.json"), json.dumps({
        "KPlugin": {"Id": name, "Name": "Becca ChromeOS " + t["name"],
                    "Description": "Plasma Style ChromeOS Material (Becca Labs)",
                    "Authors": [{"Name": "Becca Labs"}], "License": "MIT",
                    "Version": "2.0.0", "Category": "Plasma Theme"},
        "X-Plasma-API": "5.0"}, indent=2) + "\n")
    w(os.path.join(base, "colors"), color_scheme(t))
    w(os.path.join(base, "widgets", "panel-background.svg"), panel_background_svg(t["panel"]))
    w(os.path.join(base, "widgets", "background.svg"), frame_svg(t["surface"], t["border"], 24, margin=14))
    w(os.path.join(base, "widgets", "tooltip.svg"), frame_svg(t["surface"], t["border"], 16))
    w(os.path.join(base, "widgets", "tasks.svg"), tasks_svg(t))
    w(os.path.join(base, "widgets", "viewitem.svg"),
      svg(f'<g id="hover-center"><rect x="11" y="11" width="42" height="42" rx="16" fill="{t["surface2"]}"/></g>'
          f'<g id="selected-center"><rect x="11" y="11" width="42" height="42" rx="16" fill="{t["hover"]}"/></g>'
          f'<g id="selected-hover-center"><rect x="11" y="11" width="42" height="42" rx="16" fill="{t["hover"]}"/></g>',
          "0 0 64 64"))
    w(os.path.join(base, "dialogs", "background.svg"), frame_svg(t["surface"], t["border"], 28, margin=16))
    w(os.path.join(base, "widgets", "button.svg"),
      svg(f'<g id="normal-center"><rect x="2" y="12" width="60" height="40" rx="20" fill="{t["surface2"]}"/></g>'
          f'<g id="hover-center"><rect x="2" y="12" width="60" height="40" rx="20" fill="{t["hover"]}"/></g>'
          f'<g id="pressed-center"><rect x="2" y="12" width="60" height="40" rx="20" fill="{t["accent"]}"/></g>'
          f'<g id="focus-center"><rect x="2" y="12" width="60" height="40" rx="20" fill="none" stroke="{t["accent"]}"/></g>',
          "0 0 64 64"))
    w(os.path.join(base, "widgets", "lineedit.svg"),
      svg(f'<g id="base-center"><rect x="1" y="7" width="62" height="50" rx="25" fill="{t["surface2"]}"/></g>'
          f'<g id="focus-center"><rect x="1" y="7" width="62" height="50" rx="25" fill="{t["surface2"]}" '
          f'stroke="{t["accent"]}"/></g>', "0 0 64 64"))

# ---------- Colors ----------
def rgb(h):
    return ",".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))

def color_scheme(t):
    def section(name, bg, fg, sel_bg=None, sel_fg=None):
        return (f"[{name}]\nBackgroundNormal={rgb(bg)}\nBackgroundAlternate={rgb(t['surface2'])}\n"
                f"ForegroundNormal={rgb(fg)}\nForegroundInactive={rgb(t['muted'])}\n"
                f"ForegroundActive={rgb(t['accent'])}\nForegroundLink={rgb(t['accent'])}\n"
                f"ForegroundVisited={rgb(t['muted'])}\nForegroundNegative=218,68,83\n"
                f"ForegroundNeutral=246,116,0\nForegroundPositive=39,174,96\n"
                f"DecorationFocus={rgb(t['accent'])}\nDecorationHover={rgb(t['accent'])}\n\n")
    out = ("[General]\nName=BeccaChromeOS" + t["name"] + "\nColorScheme=BeccaChromeOS" + t["name"]
           + "\nshadeSortColumn=true\n\n[ColorEffects:Disabled]\nColor=" + rgb(t["muted"])
           + "\nColorAmount=0\nColorEffect=0\nContrastAmount=0.65\nContrastEffect=1\n"
             "IntensityAmount=0.1\nIntensityEffect=2\n\n[ColorEffects:Inactive]\nChangeSelectionColor=true\n"
             "Color=" + rgb(t["surface2"]) + "\nColorAmount=0.025\nColorEffect=2\nContrastAmount=0.1\n"
             "ContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n")
    out += section("Colors:Button", t["surface2"], t["text"])
    out += section("Colors:Complementary", t["panel"], t["panel_text"])
    out += section("Colors:Header", t["surface"], t["text"])
    out += section("Colors:Selection", t["accent"], t["on_accent"])
    out += section("Colors:Tooltip", t["surface"], t["text"])
    out += section("Colors:View", t["surface"], t["text"])
    out += section("Colors:Window", t["bg"], t["text"])
    out += ("[KDE]\ncontrast=4\n\n[WM]\nactiveBackground=" + rgb(t["surface"])
            + "\nactiveForeground=" + rgb(t["text"]) + "\ninactiveBackground=" + rgb(t["bg"])
            + "\ninactiveForeground=" + rgb(t["muted"]) + "\n")
    return out

# ---------- Aurorae window decoration (tombol Material kanan) ----------
def aurorae(t):
    name = "BeccaChromeOS" + t["name"]
    base = os.path.join(SHARE, "aurorae", "themes", name)
    w(os.path.join(base, name + "rc"),
      "[General]\nActiveTextColor=" + t["text"] + "\nInactiveTextColor=" + t["muted"] + "\n"
      "UseTextShadow=false\nAnimation=0\n\n[Layout]\nBorderBottom=10\nBorderLeft=10\nBorderRight=10\n"
      "BorderTop=10\nTitleEdgeTop=6\nTitleEdgeBottom=6\nTitleEdgeLeft=14\nTitleEdgeRight=14\n"
      "TitleHeight=26\nButtonHeight=24\nButtonWidth=30\nButtonSpacing=1\nTitleBorderLeft=14\n"
      "TitleBorderRight=10\nExplicitButtonSpacer=0\nPaddingTop=0\nPaddingBottom=0\nPaddingRight=0\nPaddingLeft=0\n")
    # dekorasi: permukaan rounded, titlebar menyatu
    w(os.path.join(base, "decoration.svg"),
      svg(f'<g id="decoration-center"><rect width="64" height="64" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-top"><rect width="64" height="16" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-bottom"><rect width="64" height="16" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-left"><rect width="16" height="64" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-right"><rect width="16" height="64" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-topleft"><path d="M0 16 A16 16 0 0 1 16 0 L16 16 Z" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-topright"><path d="M48 0 A16 16 0 0 1 64 16 L48 16 Z" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-bottomleft"><path d="M0 48 L16 48 L16 64 A16 16 0 0 1 0 48 Z" fill="{t["surface"]}"/></g>'
          f'<g id="decoration-bottomright"><path d="M48 48 L64 48 A16 16 0 0 1 48 64 Z" fill="{t["surface"]}"/></g>',
          "0 0 64 64"))
    glyph = {
        "minimize": f'<path d="M17 24 h14" stroke="{t["text"]}" stroke-width="2.2" stroke-linecap="round"/>',
        "maximize": f'<rect x="18" y="18" width="12" height="12" rx="2" fill="none" stroke="{t["text"]}" stroke-width="2.2"/>',
        "restore": f'<rect x="16" y="20" width="11" height="11" rx="2" fill="none" stroke="{t["text"]}" stroke-width="2.2"/>'
                   f'<path d="M21 20 v-2 a2 2 0 0 1 2-2 h7 a2 2 0 0 1 2 2 v7 a2 2 0 0 1-2 2 h-2" fill="none" '
                   f'stroke="{t["text"]}" stroke-width="2.2"/>',
        "close": f'<path d="M18.5 18.5 L29.5 29.5 M29.5 18.5 L18.5 29.5" stroke="{t["text"]}" stroke-width="2.2" stroke-linecap="round"/>',
    }
    for btn, g in glyph.items():
        states = ""
        for state, bg in [("active", "none"), ("hover", t["hover"]), ("pressed", t["surface2"]),
                          ("inactive", "none"), ("deactivated", "none")]:
            op = ' opacity="0.45"' if state in ("inactive", "deactivated") else ""
            states += (f'<g id="{state}-center"{op}><rect x="6" y="10" width="36" height="28" rx="14" '
                       f'fill="{bg}"/><g transform="translate(0,0)">{g}</g></g>')
        w(os.path.join(base, btn + ".svg"), svg(states, "0 0 48 48"))

# ---------- Look and Feel (global theme) + layout shelf ----------
LAYOUT_JS = """// Shelf ChromeOS: launcher kiri, ikon app tengah, status+jam kanan.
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
tray.writeConfig("hiddenItems", ["org.kde.plasma.battery"]);
var battery = panel.addWidget("org.kde.plasma.battery");
battery.currentConfigGroup = ["General"];
battery.writeConfig("showPercentage", true);
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "MMM d");
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Inter");
clock.writeConfig("fontSize", 9);
clock.writeConfig("fontWeight", 500);
clock.writeConfig("boldText", false);
"""

def lookandfeel(t):
    name = "BeccaChromeOS" + t["name"]
    base = os.path.join(SHARE, "plasma", "look-and-feel", "org.beccalabs.chromeos." + t["name"].lower())
    w(os.path.join(base, "metadata.json"), json.dumps({
        "KPlugin": {"Id": "org.beccalabs.chromeos." + t["name"].lower(),
                    "Name": "Becca ChromeOS " + t["name"],
                    "Description": "Tema global ChromeOS Material (Becca Labs)",
                    "Authors": [{"Name": "Becca Labs"}], "License": "MIT",
                    "Version": "2.0.0", "Category": "Global Theme"},
        "X-Plasma-API": "5.0"}, indent=2) + "\n")
    up = "ChromeOS-light" if t["name"] == "Light" else "ChromeOS"  # vinceliuice
    scheme = "ChromeOS" + t["name"]               # ChromeOSLight/Dark
    w(os.path.join(base, "contents", "defaults"),
      "[kdeglobals][General]\nColorScheme=" + scheme + "\n\n"
      "[kdeglobals][Icons]\nTheme=" + name + "\n\n"
      "[kdeglobals][KDE]\nwidgetStyle=Breeze\n\n"
      "[plasmarc][Theme]\nname=" + up + "\n\n"
      "[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\n"
      "ButtonsOnLeft=\nButtonsOnRight=IAX\n"
      "theme=__aurorae__svg__ChromeOS-" + t["name"].lower() + "\n")
    w(os.path.join(base, "contents", "layouts", "org.kde.plasma.desktop-layout.js"), LAYOUT_JS)

def main():
    if os.path.isdir(SHARE):
        shutil.rmtree(SHARE)
    for t, glyph, inherit in [(LIGHT, "#111114", "Colloid-Grey-Light"),
                              (DARK, "#F5F5F7", "Colloid-Grey-Dark")]:
        icon_theme("BeccaChromeOS" + t["name"], glyph, inherit)
        upstream_icons("BeccaChromeOS" + t["name"], t["name"].lower(), glyph)
        plasma_style(t)
        # Ikon status tray dari vinceliuice/ChromeOS-kde (GPL-3.0, lihat README)
        up = os.path.join(ROOT, "upstream", t["name"].lower())
        dst = os.path.join(SHARE, "plasma", "desktoptheme",
                           "BeccaChromeOS" + t["name"], "icons")
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(up):
            shutil.copy(os.path.join(up, f), os.path.join(dst, f))
        aurorae(t)
        lookandfeel(t)
        w(os.path.join(SHARE, "color-schemes", "BeccaChromeOS" + t["name"] + ".colors"),
          color_scheme(t))
    # Adaptasi full vinceliuice/ChromeOS-kde (GPL-3.0) buat Plasma 6.8.4:
    # Plasma Style + Aurorae + Colors + Look-and-Feel + Kvantum + layout.
    uf = os.path.join(ROOT, "upstream-full")
    for src, dst in [("plasma/desktoptheme", "plasma/desktoptheme"),
                     ("plasma/look-and-feel", "plasma/look-and-feel"),
                     ("plasma/layout-templates", "plasma/layout-templates"),
                     ("aurorae", "aurorae/themes"),
                     ("color-schemes", "color-schemes"),
                     ("Kvantum", "Kvantum")]:
        shutil.copytree(os.path.join(uf, src), os.path.join(SHARE, dst),
                        dirs_exist_ok=True)
    n = sum(len(f) for _, _, f in os.walk(SHARE))
    print(f"generated {n} files under share/")

if __name__ == "__main__":
    main()
