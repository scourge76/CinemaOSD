# Denon compatibility / Modellcheck

CinemaOSD reads HA entities, not receiver model numbers. The table compares selected older, smaller, newer and larger receivers against the [European Denon Remote list](https://apps.apple.com/de/app/denon-avr-remote/id982072900), the [US list](https://apps.apple.com/us/app/denon-avr-remote/id982072900) and [Denon AVR Diagnostics](https://github.com/dr-apple/ha-denon-avr-diagnostics). AVR and AVC prefixes vary by market. Checked 21 December 2026.

Die Tabelle trennt die Unterstützung der Denon-Fernbedienungs-App vom Nachweis der für CinemaOSD nötigen Kanäle. Die Jahresgruppen folgen den App-Listen. Ein Kandidat ist keine Funktionszusage.

| Group / Gruppe | Selected models / Auswahl | Evidence / Beleg |
| --- | --- | --- |
| 2014–15 | X7200W, X4200W, X6200W | Remote only, older interface generation / ältere Schnittstelle, offen |
| 2016–17 | X2300W, X3300W, X4300H, X6300H, X3400H, X4400H, X6400H, X8500H | Candidates / unbestätigt |
| 2018 | X1500H | Diagnostics reference hardware / Referenzgerät der Diagnoseintegration |
| 2018–19 | X3500H, X4500H, X6500H, X1600H, X2600H, X3600H | Candidates / unbestätigt |
| 2020 | AVC-X4700H | Real HA channel snapshot rendered in a separate HA instance / echte Kanaldaten im HA-Testsystem |
| 2020 | X2700H, X3700H, X6700H, A110 | Candidates / unbestätigt |
| 2021 | X1700H, X8500HA, S760H | Candidates / unbestätigt |
| 2022 | X2800H, X3800H, X4800H, A1H | Candidates / unbestätigt |
| 2023–24 | X1800H, S770H, X6800H, A10H | Candidates / unbestätigt |
| 2026 US list | X2900H, X3900H, S980H | Candidates / unbestätigt |

No physical testing of the other receivers was performed. Marantz network receivers with equivalent HA data may work. No Marantz model has been validated here.

## Check your receiver / Prüfung vor Ort

1. Play known stereo PCM and open Developer Tools → States. Check that the input sensor has a layout such as 2.0 and a channels attribute containing FL and FR.
2. Select an upmixer. Verify the input stays stereo while the active output list changes. Repeat with a known multichannel track.
3. Run cinemaosd.show for each signal and compare with the AVR information page. Check HDMI and HDR separately. A working volume control alone proves nothing about channel reporting.
4. Report model, firmware, HA and diagnostics versions, layouts and sanitized channel lists via [Issues](https://github.com/scourge76/CinemaOSD/issues). Omit serial numbers, IP addresses, IDs and access links.

Zum Test PCM-Stereo abspielen. Unter Entwicklerwerkzeuge → Zustände müssen die Eingangskanäle FL und FR im Attribut `channels` stehen. Einen Upmixer einschalten. Der Eingang bleibt Stereo, die aktiven Ausgangskanäle sollten sich ändern. Mit einer Mehrkanalspur wiederholen und die Anzeige per `cinemaosd.show` mit der Info-Seite des Receivers vergleichen. HDMI und HDR getrennt prüfen. Bitte nur anonymisierte Ergebnisse melden.

The diagnostics provider uses the local AppCommand0300 interface for GetAudioInfo, GetInputSignal, GetActiveSpeaker and GetVideoInfo. Firmware and region can affect available fields. No raw receiver requests are made by CinemaOSD.
