# CinemaOSD für Home Assistant

[Einrichtung mit Screenshots und sechs Beispielen](walkthrough.md) · [Denon-Modellübersicht](compatibility.md)

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=scourge76&repository=CinemaOSD&category=integration)

[English](../README.md) · [Beispiele und Tests](examples.md)

Welche Kanäle kommen am Verstärker an und welche Lautsprecher nutzt er nach der Signalverarbeitung? Ein Tastendruck zeigt beides im Dashboard und auf Wunsch direkt im Fernsehbild.

![Deutsche HA-Ausgabe mit PCM und Auro-Matic](tv-v020/dashboard.png)

Dieses Bild wurde über die Bild-Entität der Testinstallation abgerufen. Die anonymisierten Werte stammen von einem Denon. Der Receiver meldet 4.1.4 mit einem Basskanal. Mit zwei konfigurierten Subwoofern zeigt der Ausgang 4.2.4 mit SW1 und SW2. Gelb steht für Eingang, Grün für Ausgang, Grau für inaktiv. Die Zahl im Kreis kommt vom optionalen Preset-Sensor (1 oder 2). SDR wird ausgeblendet. Für eine HDMI-Kennzeichnung den Port im Quellnamen angeben, etwa Sky HDMI 2. Die Anzeige zeigt keine gemessenen Einzelpegel.

## Dashboard und Google TV

| Ziel | Was wird benötigt? |
| --- | --- |
| HA-Dashboard | CinemaOSD und die unten genannten Signalquellen. QuickBars-Felder leer lassen. |
| Dashboard und TV gleichzeitig | Zusätzlich QuickBars auf dem Fernseher und beide QuickBars-Felder in CinemaOSD. |

### QuickBars auf dem Fernseher installieren

1. [QuickBars für Home Assistant im Google Play Store](https://play.google.com/store/apps/details?id=dev.trooped.tvquickbars&hl=de) auf dem Google TV oder Android TV installieren. Die App von Trooped ist separat erhältlich und nicht im HACS-Paket enthalten.
2. App auf dem TV öffnen, mit der eigenen Home-Assistant-Instanz verbinden und den Anweisungen zur Freigabe der Einblendung folgen. Im [Herstellerhandbuch](https://quickbars.app/guide) helfen Kapitel 1 und 5.
3. TV-Benachrichtigungen einrichten und die QuickBars-Ziel-ID für diesen Fernseher übernehmen. In CinemaOSD diese ID und die vom TV erreichbare HA-Basis-URL eintragen. Die ID ist keine HA-Entitäts-ID.
4. Über Entwicklerwerkzeuge → Aktionen `cinemaosd.show` ausführen. Die Dashboard-Karte zeigt das letzte Bild dauerhaft bis zur nächsten Aktualisierung oder zum Neustart. Das TV-Bild verschwindet nach der eingestellten Dauer.
5. [Dashboard-Karte mit Tippfunktion einrichten](examples.md). Bei fehlendem TV-Bild unter Entwicklerwerkzeuge → Ereignisse auf `quickbars.notify` lauschen und die Aktion erneut ausführen. Fehlt das Ereignis, beide Felder prüfen. Kommt es an, Ziel-ID, TV-Berechtigung und Netzwerk prüfen.

## Einrichtung

1. Den Ordner `custom_components/cinemaosd` vollständig in das HA-Konfigurationsverzeichnis kopieren. Der Zielpfad ist normalerweise `/config/custom_components/cinemaosd/manifest.json`. Home Assistant neu starten.
2. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach CinemaOSD suchen.
3. Als AV-Receiver den Denon- oder Marantz-Mediaplayer und als Fernseher den Android-TV-Remote-Mediaplayer wählen. Die Lautstärke setzt die Denon-Skalierung mit −80 dB bei 0 voraus.
4. Audio-Eingangsformat, Klangmodus, Eingangskanäle und aktive Ausgangskanäle auswählen. In den Entwicklerwerkzeugen prüfen, ob beide Kanalsensoren das Attribut `channels` liefern. Als Quelle eignet sich beispielsweise [Denon AVR Diagnostics](https://github.com/dr-apple/ha-denon-avr-diagnostics). Der Mediaplayer allein reicht nicht aus.
5. Für den reinen HA-Betrieb QuickBars-ID und Basis-URL leer lassen. Deutsch auswählen. Unter Entwicklerwerkzeuge → Aktionen einmal `cinemaosd.show` ausführen. Die Bild-Entität anschließend ins Dashboard einbinden.
6. Für ein TV-Overlay zusätzlich QuickBars auf dem Fernseher mit HA verbinden und die Anzeige über anderen Apps erlauben. Im Menü der Integration unter Neu konfigurieren die Ziel-ID sowie die vom TV erreichbare HA-Adresse mit Protokoll und Port eintragen. Beispiel `http://homeassistant.local:8123`. Keinen Pfad oder Zugangsschlüssel anhängen.

## Optionale Signale

- Der Stromsensor sollte im Betrieb ON melden. Bei ausgeschaltetem Receiver oder fehlendem Audioformat werden keine Kanäle markiert.
- Der Eingang „TV Audio“ lässt sich umbenennen. Bei diesem Eingang liefert der Fernseher die Quelle. Bei erkannten internen Apps entfällt das HDMI-Signal. Für externe Geräte am TV kann ein eigener Sensor die Quelle vorgeben. Bei internen Apps muss er off oder unknown melden.
- An allen anderen Eingängen liefert der AVR das HDMI-Format. Die Bildfrequenz erscheint, wenn sie im Signaltext enthalten ist. HDR kommt aus einem separaten TV-Sensor.
- Vier Positionen, 1 bis 60 Sekunden, 360 bis 1200 Pixel Bildbreite. Die tatsächliche Größe am TV hängt auch von QuickBars ab.

## Grenzen der Vorschau

Die Anwendung braucht keinen Proxmox-Dienst. Ein Tastendruck muss in HA bereits als Auslöser verfügbar sein. Herstellertasten und HDR werden nicht über ADB ausgelesen. Für den Betrieb ohne Zusatzsoftware auf dem Fernseher steht das HA-Dashboard zur Verfügung. Ein Signalwechsel löst keine automatische Einblendung aus.

Getestet mit HA Core 2025.1.4 und Python 3.12. Keine Freigabe für alle HA-Versionen oder TV-Modelle. Ein Eintrag pro Installation. Bilder liegen im Arbeitsspeicher. Im TV-Modus funktioniert die zufällige Bildadresse ohne Anmeldung für die Anzeigedauer plus 30 Sekunden. Keine Freigabe ins Internet einrichten. Ereignisprotokolle vertraulich behandeln.

Zum Entfernen den Integrationseintrag löschen, den Ordner entfernen und HA neu starten.
