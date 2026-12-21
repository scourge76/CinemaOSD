# CinemaOSD · Einrichtung und Beispiele / Setup and examples

[Deutsch](DE.md) · [English](../README.md) · [Denon](compatibility.md) · [Dashboard YAML](examples.md)

## 1 · Integration

Einstellungen → Geräte & Dienste → Integration hinzufügen → CinemaOSD. Spätere Änderungen sind im Menü unter „Neu konfigurieren“ möglich. Die Screenshots stammen aus einem lokalen HA-Core-Testsystem mit Beispieldaten.

Settings → Devices & services → Add integration → CinemaOSD. Use Reconfigure for changes. These screenshots show the German interface in a local test instance with example entities.

![Home Assistant integration menu](tv-v020/setup-menu.png)

## 2 · Eingänge und Anzeige / Signals and display

| Signalquellen / Sources | Darstellung / Display |
| --- | --- |
| ![QuickBars and entities](tv-v020/setup-inputs.png) | ![Position, language, size](tv-v020/setup-options.png) |

Links die eigenen Entitäten auswählen. DEMO und die Beispieladresse ersetzen oder für den reinen Dashboard-Betrieb beide Felder leer lassen. Rechts Position, Sprache, Dauer, Breite und Subwoofer festlegen. [QuickBars installieren](https://play.google.com/store/apps/details?id=dev.trooped.tvquickbars) und [TV-Benachrichtigungen einrichten](https://quickbars.app/guide) nur für das TV-Overlay.

Select your actual entities. Replace DEMO and the example address for TV notifications, or leave both fields blank for dashboard-only operation. Choose position, language, duration, width and subwoofer count. Run `cinemaosd.show` to populate the image and [add the card](examples.md).

## 3 · Alltagssituationen / Signal examples

The first image is an actual HA dashboard image response based on anonymized receiver readings. The other five are simulated input scenarios rendered by the same integration. These images show the overlay content, not photographs of a TV.

Das erste Bild wurde über die HA-Bildentität mit anonymisierten Messwerten abgerufen. Die fünf weiteren Beispiele zeigen simulierte Signalzustände. Die Bilder zeigen den Inhalt der Anzeige, keine TV-Fotos.

### YouTube · Stereo → Auro-Matic

![Stereo upmix](tv-v020/dashboard.png)

Zwei Eingangskanäle, zusätzliche aktive Höhenkanäle und zwei konfigurierte Subwoofer. The input stays stereo while the receiver expands the output.

### Apple TV · Dolby Atmos

![Dolby Vision movie](tv-v020/atmos.png)

Film mit Dolby Vision und Bildfrequenz vom HDMI-Sensor. The AVR provides the HDMI signal and the TV provides HDR.

### Blu-ray · DTS:X

![Blu-ray](tv-v020/dts.png)

7.1 am Eingang, andere Lautsprecherbelegung am Ausgang. Input and output layouts can differ.

### PS5 Pro · 120 Hz

![Game](tv-v020/gaming.png)

VRR und 120 Hz erscheinen, wenn der gewählte Sensor sie meldet. VRR and refresh rate come from the selected sensor.

### Sky · HDMI 2

![Satellite](tv-v020/satellite.png)

Direkte HDMI-Verbindung zum TV, Ton über TV Audio, Receiver stumm. The TV supplies the picture details while the AVR is muted.

### Netflix · AVR aus / AVR off

![Receiver off](tv-v020/standby.png)

Die App und Dolby Vision bleiben sichtbar. Kein alter Lautsprecherstatus wird übernommen. Stale speaker data is hidden.
