# Rezept-JSON – Feldbeschreibung

Eine Datei je Rezept im Arbeitsordner: `<slug>.json`; in der Bibliothek steht sie als Feld `rezept` des Datenbank-Dokuments. Der Slug besteht aus Kleinbuchstaben mit Bindestrichen, die Umlaute ausgeschrieben (`kartoffel-gurkensalat`, `weizenbroetchen`).
Ein vollständiges Beispiel steht in `beispiel-kartoffel-gurkensalat.json`.

| Feld | Pflicht | Inhalt |
|---|---|---|
| `titel` | ja | Name des Gerichts, so wie er auf der Rezeptseite steht. |
| `titel_deckblatt` | nein | Liste der Zeilen für den großen Titel auf dem Deckblatt, z. B. `["Kartoffel-", "Gurkensalat"]`. Bei langen Namen von Hand sinnvoll umbrechen. Fehlt das Feld, wird `titel` genommen. Zu lange Zeilen verkleinert die Vorlage selbst, bis 20 pt. |
| `untertitel` | nein | Kurze Zeile in Kursiv unter dem Titel, z. B. „mit Dill, Petersilie & Senf-Honig-Dressing“. Nur Fakten aus dem Rezept. |
| `kategorie` | ja | Eine aus der Tabelle in SKILL.md. Bestimmt die Akzentfarbe. |
| `tags` | nein | Liste kurzer Stichworte, z. B. `["vegetarisch", "Kartoffel", "Gurke"]`. Hauptzutaten, Teigart, Ernährung. Vorhandene Tags aus anderen Karten und `_Bibliothek/katalog.json` wiederverwenden. Sie erscheinen als kleine Schilder neben der Kategorie oben links auf dem Deckblatt-Foto (auch im Druck) und auf der Kachel der Rezeptbibliothek. Ein Wort je Tag, höchstens ca. 7 (ab 8 warnt `baue_karte.py`). |
| `farbe` | nein | Eigene Farben `["#akzent", "#akzent-dunkel", "#akzent-hell"]`. Nur nutzen, wenn eine neue Kategorie eingeführt wird. |
| `portionen` | ja | `{"anzahl": "4", "einheit": "Portionen"}`. Die Einheit darf auch „Brötchen“, „Stück“, „Gläser“ oder „Blech“ sein. Steht groß im ersten Feld der Statusleiste. |
| `zeit` | nein | `{"wert": "ca. 40 Min", "label": "gesamt"}`. Geschätzte Zeiten immer mit „ca.“. Labels in der Statusleiste höchstens ein Wort („gesamt“, „Arbeit“, „Reifezeit“), denn bei fünf Feldern wird es eng. |
| `niveau` | nein | `einfach`, `mittel` oder `anspruchsvoll`. Steuert das Balken-Symbol. Standard ist `einfach`. |
| `extra` | nein | Ein zusätzliches Statusfeld, z. B. `{"wert": "8–12 h", "label": "Gehzeit", "icon": "hourglass"}`. Mögliche Icons: `hourglass`, `clock`, `leaf`, `people`. |
| `ernaehrung` | nein | z. B. „vegetarisch“ oder „vegan“. Nur angeben, wenn es nach den Zutaten sicher stimmt. |
| `zutaten` | ja | Liste von Gruppen: `{"gruppe": "Dressing", "liste": [["3 EL", "Weißweinessig"], …]}`. Die Gruppe darf fehlen. Eine Zutat ohne Menge bekommt `""` als Menge. Gibt es mehrere Mengenvarianten (z. B. für 9 oder 6 Brötchen), wird jede Variante eine eigene Gruppe. |
| `zubereitung` | ja | Liste von Abschnitten: `{"abschnitt": "Vorbereiten", "schritte": [["Stichwort", "Rest des Satzes."], …]}`. Den Abschnitt nur bei mehr als 6 Schritten oder klaren Phasen (Teig / Backen) angeben. Ein Schritt kann auch ein reiner String ohne Stichwort sein. Die Nummern laufen über alle Abschnitte durch. |
| `tipp` | nein | Höchstens ein Tipp: ein optionaler Hinweis aus dem Original, der die Schritte sonst aufblähen würde. Keinen eigenen Rat hinzuerfinden. |
| `notizen` | nein | `false` blendet das Notizfeld aus. Standard ist `true`. Das Feld erscheint ohnehin nur, wenn Platz ist. |
| `foto` | nein | `{"datei": "bilder/<slug>.jpg", "position": "38% 50%", "nachweis": "Name / Plattform", "quelle": "URL"}`. `position` ist der Bildausschnitt (CSS `object-position`, x y). Welches Foto: Foto-Regel in SKILL.md (`<foto>`): eigenes Foto (Nachweis „Eigenes Foto“), sonst das Foto aus der Quelle (Urheber/Seite, Link in `quelle`), sonst ein recherchiertes Foto (Urheber/Seite, Link in `quelle`) oder ein KI-Bild (Nachweis „KI-generiert“). In der Datenbank fehlt `datei`; das Foto liegt dort als Asset (`foto.id` des Dokuments). Der Platzhalter erscheint nur, wenn `foto` fehlt. Der Nachweis steht klein in der Fußzeile. |
| `annahmen` | nein | Liste von Dingen, die nicht im Original standen. Wird nicht gedruckt, aber im Abschluss genannt. |
| `handschrift` | nein | Liste der übernommenen handschriftlichen Änderungen, je Eintrag kurz „gedruckt → handschriftlich“, z. B. `"Wasser: 300 g → 320 g"`, `"Backzeit: 45 Min. → 50 Min. (Notiz „50'“)"`. Wird nicht gedruckt (auf der Karte steht nur der neue Wert), aber im Abschluss genannt. Siehe Prinzip „Handschrift gilt immer“ in SKILL.md. |
| `quelle` | nein | Woher das Rezept stammt (Datei, URL). Wird nicht gedruckt. |

Die Seite der Bibliothek liest aus `rezept` vor allem `titel`, `untertitel`, `kategorie`, `tags`, `zutaten`, `portionen`, `zeit`
und `foto.position` (Felder des Dokuments: `datenbank-format.md`). Claude im Artefakt („Mit Claude erstellen“) schreibt die JSON
nach `artefakt-auftrag.md`, ohne `foto`. `scripts/datenbank.py auspacken` macht aus einem Dokument wieder eine Datei im
Arbeitsordner und ergänzt `foto.datei`. Neue Felder hier immer auch in `artefakt-auftrag.md` nachtragen.

## Was nicht im JSON steht

- **Leiste und Web-Ansicht:** Die Karten-HTML aus `baue_karte.py` hat oben eine Leiste und eine Web-Ansicht; beides kommt
  fest aus `assets/vorlage.html`, ist nur am Bildschirm sichtbar und fehlt im Druck und im PDF (`@media print`). In der
  Bibliothek baut die Seite die Kartenansicht selbst aus `rezept` nach; die HTML-Datei dient nur zum Rendern des PDFs.
