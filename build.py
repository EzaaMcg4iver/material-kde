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
# Path ikon wifi+baterai kiriman user (zip stat_sys_* Android),
# ditrace dari PNG alpha-nya jadi SVG biar tajam + bisa di-recolor.
USER_WIFI = {1: ('M50 20L66 20L82 24L95 31L106 41L90 60L90 62L85 66L78 77L69 86L69 88L59 98L59 100L56 99L52 92L47 88L43 81L38 77L38 75L10 42L24 29L34 24Z', 'M52 67L65 67L81 71L59 99L55 97L55 95L35 72Z'), 2: ('M50 20L66 20L82 24L95 31L106 41L92 60L69 86L69 88L59 98L59 100L56 99L52 92L47 88L43 81L38 77L38 75L33 71L33 69L10 42L24 29L34 24Z', 'M48 42L73 43L87 48L95 53L93 58L59 99L55 97L55 95L50 91L46 84L21 55L22 52L31 47Z'), 3: ('M48 20L68 20L80 23L94 30L106 41L92 60L69 86L69 88L59 98L59 100L56 99L43 81L10 43L10 41L22 30L36 23Z', 'M53 20L63 20L81 24L93 30L105 40L103 46L93 56L93 58L59 99L55 97L55 95L50 91L46 84L10 42L23 30L35 24Z'), 4: ('M48 20L68 20L80 23L94 30L106 41L92 60L69 86L69 88L59 98L59 100L56 99L43 81L10 43L10 41L22 30L36 23Z', 'M53 20L63 20L81 24L93 30L105 40L103 46L93 56L93 58L59 99L55 97L55 95L50 91L46 84L10 42L23 30L35 24Z')}
USER_BATT = ['M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 42L28 42L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 41L28 41L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 39L28 39L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 38L28 38L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L28 36L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 35L28 35L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 34L28 34L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 33L28 33L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 32L28 32L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 31L28 31L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 31L28 31L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 30L28 30L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 29L28 29L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 28L28 28L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 27L28 27L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 26L28 26L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 24L28 24L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 22L28 22L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 20L28 20L28 18Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15Z']
USER_CHARGE = ['M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 42L16 42L16 44L21 44L21 42L28 42L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 41L16 41L16 44L21 44L22 41L28 41L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 39L16 39L16 44L21 44L21 42L22 42L23 39L28 39L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 38L16 38L16 44L21 44L23 38L28 38L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L24 36L28 36L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L24 36L25 36L25 35L28 35L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L28 34L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L28 33L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L28 32L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 30L13 30L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 29L13 29L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 27L15 27L15 28L13 29L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 26L15 26L15 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 24L16 24L15 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 26L24 26L24 24L28 24L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 22L17 22L15 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 26L24 26L24 22L28 22L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM12 18L12 20L18 20L18 22L17 22L15 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 26L24 26L24 20L28 20L28 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z', 'M15 11L25 11L25 15L30 15L30 16L31 16L31 46L30 46L30 47L10 47L10 46L9 46L9 16L10 16L10 15L15 15ZM19 18L19 20L18 20L18 22L17 22L15 28L14 28L13 31L12 31L12 36L16 36L16 44L21 44L21 42L22 42L22 40L23 40L25 34L26 34L27 31L28 31L28 26L24 26L24 18ZM20 23L21 23L21 29L25 29L25 30L24 30L23 34L21 35L21 37L20 37L20 39L19 39L19 33L15 33L15 32L16 32L17 28L19 27Z']

def wifi_icon(col, level):
    # Ikon wifi kiriman user: fan filled, band belum nyampe sinyal
    # tampil 40% (alpha 102 di PNG aslinya), sisanya solid.
    lvl = max(1, min(4, level)) if level else 1
    full, active = USER_WIFI[lvl]
    dim = "" if level else ' opacity="0.35"'
    # kanvas asli 120, glyph 96x80 di (10,20); skala 0.375 -> tinggi
    # visual 30 (sama rata semua ikon tray), bbox y 9..39, x 6..42.
    return svg(f'<g transform="translate(2.25 1.5) scale(0.375)"{dim}>'
               f'<path d="{full}" fill="{col}" opacity="0.4"/>'
               f'<path d="{active}" fill="{col}"/></g>')

def battery_icon(col, pct, charging=False, bg="#FFFFFF"):
    # Ikon baterai kiriman user: strip vertikal 20 frame level
    # (frame 0..19 ~= 0..100%), filled, bolt cutout pas charging.
    frame = max(0, min(19, round(pct / 100 * 19)))
    d = (USER_CHARGE if charging else USER_BATT)[frame]
    # glyph asli 22x36 di (9,11) dalam frame 40x60; skala 0.833 ->
    # tinggi visual 30 sama rata ikon tray lain, bbox y 9..39.
    return svg(f'<g transform="translate(7.33 -0.17) scale(0.8333)">'
               f'<path d="{d}" fill="{col}" fill-rule="evenodd"/></g>')

# Ikon bluetooth+notifikasi kiriman user (zip stat_sys_data_bluetooth /
# stat_sys_ringer_silent Android), ditrace dari PNG alpha jadi SVG.
USER_BT = "M13.5 40L11.5 42L10 42L8 39L18.5 31L19 29.25L9.75 22.75L8.25 21.25L8.25 19.75L9.75 18L11.5 18L19.75 24.25L20 10.75L21 9L23.25 8.75L37 19.25L37 22.5L27.75 29.25L27.5 30.5L36.5 37L37.25 39.75L23.25 51.25L21 51L20 49.25L20 36L18.75 36ZM26.75 17L25.75 16L24.5 16.75L24.75 25.5L31 21.5L31 20.25ZM27 42.5L30.75 40L31 38.75L25.75 34.5L24.75 34.5L24.75 43.75L26 43.75Z"
USER_NOTIF = "M32.25 39L20 27L20.25 39.5ZM11 11.75L47 47.5L47.25 48.75L45 51L37.25 43.75L11.75 43.5L11.75 39.75L15.75 39L16 22.25L6.25 12.75L8.5 10L9.5 10ZM32.75 14L36.5 16L40 21L41 25L40.75 35L36.75 31.25L36.25 23.25L33.5 19L29 17.25L23.5 18.25L21.25 16L21.25 15L25 13.5L25.25 11L27.25 9L29.5 9L30.75 10L31.5 13.25ZM28.75 50L25.75 49.25L24 46.25L32.25 46L32 48Z"

def bluetooth_icon(col, opacity=1):
    # glyph asli ~29x43 di (8,8) dalam frame 45x60; skala 0.694 ->
    # tinggi visual 30 sama rata semua ikon tray, bbox y 9..39.
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return svg(f'<g transform="translate(8.3 3.45) scale(0.694)"{op}>'
               f'<path d="{USER_BT}" fill="{col}" fill-rule="evenodd"/></g>')

def notification_icon(col, disabled=False):
    # Notifikasi normal: lonceng POLOS tanpa coret (yang satunya, gaya
    # filled sama kayak ikon user), tinggi visual 30 sama rata ikon
    # tray lain (bbox y 9..39). Varian disabled tetap lonceng coret
    # kiriman user (stat_sys_ringer_silent), diskala tinggi 30 juga.
    if disabled:
        return svg(f'<g transform="translate(4.9 2.57) scale(0.714)" opacity="0.55">'
                   f'<path d="{USER_NOTIF}" fill="{col}" fill-rule="evenodd"/></g>')
    return svg(f'<circle cx="24" cy="11" r="2.1" fill="{col}"/>'
               f'<path d="M24 12.5 C18.2 12.5 14.8 17 14.8 23 L14.8 28.8 '
               f'L11.6 34.6 L36.4 34.6 L33.2 28.8 L33.2 23 '
               f'C33.2 17 29.8 12.5 24 12.5 Z" fill="{col}"/>'
               f'<circle cx="24" cy="37.2" r="1.9" fill="{col}"/>')

def launcher_icon(col):
    # Launcher ChromeOS: dot-grid 3x3 (ganti logo Apple sisa tema macOS)
    dots = "".join(f'<circle cx="{13 + i * 11}" cy="{13 + j * 11}" r="3.4" fill="{col}"/>'
                   for i in range(3) for j in range(3))
    return svg(dots)

def volume_icon(col, level):  # 0 mute .. 3 high
    # Tinggi visual 30 sama rata semua ikon tray (speaker y 9..39),
    # digedein dari sebelumnya (~25) biar sejajar wifi/baterai.
    parts = [f'<path d="M9 19 v10 h6 l11 10 V9 L15 19 Z" fill="{col}"/>']
    if level == 0:
        parts.append(f'<path d="M31 19 l10 10 M41 19 L31 29" stroke="{col}" stroke-width="3.8" stroke-linecap="round"/>')
    for i, (x, r) in enumerate(((29.5, 8.5), (33, 13.5))):
        if i < level:
            parts.append(f'<path d="M{x} {24-r*0.72:.1f} A{r} {r} 0 0 1 {x} {24+r*0.72:.1f}" fill="none" '
                         f'stroke="{col}" stroke-width="3.6" stroke-linecap="round"/>')
    return svg("".join(parts))

def simple_icon(col, kind):
    # Semua ikon tray tinggi visualnya sama rata 30 di kanvas 48
    # (bbox y 9..39, center 24,24); skala per-ikon ngikut bbox glyph
    # aslinya. Drive lebar jadi dibatasi lebarnya, bukan tingginya.
    xform = {
        "clipboard": "translate(3.43 4.71) scale(0.857)",   # glyph h35
        "phone": "translate(4 4) scale(0.833)",             # glyph h36
        "brightness": "translate(6 6) scale(0.75)",         # glyph h40
        "wired": "translate(0.77 -0.68) scale(0.968)",      # glyph h31
        "drive": "translate(1.2 1.2) scale(0.95)",          # lebar, cap width
        "moon": "translate(1.5 1.5) scale(0.938)",          # glyph h32
        "bell": "translate(4.54 3.32) scale(0.811)",        # glyph h37
        "bluetooth": "translate(4 4) scale(0.833)",         # glyph h36
    }.get(kind, "translate(4 4) scale(0.833)")
    return svg(f'<g transform="{xform}">{_simple_body(col, kind)}</g>')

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
    if kind == "clipboard":
        return (f'<rect x="13" y="10" width="22" height="30" rx="4" fill="none" stroke="{col}" stroke-width="3.5"/>'
                f'<rect x="19" y="5" width="10" height="8" rx="3" fill="{col}"/>'
                f'<path d="M19 21 h10 M19 28 h10" stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>')
    if kind == "phone":
        return (f'<rect x="16" y="6" width="16" height="36" rx="4" fill="none" stroke="{col}" stroke-width="3.5"/>'
                f'<circle cx="24" cy="36" r="2.2" fill="{col}"/>')
    if kind == "brightness":
        rays = "".join(f'<path d="M24 4 v6 M24 38 v6 M4 24 h6 M38 24 h6 '
                       f'M10 10 l4 4 M34 34 l4 4 M38 10 l-4 4 M14 34 l-4 4" '
                       f'stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>')
        return rays + f'<circle cx="24" cy="24" r="8" fill="{col}"/>'
    if kind == "drive":
        return (f'<rect x="7" y="15" width="34" height="18" rx="4" fill="none" stroke="{col}" stroke-width="3.5"/>'
                f'<circle cx="34" cy="24" r="2.4" fill="{col}"/>'
                f'<path d="M13 24 h12" stroke="{col}" stroke-width="3.5" stroke-linecap="round"/>')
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
    bg = "#FFFFFF" if glyph == "#111114" else "#16161C"
    for pct in range(0, 101, 10):
        w(os.path.join(st, f"battery-{pct:03d}.svg"), battery_icon(glyph, pct, bg=bg))
        w(os.path.join(st, f"battery-{pct:03d}-charging.svg"), battery_icon(glyph, pct, True, bg))
    for n, p in [("battery-full", 100), ("battery-good", 80), ("battery-low", 20),
                 ("battery-caution", 10), ("battery-empty", 0), ("battery-missing", 0)]:
        w(os.path.join(st, n + ".svg"), battery_icon(glyph, p))
    for lvl, names in [(0, ["audio-volume-muted"]), (1, ["audio-volume-low"]),
                       (2, ["audio-volume-medium"]), (3, ["audio-volume-high", "audio-volume"])]:
        for n in names:
            w(os.path.join(st, n + ".svg"), volume_icon(glyph, lvl))
    for n in ("bluetooth-active", "bluetooth", "bluetooth-paired"):
        w(os.path.join(st, n + ".svg"), bluetooth_icon(glyph))
    w(os.path.join(st, "bluetooth-disabled.svg"), bluetooth_icon(glyph, 0.4))
    for n in ("notifications", "notification", "preferences-system-notifications"):
        w(os.path.join(st, n + ".svg"), notification_icon(glyph))
    for n in ("notifications-disabled", "notification-disabled"):
        w(os.path.join(st, n + ".svg"), notification_icon(glyph, disabled=True))
    for n in ("klipper", "clipboard", "edit-paste"):
        w(os.path.join(st, n + ".svg"), simple_icon(glyph, "clipboard"))
    w(os.path.join(st, "kdeconnect.svg"), simple_icon(glyph, "phone"))
    w(os.path.join(st, "device-notifier.svg"), simple_icon(glyph, "drive"))
    for n in ("brightness-high", "brightness-low", "display-brightness", "brightness"):
        w(os.path.join(st, n + ".svg"), simple_icon(glyph, "brightness"))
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
    put("network-wired", "network.svg", "network-wired")
    put("network-wired-activated", "network.svg", "network-wired-activated")
    # Wifi/baterai/bluetooth/notifikasi: ikon kiriman user di
    # icon_theme() (jangan ditimpa
    # upstream). Volume/clipboard/notifikasi/kdeconnect/device: ikon
    # custom bersih di icon_theme(). Ekstrak upstream-nya rusak: grup
    # baterai transform-nya bikin blob hitam, klipper koordinatnya di
    # luar viewBox (kepotong), audio/notif geometrinya berantakan.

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
    # App aktif/berjalan: SATU titik kecil di bawah ikon (bukan garis).
    # Titik di slice center, BUKAN bottom: slice bottom di-tile Plasma
    # jadi titiknya berulang banyak + kegedean. Center di-stretch
    # sekali, hasilnya satu titik kecil.
    groups = ""
    # Background abu di semua state dihilangin (request user): app
    # aktif/hover cukup titik bawah aja, tanpa kotak/pill abu.
    for state, fill, dot in [("normal", "none", t["muted"]),
                             ("hover", "none", t["muted"]),
                             ("focus", "none", t["text"]),
                             ("attention", "none", t["text"]),
                             ("minimized", "none", t["muted"])]:
        groups += (f'<g id="{state}-center"><rect x="8" y="6" width="48" height="44" rx="13" fill="{fill}"/>'
                   f'<circle cx="32" cy="56" r="2.4" fill="{dot}"/></g>'
                   f'<g id="{state}-top"/><g id="{state}-left"/><g id="{state}-right"/>'
                   f'<g id="{state}-topleft"/><g id="{state}-topright"/>'
                   f'<g id="{state}-bottom"/>'
                   f'<g id="{state}-bottomleft"/><g id="{state}-bottomright"/>')
    return svg(groups, "0 0 64 64")

def plasma_style(t):
    name = "BeccaChromeOS" + t["name"]
    base = os.path.join(SHARE, "plasma", "desktoptheme", name)
    w(os.path.join(base, "metadata.json"), json.dumps({
        "KPlugin": {"Id": name, "Name": "Becca ChromeOS " + t["name"],
                    "Description": "Plasma Style ChromeOS Material (Becca Labs)",
                    "Authors": [{"Name": "Becca Labs"}], "License": "MIT",
                    "Version": "2.4.0", "Category": "Plasma Theme"},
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
// Sudut atas dock melengkung: panel dikasih inset 16px kiri/kanan biar
// ora nempel tepi layar (kalo nempel, Plasma bikin sudutnya kotak).
// Bawah tetap nempel tepi bawah, ora floating.
try { panel.floating = false; } catch (e) {}
try { panel.alignment = "center"; } catch (e) {}
try {
  var geo = screenGeometry(panel.screen);
  panel.lengthMode = "custom";
  panel.length = geo.width - 32;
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
"""

def lookandfeel(t):
    name = "BeccaChromeOS" + t["name"]
    base = os.path.join(SHARE, "plasma", "look-and-feel", "org.beccalabs.chromeos." + t["name"].lower())
    w(os.path.join(base, "metadata.json"), json.dumps({
        "KPlugin": {"Id": "org.beccalabs.chromeos." + t["name"].lower(),
                    "Name": "Becca ChromeOS " + t["name"],
                    "Description": "Tema global ChromeOS Material (Becca Labs)",
                    "Authors": [{"Name": "Becca Labs"}], "License": "MIT",
                    "Version": "2.4.0", "Category": "Global Theme"},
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
    for t, up in [(LIGHT, "ChromeOS-light"), (DARK, "ChromeOS")]:
        w(os.path.join(SHARE, "plasma", "desktoptheme", up,
                       "widgets", "tasks.svg"), tasks_svg(t))
        # Desktoptheme yang AKTIF itu upstream ChromeOS-light/ChromeOS,
        # panel-background bawaannya kotak -> sudut atas dock ora rounded.
        # Timpa pake shelf rounded Becca (radius 24 atas, bawah nempel).
        w(os.path.join(SHARE, "plasma", "desktoptheme", up,
                       "widgets", "panel-background.svg"),
          panel_background_svg(t["panel"]))
    n = sum(len(f) for _, _, f in os.walk(SHARE))
    print(f"generated {n} files under share/")

if __name__ == "__main__":
    main()
