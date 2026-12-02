# Karten in der Datenbank (Sammlung `karten`)

Die Rezeptbibliothek ist ein privates Artefakt. Jede Karte ist ein Dokument in seiner Datenbank, Sammlung `karten`,
Dokument-ID = Slug (Kleinbuchstaben, Ziffern, Bindestriche; bei Gleichheit mit einer vorhandenen Karte hängt die Seite
`-2`, `-3` … an). Fotos und PDFs liegen als Assets im Speicher des Artefakts; das Dokument zeigt mit ihrer ID darauf.

Geschrieben werden Karten von drei Stellen, alle mit denselben Feldern:
- vom Skill im Chat (`SKILL.md`, `<ins_artefakt>`; Dokument aus `scripts/datenbank.py dokument`),
- von der Seite mit „Karte anlegen“ (Rezept-JSON aus dem Chat),
- von der Seite mit „Mit Claude erstellen“ (Claude liest das Rezept im Artefakt, Auftrag: `artefakt-auftrag.md`).

| Feld | Inhalt |
|---|---|
| `slug` | wie die Dokument-ID |
| `rezept` | die Rezept-JSON als Objekt (`rezept-format.md`), ohne `foto.datei` |
| `foto` | `{id, typ}` = Asset des Titelfotos, oder `null` (dann „Foto folgt“) |
| `pdf` | `{id}` = Asset der PDF-Karte, oder `null` (dann „PDF fehlt noch“; `<workflow_pdfs_nachziehen>`) |
| `herkunft` | `chat` (Skill im Chat oder „Karte anlegen“) oder `claude-im-artefakt` („Mit Claude erstellen“) |
| `gesichert` | `false`; bleibt für eine mögliche lokale Sicherung reserviert, der Kern wertet es nicht aus |
| `erstellt`, `aktualisiert` | ISO-Zeiten (UTC) |
| `datei` | nur bei `chat`: Name der Rezept-JSON (`<slug>.json`) |
| `quelle_dateien` | nur bei `claude-im-artefakt`: Fotos/PDFs des Rohrezepts `{id, name, typ, rolle, groesse}` |
| `link`, `text`, `fragen` | nur bei `claude-im-artefakt`: Link und Hinweise der Person, offene Rückfragen von Claude |

So verhält sich die Seite:
- Alle Kacheln kommen aus `karten`, sortiert nach Kategorie, dann Titel. Suche, Kategorie- und Tag-Filter bauen sich bei
  jeder Änderung neu auf, die Zeile unter dem Titel zählt die Karten.
- Die Kartenansicht (`#karte/<slug>`, `#karte/<slug>/pdf`) baut die Web-Ansicht aus `rezept` nach (wie `.web` in
  `assets/vorlage.html`); die PDF-Karte zeichnet das PDF-Asset mit pdf.js, „Drucken“ und „Teilen“ übergeben es über
  `downloads`. Darunter stehen Herkunft, Annahmen, Handschrift und offene Fragen.
- Löschen (Mülleimer auf der Kachel, „Löschen“ in der Kartenansicht) entfernt Dokument und Assets; die Seite hält einige
  Sekunden lang Kopien für „Rückgängig“.
- „Mit Claude erstellen“ schickt den Auftrag aus `references/artefakt-auftrag.md` (von `baue_seite.py` als `bibliothek-daten`
  eingebettet, zusammen mit Kategorien und Farben), die Bilder (Fotos als JPEG ≤ 1800 px, PDF-Seiten gerendert) und den
  Text an `sample.json` (Stufe `complex`). Antwort: `{ok, rezept, fragen}` oder `{ok: false, grund}`. Gespeichert wird
  mit `pdf: null`.
- Für Entwickler: `data()` aus der Datenbank ist eingefroren. Die Seite arbeitet deshalb mit einer Kopie
  (`JSON.parse(JSON.stringify(…))`).

Die Seite trägt `<meta name="rezeptbibliothek-fassung" content="<Version>">`. Daran erkennt der Skill eine Bibliothek dieses
Plugins und ihre Fassung (`<workflow_aktualisieren>`).
