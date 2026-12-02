#!/usr/bin/env python3
"""Rendert eine Rezeptkarten-HTML zu PDF und prüft, ob alles auf die Seite passt.

Läuft auf dem Mac (Chrome oder Edge) und in der Linux-Sandbox der Claude-App
(Chromium, auch das von Playwright).

Aufruf:
    python3 -I render.py <karte.html> [--kopie <kopie.pdf>] [--vorschau <ordner>]

- Das PDF landet immer neben der HTML (gleicher Name, Endung .pdf).
- --kopie: optional eine zweite Ablage, z. B. Rezepte/Salate/Kartoffel-Gurkensalat.pdf
- --vorschau: wohin das Vorschau-PNG kommt (Standard: <TMPDIR>/rezeptkarte-vorschau)

Ausgabe: eine Zeile "FIT: {...}" mit dem Ergebnis der Einpassung, danach die Pfade.
Exit-Code 2, wenn der Inhalt selbst bei kleinster Schrift nicht passt (dann Text kürzen).
Exit-Code 1 bei technischen Fehlern (kein Browser, kein PDF).
"""
import argparse
import glob
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAC_BROWSER = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
LINUX_BROWSER = ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "microsoft-edge"]


def finde_browser():
    eigener = os.environ.get("REZEPTKARTE_BROWSER")
    if eigener and Path(eigener).exists():
        return eigener
    for pfad in MAC_BROWSER:
        if Path(pfad).exists():
            return pfad
    for name in LINUX_BROWSER:
        pfad = shutil.which(name)
        if pfad:
            return pfad
    # Chromium aus Playwright (in Sandboxen oft vorinstalliert, z. B. unter /opt/pw-browsers
    # oder dort, wohin PLAYWRIGHT_BROWSERS_PATH zeigt)
    ordner = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""), "~/.cache/ms-playwright",
              "/root/.cache/ms-playwright", "/ms-playwright", "/opt/pw-browsers"]
    for muster in [f"{o}/chromium*/chrome-linux*/chrome" for o in ordner if o and o != "0"] + \
                  ["/opt/pw-browsers/chromium/chrome"]:
        treffer = sorted(glob.glob(os.path.expanduser(muster)))
        if treffer:
            return treffer[-1]
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            pfad = p.chromium.executable_path
        if pfad and Path(pfad).exists():
            return pfad
    except Exception:
        pass
    return None


def browser_args(browser, profil):
    args = [browser, "--headless=new", "--disable-gpu", "--virtual-time-budget=15000",
            f"--user-data-dir={profil}"]
    if platform.system() == "Linux":
        # In Containern läuft der Prozess meist als root, dann braucht Chromium diese Schalter.
        args += ["--no-sandbox", "--disable-dev-shm-usage"]
    return args


def lies_einpassung(browser, profil, url):
    lauf = subprocess.run(browser_args(browser, profil) + ["--dump-dom", url],
                          capture_output=True, text=True, timeout=120)
    m = re.search(r'<body[^>]*\sdata-fit="([^"]*)"', lauf.stdout)
    return html.unescape(m.group(1)) if m else "{}"


def drucke_pdf(browser, profil, url, pdf):
    if pdf.exists():
        pdf.unlink()
    subprocess.run(browser_args(browser, profil) + ["--no-pdf-header-footer", f"--print-to-pdf={pdf}", url],
                   capture_output=True, timeout=120)
    return pdf.exists() and pdf.stat().st_size > 0


def erzeuge_vorschau(pdf, ordner):
    """Legt <ordner>/<pdf-name>.png an. Gibt den Pfad zurück oder None."""
    ordner.mkdir(parents=True, exist_ok=True)
    ziel = ordner / (pdf.name + ".png")
    if ziel.exists():
        ziel.unlink()
    if shutil.which("qlmanage"):
        subprocess.run(["qlmanage", "-t", "-s", "2400", "-o", str(ordner), str(pdf)], capture_output=True)
        if ziel.exists():
            return ziel
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", "200", "-singlefile", str(pdf), str(ziel.with_suffix(""))],
                       capture_output=True)
        if ziel.exists():
            return ziel
    try:
        import fitz  # PyMuPDF
        with fitz.open(str(pdf)) as doc:
            doc[0].get_pixmap(dpi=200).save(str(ziel))
        if ziel.exists():
            return ziel
    except Exception:
        pass
    return None


def main():
    parser = argparse.ArgumentParser(description="Rezeptkarte rendern und Einpassung prüfen.")
    parser.add_argument("html")
    parser.add_argument("--kopie", default="")
    parser.add_argument("--vorschau", default=str(Path(tempfile.gettempdir()) / "rezeptkarte-vorschau"))
    a = parser.parse_args()

    karte = Path(a.html).expanduser().resolve()
    if not karte.is_file():
        print(f"HTML nicht gefunden: {karte}", file=sys.stderr)
        return 1
    pdf = karte.with_suffix(".pdf")
    url = karte.as_uri()

    browser = finde_browser()
    if not browser:
        print("Kein Chrome, Edge oder Chromium gefunden. Die HTML ist fertig, das PDF kann auf dem Mac "
              "nachgerendert werden.", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory() as profil:
        fit_text = lies_einpassung(browser, profil, url)
        print(f"FIT: {fit_text}")
        if not drucke_pdf(browser, profil, url, pdf):
            print("PDF wurde nicht erzeugt.", file=sys.stderr)
            return 1
    print(f"PDF: {pdf}")

    if a.kopie:
        kopie = Path(a.kopie).expanduser()
        kopie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, kopie)
        print(f"KOPIE: {kopie.resolve()}")

    png = erzeuge_vorschau(pdf, Path(a.vorschau).expanduser())
    if png:
        print(f"VORSCHAU: {png}")
    else:
        print("WARNUNG: Kein Vorschau-PNG erzeugt – PDF direkt ansehen.")

    try:
        fit = json.loads(fit_text or "{}")
    except json.JSONDecodeError:
        fit = {}
    if not fit:
        print("WARNUNG: Einpassung nicht gemeldet – Vorschau genau prüfen.")
        return 0
    if not fit.get("schriften", True):
        print("WARNUNG: Webschriften nicht geladen (offline?) – Ersatzschrift im PDF.")
    z = fit.get("zubereitung", 1)
    if z < 1:
        print("HINWEIS: Schrift der Zubereitung auf %.1f pt verkleinert." % (11 * z))
    if not fit.get("passt"):
        print("PASST NICHT: Zubereitung oder Zutaten kürzen und neu rendern.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
