# Gaspreis-App einrichten (kostenlos, ca. 10 Minuten)

Die App zeigt den täglichen Gaspreis am deutschen Handelspunkt THE: EEX-Gastagesindex für heute, morgen (Day-Ahead) und gestern, den Verlauf und die Ausgleichsenergiepreise. Die Daten kommen von der freien Schnittstelle von Trading Hub Europe.

GitHub holt die Preise automatisch alle 2 Stunden ab und stellt die Seite kostenlos bereit (GitHub Pages). Sie brauchen dafür nur ein kostenloses GitHub-Konto. Das geht am einfachsten am PC.

## 1. Konto und Repository anlegen

1. Auf https://github.com ein kostenloses Konto anlegen.
2. Oben rechts **+ → New repository**.
3. Name: `gaspreis`, Sichtbarkeit: **Public** (nötig für kostenloses GitHub Pages). **Create repository**.

## 2. GitHub Pages einschalten (vor dem Hochladen)

1. Im Repository **Settings → Pages**.
2. Bei **Source** „**GitHub Actions**“ wählen.

## 3. Dateien hochladen

1. Im Repository **Add file → Upload files** (bzw. auf der leeren Seite „uploading an existing file“).
2. Den **Inhalt** des entpackten Ordners `gaspreis-app` in das Fenster ziehen, also alle Dateien und den Ordner `.github`.
3. **Commit changes**.

Wichtig: Der Ordner `.github` beginnt mit einem Punkt und ist in Windows/macOS manchmal ausgeblendet.
Falls er nicht mit hochgeladen wurde: **Add file → Create new file**, als Namen `.github/workflows/update.yml` eintippen, den Inhalt der Datei `update.yml` hineinkopieren und speichern.

## 4. Ersten Lauf prüfen

1. Reiter **Actions** öffnen. Falls GitHub fragt, Workflows erlauben.
2. „Gaspreise aktualisieren“ läuft nach dem Hochladen von selbst. Sonst: anklicken → **Run workflow**.
3. Nach etwa einer Minute steht im Lauf die Adresse, z. B. `https://IHR-NAME.github.io/gaspreis/`.

## 5. Auf dem Android-Handy als App

1. Die Adresse in **Chrome** öffnen.
2. Menü **⋮ → „App installieren“** oder **„Zum Startbildschirm hinzufügen“**.
3. Die App startet dann vom Startbildschirm im eigenen Fenster und zeigt auch offline die zuletzt geladenen Werte.

## Gut zu wissen

- **Kosten:** keine. GitHub Actions und Pages sind für öffentliche Repositories kostenlos.
- **Aktualisierung:** alle 2 Stunden. Der Wert „heute“ ist vorläufig und wird von THE im Tagesverlauf angepasst, „gestern“ ist final. Den Takt können Sie in `.github/workflows/update.yml` bei `cron` ändern.
- **Pausierter Zeitplan:** GitHub kann zeitgesteuerte Abläufe in Repositories ohne Aktivität nach 60 Tagen anhalten. Dann im Reiter Actions den Workflow wieder aktivieren.
- **Preise:** Großhandelspreise in €/MWh, ohne Netzentgelte, Steuern und Abgaben. Quelle: Trading Hub Europe GmbH.

## Dateien

| Datei | Zweck |
|---|---|
| `index.html` | die App |
| `data.json` | Preisdaten (wird automatisch aktualisiert; enthält schon Werte ab Juni 2026) |
| `update.py` | holt die Preise von THE |
| `.github/workflows/update.yml` | Zeitplan und Veröffentlichung |
| `manifest.webmanifest`, `sw.js`, `icon-*.png` | machen die Seite installierbar und offline nutzbar |
