#!/usr/bin/env python3
"""Baut die Seite der Rezeptbibliothek fürs Artefakt (index.html).

Die Bibliothek kennt nur Karten aus der Datenbank des Artefakts (Sammlung `karten`). Die Seite selbst enthält deshalb
keine Kacheln: Sie liest die Karten beim Öffnen aus der Datenbank. Gebaut wird sie aus `assets/bibliothek.html`
(Modus `online`), mit dem Auftrag für „Mit Claude erstellen“ aus `references/artefakt-auftrag.md`.

Aufruf:
  python3 -I baue_seite.py <zielordner> [--titel "Rezeptbibliothek"]

Ergebnis: <zielordner>/index.html (und bilder/titelbild.jpg, falls assets/titelbild.jpg vorhanden ist).
Der Titel landet im <title> der Seite; er ist der Name des Artefakts in der Galerie von claude.ai.
Die Ausgabe nennt die Dateien, die beim Veröffentlichen mitgegeben werden.
"""
import argparse
import datetime
import html
import json
import shutil
import sys
from pathlib import Path

SKRIPTE = Path(__file__).resolve().parent
sys.path.insert(0, str(SKRIPTE))
from baue_karte import KATEGORIEN  # noqa: E402  (Kategorien und Farben nur dort pflegen)

SKILL = SKRIPTE.parent
VORLAGE = SKILL / "assets" / "bibliothek.html"
AUFTRAG = SKILL / "references" / "artefakt-auftrag.md"
TITELBILD = SKILL / "assets" / "titelbild.jpg"


def e(text):
    return html.escape(str(text), quote=True)


def fassung():
    """Version des Plugins aus .claude-plugin/plugin.json; sie steht in der Seite (meta „rezeptbibliothek-fassung“)."""
    try:
        manifest = SKILL.parent.parent / ".claude-plugin" / "plugin.json"
        return str(json.loads(manifest.read_text(encoding="utf-8"))["version"])
    except (OSError, ValueError, KeyError):
        return "unbekannt"


def seite(stand, mit_titelbild, titel):
    auftrag = AUFTRAG.read_text(encoding="utf-8").strip()
    nutzdaten = {"kategorien": [[k, *f] for k, f in KATEGORIEN.items()], "tags": [], "auftrag": auftrag}
    daten = ('<script type="application/json" id="bibliothek-daten">'
             + json.dumps(nutzdaten, ensure_ascii=False).replace("<", "\\u003c") + "</script>")
    titelbild = ""
    if mit_titelbild:
        titelbild = ('  <figure class="titelbild"><img src="bilder/titelbild.jpg" alt="" width="2048" height="682" '
                     'fetchpriority="high"></figure>')
    fuss = (f"    <p>Stand der Seite {e(stand)}. Neue Rezepte kommen über den Skill im Chat oder über „Neues Rezept“ "
            "hierher und stehen sofort in der Bibliothek.</p>\n"
            "    <p>Privat. Nur du siehst diese Bibliothek.</p>")
    ersetzen = {
        "STAND": e(stand), "MODUS": "online", "DATEN": daten,
        "ZUSAMMENFASSUNG": "Rezeptkarten im A5-Format", "TITELBILD": titelbild,
        "KATEGORIE_CHIPS": ('      <button type="button" class="chip alle" data-kat="" aria-pressed="true">'
                            'Alle <span class="zahl">0</span></button>'),
        "TAG_GRUPPEN": "", "KACHELN": "", "FUSS": fuss, "FASSUNG": e(fassung()),
    }
    text = VORLAGE.read_text(encoding="utf-8")
    for schluessel, wert in ersetzen.items():
        text = text.replace("{{" + schluessel + "}}", wert)
    if "{{" in text:
        sys.exit("FEHLER: Platzhalter in assets/bibliothek.html nicht ersetzt.")
    alt = "<title>Rezeptbibliothek</title>"
    if text.count(alt) != 1:
        sys.exit("FEHLER: <title> in assets/bibliothek.html nicht gefunden.")
    return text.replace(alt, f"<title>{e(titel)}</title>")


def main():
    p = argparse.ArgumentParser(description="Seite der Rezeptbibliothek fürs Artefakt bauen.")
    p.add_argument("ziel", help="Ordner für index.html")
    p.add_argument("--titel", default="Rezeptbibliothek", help="Name des Artefakts (<title>)")
    a = p.parse_args()
    titel = a.titel.strip() or "Rezeptbibliothek"
    ziel = Path(a.ziel).expanduser().resolve()
    ziel.mkdir(parents=True, exist_ok=True)
    stand = datetime.date.today().strftime("%d.%m.%Y")
    mit_titelbild = TITELBILD.exists()
    (ziel / "index.html").write_text(seite(stand, mit_titelbild, titel), encoding="utf-8")
    dateien = []
    if mit_titelbild:
        (ziel / "bilder").mkdir(exist_ok=True)
        shutil.copyfile(TITELBILD, ziel / "bilder" / "titelbild.jpg")
        dateien.append("bilder/titelbild.jpg")
    print(f"SEITE: {ziel / 'index.html'}")
    print(f"FASSUNG: {fassung()}")
    print(f"TITEL: {titel}")
    print("DATEIEN: " + (", ".join(dateien) if dateien else "keine"))


if __name__ == "__main__":
    main()
