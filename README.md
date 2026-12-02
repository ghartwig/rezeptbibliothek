# Rezeptbibliothek

Ein Claude-Plugin für die eigene, private Rezeptsammlung. Claude macht aus einem Rezept – Foto, PDF, Text oder Link –
eine Rezeptkarte im A5-Format: vorne ein Foto, hinten das Rezept mit Zutaten und knapper Zubereitung, als PDF zum
Drucken, Falten und Teilen. Alle Karten stehen in einer Rezeptbibliothek, einem privaten Artefakt in deinem
Claude-Konto, das du auch am Handy öffnest.

## Was du brauchst

- Claude Code (Terminal) oder die Claude-Desktop-App mit dem Code-Tab
- Einen Mac mit Chrome oder Edge (daraus entsteht das PDF der Karte); `git` und `python3` müssen laufen – fehlen sie,
  bietet macOS beim ersten Aufruf die Befehlszeilenwerkzeuge an
- Kein GitHub-Konto: Das Repo ist öffentlich

## Installation

In Claude Code die beiden Befehle nacheinander eingeben, jeden einzeln mit Eingabetaste:

```
/plugin marketplace add ghartwig/rezeptbibliothek
```

```
/plugin install rezeptbibliothek@rezeptbibliothek
```

Der erste meldet die Quelle an, der zweite installiert das Plugin daraus. Danach eine neue Sitzung starten. Im Code-Tab der Desktop-App stehen die in Claude Code installierten Plugins ebenfalls
bereit.

## Bibliothek einrichten

```
/rezeptbibliothek:einrichten
```

Claude legt in deinem Konto ein privates Artefakt „Rezeptbibliothek“ an und merkt sich seine Adresse. Den Link bekommst
du im Chat; am Handy öffnest du die Bibliothek in der Claude-App.

## Benutzen

Im Chat sagen:

| Satz | Was passiert |
|---|---|
| „Mach daraus eine Rezeptkarte“ (mit Foto, PDF, Text oder Link) | neue Karte mit Foto und PDF, direkt in der Bibliothek |
| „Fehlende PDFs nachziehen“ | PDFs für Karten, die in der Bibliothek mit „Mit Claude erstellen“ entstanden sind |
| „Überarbeite die Karte Linsensuppe: nur 2 Portionen“ | ändert eine vorhandene Karte |
| „Rezeptbibliothek aktualisieren“ | bringt die neueste Fassung der Bibliotheksseite in dein Artefakt; die Karten bleiben |

In der Bibliothek selbst: „Neues Rezept“ → „Mit Claude erstellen“ legt eine Karte auch unterwegs an. Beim ersten Mal
fragt claude.ai, ob die Seite Claude fragen darf; das bestätigst du selbst. Die Anleitung steht auch in der Bibliothek
unter „Anleitung“.

Fotos: Claude nimmt dein eigenes Foto, sonst eines aus der Quelle, sonst ein recherchiertes oder eines aus einem
Bildwerkzeug, das bei dir verbunden ist (die Kosten nennt Claude vorher). Woher das Foto stammt, steht klein auf der Karte.

## Updates

Beide Befehle nacheinander, jeden einzeln:

```
/plugin marketplace update rezeptbibliothek
```

```
/plugin update rezeptbibliothek@rezeptbibliothek
```

Der erste holt den neuen Stand der Quelle, erst der zweite bringt das Plugin auf die neue Fassung. Danach eine neue
Sitzung starten. Bringt ein Update eine neue Fassung der Bibliotheksseite, im Chat
„Rezeptbibliothek aktualisieren“ sagen.

## Was wo liegt

- Deine Karten, Fotos und PDFs liegen nur in deinem Artefakt (Datenbank und Speicher). Auf deinem Rechner bleibt die
  Adresse der Bibliothek im Datenordner des Plugins; Arbeitsdateien entstehen nur vorübergehend.
- Die Bibliothek ist privat, solange du den Link nicht über „Teilen“ freigibst.

## Aufbau des Plugins

```
.claude-plugin/marketplace.json        Marketplace (nur dieses Plugin)
plugins/rezeptbibliothek/
  .claude-plugin/plugin.json           Name und Version
  skills/einrichten/SKILL.md           legt die Bibliothek an
  skills/rezeptkarte/SKILL.md          Karten bauen, ablegen, nachziehen, überarbeiten, Seite aktualisieren
  skills/rezeptkarte/assets/           Kartenvorlage, Bibliotheksseite, Titelbild
  skills/rezeptkarte/scripts/          baue_karte.py, render.py (PDF über Chrome/Edge), baue_seite.py, datenbank.py
  skills/rezeptkarte/references/       Rezept-Format, Datenbank-Format, Auftrag für „Mit Claude erstellen“, Beispiel
```

Die Skripte brauchen nur Python 3 (Standardbibliothek); für das PDF muss Chrome, Edge oder Chromium installiert sein.

## Pflege

Jede Änderung, die bei allen ankommen soll: `version` in `plugins/rezeptbibliothek/.claude-plugin/plugin.json`
hochzählen, committen, pushen. Ohne neue Version bringt `/plugin update` die Änderung nicht. Ändert sich
`assets/bibliothek.html`, danach im Chat „Rezeptbibliothek aktualisieren“.
