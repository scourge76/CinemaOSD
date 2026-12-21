"""Pure state adapter and PNG renderer. No network or Home Assistant imports."""

import re
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

APPS = {
    "com.amazon.amazonvideo.livingroom": "Prime Video",
    "com.netflix.ninja": "Netflix",
    "com.google.android.youtube.tv": "YouTube",
    "com.disney.disneyplus": "Disney+",
    "com.apple.atve.androidtv.appletv": "Apple TV",
    "org.jellyfin.androidtv": "Jellyfin",
    "com.plexapp.android": "Plex",
    "com.spotify.tv.android": "Spotify",
}
BAD = {
    "",
    "none",
    "unknown",
    "unavailable",
    "unbekannt",
    "no signal",
    "pcm zero",
    "-",
    "---",
    "off",
}


def clean(v):
    s = " ".join(str(v).split())[:100]
    return "" if s.lower() in BAD else s


def channels(x, subs=0):
    values = x.get("channels") or []
    if isinstance(values, str):
        values = re.split(r"[,;\s]+", values)
    unique = list(dict.fromkeys(str(a).upper() for a in values if clean(a)))
    if subs and any(a in unique for a in ["SW", "SW1", "SW2", "SW3", "SW4"]):
        unique = [a for a in unique if not re.fullmatch("SW[1-4]?", a)] + [
            f"SW{i + 1}" for i in range(subs)
        ]
    return unique


def adapt(data, opts):
    def val(k):
        return clean(data.get(k, {}).get("state"))

    avr = data.get("avr", {})
    tv = data.get("tv", {})
    src = clean(avr.get("source"))
    tvpath = src.casefold() == opts.get("tv_source", "TV Audio").casefold() or not val(
        "avr"
    )
    app = APPS.get(tv.get("app_id")) if val("tv") else None
    internal = tvpath and app and not val("external")
    source = (
        (val("external") or app or clean(tv.get("app_name")) or src) if tvpath else src
    )
    video = "" if internal else val("tv_video" if tvpath else "video")
    ok = bool(val("avr") and val("audio"))
    if "power" in data:
        ok = ok and val("power").lower() in ("on", "true", "1", "standby off")
    vol = avr.get("volume_level")
    volume = (
        "MUTE"
        if avr.get("is_volume_muted")
        else f"{vol * 100 - 80:.1f} dB"
        if isinstance(vol, (float, int))
        else ""
    )
    result = {
        "source": source or "TV",
        "video": video,
        "hdr": val("hdr"),
        "volume": volume if ok else "",
        "audio": val("audio") if ok else "",
        "mode": val("mode") if ok else "",
    }
    for k in ("input", "output"):
        valid = ok and val(k)
        result[k] = (
            channels(data[k], int(opts.get("subs", 0)) if k == "output" else 0)
            if valid
            else []
        )
        result[k + "_label"] = val(k) if valid else ""
    return result


def render(state, width=720, language="en"):
    w = 900
    h = 470
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    white = "#F4F7FF"
    dim = "#A7B7CE"
    blue = "#71CEFF"
    green = "#65EDB4"

    def rect(x, y, r, b, rad, color):
        d.rounded_rectangle((x, y, r, b), rad, fill=color)

    def label(x, y, t, size, color=white, limit=800, anchor="lm"):
        font = ImageFont.truetype(
            str(Path(__file__).with_name("DejaVuSans-Bold.ttf")), size
        )
        t = str(t)
        if font.getlength(t) > limit:
            while t and font.getlength(t + "…") > limit:
                t = t[:-1]
            t += "…"
        d.text((x, y), t, fill=color, font=font, anchor=anchor)

    rect(0, 0, 899, h - 1, 36, "#0B1221")
    for i, b in enumerate([12, 26, 40, 26, 12]):
        rect(
            40 + i * 9,
            55 - b // 2,
            44 + i * 9,
            55 + b // 2,
            2,
            green if i > 1 else blue,
        )
    label(104, 55, "CinemaOSD", 29)
    label(860, 55, state["volume"], 26, white, 210, "rm")
    d.line((38, 104, 862, 104), "#28364B", 2)
    for j, (k, c, title) in enumerate(
        [
            ("input", blue, "EINGANG" if language == "de" else "INPUT"),
            ("output", green, "AUSGANG" if language == "de" else "OUTPUT"),
        ]
    ):
        x = 40 + j * 432
        label(x, 144, title, 18, c)
        label(x + 386, 144, state[k + "_label"] or "—", 24, c, 206, "rm")
        label(x, 194, state["audio" if not j else "mode"] or "—", 32, white, 388)
        cs = state[k]
        if not cs:
            label(
                x,
                280,
                "Keine Kanaldaten" if language == "de" else "No channel data",
                21,
                dim,
            )
        for i, name in enumerate(cs[:18]):
            xx = x + i % 6 * 65
            yy = 236 + i // 6 * 45
            rect(xx, yy, xx + 58, yy + 37, 8, "#14344D" if not j else "#103A36")
            label(
                xx + 29,
                yy + 19,
                name if i < 17 or len(cs) == 18 else "+" + str(len(cs) - 17),
                16,
                c,
                55,
                "mm",
            )
    d.line((450, 136, 450, 358), "#28364B", 2)
    rect(24, 388, 875, 448, 18, "#182539")
    label(48, 418, state["source"], 23, white, 300)
    label(
        848,
        418,
        "   ·   ".join(filter(None, [state["video"], state["hdr"]])),
        21,
        dim,
        462,
        "rm",
    )
    out = BytesIO()
    im.resize((width, round(h * width / w)), Image.Resampling.LANCZOS).save(out, "PNG")
    return out.getvalue()
