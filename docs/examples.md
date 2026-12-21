# Dashboard and remote control

Run the action once to populate the image. Substitute the actual entity ID if HA assigned another name.

```yaml
type: picture-entity
entity: image.cinemaosd
show_name: false
show_state: false
tap_action:
  action: perform-action
  perform_action: cinemaosd.show
```

For a remote, keep the existing HA trigger and replace the action with the following block. The example uses a helper button so it can also be tested without a remote. Create a button helper and substitute its entity ID.

```yaml
alias: CinemaOSD on request
triggers:
  - trigger: state
    entity_id: input_button.cinema_info
    not_from:
      - unknown
      - unavailable
actions:
  - action: cinemaosd.show
mode: single
```

## Diagnosis

| Symptom | Check |
| --- | --- |
| No image | Run the action after startup. Check the HA log and image entity ID. |
| No channels | Check the AVR power, input format and both channels attributes. A layout alone cannot identify speakers. |
| Dashboard works, TV blank | Listen for quickbars.notify in Developer Tools. Check target ID, overlay permission and URL reachability from the TV before expiry. |
| Wrong source | Match the configured TV input name exactly. Clear stale external source overrides. |
| Bild bleibt leer | Nach dem Start die Aktion ausführen und die Bild-Entität prüfen. |
| TV bleibt leer | QuickBars-ID, Einblendungsrecht und Erreichbarkeit der HA-Adresse vom Fernseher prüfen. |

## Development

Use a fresh Python 3.12 environment. The smoke test starts a temporary local HA instance on loopback port 18123. It substitutes interface enumeration and the unused outbound image client for sandbox compatibility. The HA config flow, action, event bus and both HTTP downloads are real. No TV is contacted.

```sh
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests
PYTHONPATH=. python tests/smoke.py
PYTHONPATH=. python tests/demo.py
```

![Example Atmos signal](tv-v020/atmos.png)
![Example DTS signal](tv-v020/dts.png)

Both examples are simulated. App and codec names identify the reported signals. Logos identify formats and sources. Brand assets are excluded from the MIT license.
