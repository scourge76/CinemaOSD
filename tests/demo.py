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
            "Apple TV",
        ),
    ),
    (
        "dts",
        scene(
            "DTS:X", "7.1", "FL C FR SW SL SR SBL SBR", "4K · 24 Hz", "HDR10", "Blu-ray"
        ),
    ),
]:
    Path("docs/" + name + ".png").write_bytes(render(adapt(data, {})))
