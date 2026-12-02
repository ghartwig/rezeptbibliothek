#!/usr/bin/env python3
"""Baut aus einer Rezept-JSON die druckfertige Rezeptkarten-HTML (A4 quer, zwei A5-Hälften).

Aufruf:
    python3 -I baue_karte.py <rezept.json> [<ausgabe.html>]

Ohne Ausgabepfad landet die HTML neben der JSON (gleicher Dateiname, Endung .html).
Das Format der JSON steht in references/rezept-format.md, ein Beispiel in
references/beispiel-kartoffel-gurkensalat.json.
"""
import html
import json
import sys
from pathlib import Path
from urllib.parse import quote

VORLAGE = Path(__file__).resolve().parent.parent / "assets" / "vorlage.html"

# Kategorie -> (Akzent, Akzent dunkel, Akzent hell). Weiße Schrift auf "Akzent" muss lesbar bleiben.
KATEGORIEN = {
    "Salate":            ("#5a7d37", "#3e5a23", "#eef3e5"),
    "Brot & Brötchen":   ("#9a6428", "#6b4416", "#f6eee3"),
    "Suppen & Eintöpfe": ("#b0522b", "#7a3519", "#f8ebe4"),
    "Hauptgerichte":     ("#8c3b3b", "#5f2525", "#f5e9e8"),
    "Beilagen":          ("#6f6a2a", "#4b471a", "#f2f1e1"),
    "Kuchen & Gebäck":   ("#a84f63", "#743343", "#f8e9ec"),
    "Desserts":          ("#7b5aa0", "#553c73", "#efe9f5"),
    "Frühstück":         ("#9a6b0c", "#6a4906", "#fbf3df"),
    "Saucen & Dips":     ("#3f6f78", "#284c53", "#e7f0f1"),
    "Getränke":          ("#3d5f8f", "#273f62", "#e8eef6"),
    "Sonstiges":         ("#5f5a52", "#3e3a34", "#f0eee9"),
}

NIVEAU = {"einfach": 1, "mittel": 2, "anspruchsvoll": 3}

warnungen = []


def e(text):
    return html.escape(str(text), quote=True)


def niveau_icon(stufe):
    bars = []
    for i, (x, y) in enumerate([(5, 15), (12, 10), (19, 5)]):
        op = "" if i < stufe else ' opacity=".35"'
        bars.append(f'<path d="M{x} 19V{y}" stroke-width="3"{op}/>')
    return f'<svg class="i" viewBox="0 0 24 24">{"".join(bars)}</svg>'


def icon(name):
    return f'<svg class="i"><use href="#i-{name}"/></svg>'


def status_zelle(icon_html, wert, label, haupt=False):
    klasse = "st main" if haupt else "st"
    return (f'        <div class="{klasse}">\n          {icon_html}\n'
            f'          <div><b>{e(wert)}</b><small>{e(label)}</small></div>\n        </div>')


def baue(rezept, html_pfad):
    for feld in ("titel", "kategorie", "portionen", "zutaten", "zubereitung"):
        if not rezept.get(feld):
            sys.exit(f"Pflichtfeld fehlt: {feld}")

    kategorie = rezept["kategorie"]
    if rezept.get("farbe"):
        farben = tuple(rezept["farbe"])
    elif kategorie in KATEGORIEN:
        farben = KATEGORIEN[kategorie]
    else:
        warnungen.append(f"Unbekannte Kategorie „{kategorie}“, nehme die Farbe von „Sonstiges“.")
        farben = KATEGORIEN["Sonstiges"]

    portionen = rezept["portionen"]
    anzahl, einheit = str(portionen["anzahl"]), portionen.get("einheit", "Portionen")
    zeit = rezept.get("zeit") or {}
    niveau = rezept.get("niveau", "einfach")
    stufe = NIVEAU.get(niveau)
    if stufe is None:
        warnungen.append(f"Niveau „{niveau}“ unbekannt (einfach / mittel / anspruchsvoll).")
        stufe = 1

    # Statusleiste
    zellen = [status_zelle(icon("people"), anzahl, einheit, haupt=True)]
    if zeit.get("wert"):
        zellen.append(status_zelle(icon("clock"), zeit["wert"], zeit.get("label", "gesamt")))
    zellen.append(status_zelle(niveau_icon(stufe), niveau, "Niveau"))
    if rezept.get("extra"):
        x = rezept["extra"]
        zellen.append(status_zelle(icon(x.get("icon", "hourglass")), x["wert"], x.get("label", "")))
    if rezept.get("ernaehrung"):
        zellen.append(status_zelle(icon("leaf"), rezept["ernaehrung"], "Ernährung"))
    if len(zellen) > 5:
        warnungen.append("Mehr als 5 Felder in der Statusleiste – das wird eng.")
    spalten = " ".join(["1.15fr"] + ["1fr"] * (len(zellen) - 1))

    # Zutaten
    zutaten = []
    for gruppe in rezept["zutaten"]:
        if gruppe.get("gruppe"):
            zutaten.append(f'          <h4>{e(gruppe["gruppe"])}</h4>')
        zutaten.append("          <ul>")
        for menge, name in gruppe["liste"]:
            zutaten.append(f'            <li><span class="amt">{e(menge)}</span><span>{e(name)}</span></li>')
        zutaten.append("          </ul>")
    notizen = ""
    if rezept.get("notizen", True):
        notizen = ('          <div class="notes">\n            <h4>Notizen</h4>\n            '
                   + '<div class="ln"></div>' * 12 + "\n          </div>")

    # Zubereitung
    schritte, n = [], 0
    for abschnitt in rezept["zubereitung"]:
        if abschnitt.get("abschnitt"):
            schritte.append(f'            <li class="phase">{e(abschnitt["abschnitt"])}</li>')
        for schritt in abschnitt["schritte"]:
            n += 1
            if isinstance(schritt, str):
                stich, text = "", schritt
            else:
                stich, text = schritt
            if len(stich) + len(text) > 170:
                warnungen.append(f"Schritt {n} ist lang ({len(stich) + len(text)} Zeichen) – kürzen?")
            fett = f"<b>{e(stich)}</b> " if stich else ""
            schritte.append(f'            <li><span class="n">{n}</span><div>{fett}{e(text)}</div></li>')
    tipp = ""
    if rezept.get("tipp"):
        tipp = f'          <div class="tip"><strong>Tipp</strong>{e(rezept["tipp"])}</div>'

    # Deckblatt
    foto = rezept.get("foto") or {}
    if foto.get("datei"):
        bild = html_pfad.parent / foto["datei"]
        if not bild.exists():
            warnungen.append(f"Foto nicht gefunden: {bild}")
        pos = e(foto.get("position", "50% 50%"))
        foto_html = (f'      <div class="photo"><img src="{e(foto["datei"])}" alt="" '
                     f'style="object-position: {pos}"></div>')
    else:
        warnungen.append("Kein Foto angegeben – Deckblatt zeigt einen Platzhalter.")
        foto_html = '      <div class="photo leer">Foto folgt</div>'
    nachweis = f'Titelfoto: {e(foto["nachweis"])}' if foto.get("nachweis") else ""

    # Tags als kleine Schilder neben der Kategorie auf dem Deckblatt-Foto
    tags = [str(t).strip() for t in rezept.get("tags", []) if str(t).strip()]
    if len(tags) > 7:
        warnungen.append(f"{len(tags)} Tags – auf dem Deckblatt wird es voll, lieber höchstens 7.")
    tags_html = "\n".join(f'        <span class="schild">{e(t)}</span>' for t in tags)

    zeilen = rezept.get("titel_deckblatt") or [rezept["titel"]]
    titel_deckblatt = "<br>".join(e(z) for z in zeilen)
    untertitel = ""
    if rezept.get("untertitel"):
        untertitel = f'        <p class="sub">{e(rezept["untertitel"])}</p>'
    meta = [f'          <span>{icon("people")}{e(anzahl)} {e(einheit)}</span>']
    if zeit.get("wert"):
        meta.append(f'          <span>{icon("clock")}{e(zeit["wert"])}</span>')
    meta.append(f'          <span>{niveau_icon(stufe)}{e(niveau)}</span>')

    ersetzen = {
        "TITEL": e(rezept["titel"]),
        "KATEGORIE": e(kategorie),
        "ACCENT": farben[0], "ACCENT_INK": farben[1], "ACCENT_SOFT": farben[2],
        "STATUS_SPALTEN": spalten,
        "STATUS_KLASSE": " viele" if len(zellen) >= 5 else "",
        "STATUS_HTML": "\n".join(zellen),
        "ZUTATEN_HTML": "\n".join(zutaten),
        "NOTIZEN_HTML": notizen,
        "ZUBEREITUNG_HTML": "\n".join(schritte),
        "TIPP_HTML": tipp,
        "NACHWEIS": nachweis,
        "FOTO_HTML": foto_html,
        "TAGS_HTML": tags_html,
        "TITEL_DECKBLATT": titel_deckblatt,
        "UNTERTITEL_HTML": untertitel,
        "META_HTML": "\n".join(meta),
        # Knopf „PDF drucken“: render.py legt das PDF mit gleichem Namen neben die HTML.
        "PDF_DATEI": e(quote(html_pfad.with_suffix(".pdf").name)),
    }
    seite = VORLAGE.read_text(encoding="utf-8")
    for schluessel, wert in ersetzen.items():
        seite = seite.replace("{{" + schluessel + "}}", wert)
    if "{{" in seite:
        sys.exit("Platzhalter in der Vorlage nicht ersetzt – Vorlage prüfen.")
    html_pfad.write_text(seite, encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    json_pfad = Path(sys.argv[1]).resolve()
    html_pfad = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else json_pfad.with_suffix(".html")
    rezept = json.loads(json_pfad.read_text(encoding="utf-8"))
    baue(rezept, html_pfad)
    print(f"HTML: {html_pfad}")
    for w in warnungen:
        print(f"WARNUNG: {w}")


if __name__ == "__main__":
    main()
