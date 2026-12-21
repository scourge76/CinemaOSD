"""Render illustrative HDMI data for documentation."""

from pathlib import Path

from custom_components.cinemaosd.render import adapt, render


def scene(mode, fmt, speakers, video, hdr, src):
    return dict(
        avr=dict(state="on", source=src, volume_level=0.5),
        audio=dict(state=mode),
        mode=dict(state=mode),
        input=dict(state=fmt, channels=speakers.split()),
        output=dict(
            state="5.1.4",
            channels=["FL", "C", "FR", "SW", "SL", "SR", "FHL", "FHR", "RHL", "RHR"],
        ),
        video=dict(state=video),
        hdr=dict(state=hdr),
    )


for name, data in [
    (
        "atmos",
        scene(
            "Dolby Atmos",
            "5.1.2",
            "FL C FR SW SL SR TML TMR",
            "4K · 23.976 Hz",
            "Dolby Vision",
            "Apple TV · HDMI 1",
        ),
    ),
    (
        "dts",
        scene(
            "DTS:X", "7.1", "FL C FR SW SL SR SBL SBR", "4K · 24 Hz", "HDR10", "Blu-ray"
        ),
    ),
]:
    Path("docs/tv-v020/" + name + ".png").write_bytes(
        render(adapt(data, {"subs": 2}), width=960)
    )

games = scene("PCM", "5.1", "FL C FR SW SL SR", "4K · 120 Hz · VRR", "HDR10", "PS5 Pro")
games["mode"]["state"] = "Dolby Surround"
off = dict(
    avr=dict(state="off"),
    tv=dict(state="on", app_id="com.netflix.ninja"),
    hdr=dict(state="Dolby Vision"),
)
live = dict(
    games,
    avr=dict(state="on", source="TV Audio", is_volume_muted=True),
    external=dict(state="Sky · HDMI 2"),
    tv_video=dict(state="1080p · 50 Hz"),
    hdr=dict(state="SDR"),
    audio=dict(state="Dolby Digital"),
)
for name, case in [("gaming", games), ("standby", off), ("satellite", live)]:
    Path("docs/tv-v020/" + name + ".png").write_bytes(
        render(adapt(case, {"subs": 2}), width=960, language="de")
    )
