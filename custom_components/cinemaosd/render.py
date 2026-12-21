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
    if subs and any(
        a in unique for a in ["LFE", "LFE/SW", "SW", "SW1", "SW2", "SW3", "SW4"]
    ):
        unique = [a for a in unique if not re.fullmatch("SW[1-4]?|LFE|LFE/SW", a)] + [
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
    result["preset"] = val("preset") if val("preset") in ("1", "2") else ""
    port = re.search(r"(?i)\bHDMI\s*(\d+)\b", result["source"])
    if port:
        result["port"] = "HDMI " + port[1]
        result["source"] = result["source"][: port.start()].rstrip(" ·/-")
    return result


def render(state, width=720, language="en"):
    """Build the same compact signal panel used by the TV."""
    root = Path(__file__).parent
    logos = root / "logos"
    de = language == "de"
    inp = set(state["input"])
    out = set(state["output"])
    fmt_in = state["input_label"] or "-"
    fmt_out = state["output_label"] or "-"
    subs = sorted(out & {"SW1", "SW2", "SW3", "SW4"})
    if subs and re.fullmatch(r"\d+\.\d+(?:\.\d+)?", fmt_out):
        parts = fmt_out.split(".")
        parts[1] = str(len(subs))
        fmt_out = ".".join(parts)
    title = state["audio"] or ("Kein Signal" if de else "No signal")
    mode = state["mode"]
    if mode.upper() == "AURO-3D" and title.upper() == "PCM":
        mode = "Auro-Matic"
    vol = state["volume"]
    if de and vol == "MUTE":
        vol = "Stumm"
    source = state["source"]
    video = state["video"]
    hdr = state["hdr"]
    if hdr.upper() == "SDR":
        hdr = ""
    preset = state.get("preset", "")
    port = state.get("port", "")
    name = source.casefold()
    ps5 = "ps5" in name or "playstation 5" in name
    shield = "shield" in name
    apple = name == "apple tv"
    sky = name == "sky" or name.startswith("sky ")
    app = {
        "youtube": "YT",
        "netflix": "NF",
        "prime video": "PV",
        "disney+": "DP",
        "jellyfin": "JF",
    }.get(name)
    internal = bool(app)
    video = re.sub(r"^(\d+[KkPpiI])\s*(\d+(?:\.\d+)?)$", r"\1   ·   \2 Hz", video)
    S = 3
    im = Image.new("RGB", (480 * S, 138 * S), "#232529")
    d = ImageDraw.Draw(im)

    def font(size, bold=False):
        return ImageFont.load_default(size=size * S)

    def text(x, y, t, col="#edf1f5", size=14, bold=False, anchor="lm"):
        d.text((x * S, y * S), t, font=font(size, bold), fill=col, anchor=anchor)

    def input_grid(items):
        items = {
            c.strip().upper()
            for c in items
            if c.strip().upper() not in ("", "NONE", "UNKNOWN", "UNAVAILABLE", "-")
        }
        if items & {"SW", "LFE/SW"}:
            items = (items - {"SW", "LFE/SW"}) | {"LFE"}
        cells = []
        for group in (
            "FHL TFL FDL",
            "LFE",
            "CH",
            "EXT",
            "FHR TFR FDR",
            "FWL",
            "FL",
            "C",
            "FR",
            "FWR",
            "SL",
            "SHL TML SDL",
            "TS",
            "SHR TMR SDR",
            "SR",
            "RHL TRL BDL",
            "SBL",
            "SB",
            "SBR",
            "RHR TRR BDR",
        ):
            names = group.split()
            cells.append(
                next(
                    (k for k in names if k in items),
                    names[0] if len(cells) not in (2, 11, 12, 13, 15, 19) else "-",
                )
            )
        for k in sorted(items - set(cells)):
            slot = next((i for i, v in enumerate(cells) if v == "-"), None)
            if slot is None:
                cells.append(k)
            else:
                cells[slot] = k
        return items, cells

    def panel(x, label, fmt, items, c, fg, cells):
        text(
            x + 2,
            12,
            label if de else ("INPUT" if label == "EINGANG" else "OUTPUT"),
            "#d7dce2",
            13,
            True,
        )
        size = 17
        if label == "EINGANG" and "ATMOS" in state["audio"].upper() and fmt != "-":
            fmt += " + Objekte" if de else " + Objects"
            while size > 10 and d.textlength(fmt, font=font(size, True)) > 144 * S:
                size -= 1
        right = x + 222
        if label == "AUSGANG" and preset:
            right = 429
        while size > 7 and d.textlength(fmt, font=font(size, True)) > 136 * S:
            size -= 1
        text(right, 12, fmt, c, size, True, "rm")
        if label == "EINGANG":
            items, grid = input_grid(items)
        else:
            grid = cells.split()
            if not subs:
                grid[1] = "SW"
                grid[3] = "-"
            elif len(subs) == 1:
                grid[3] = "-"
            for extra in sorted(items - set(grid) - {"LFE", "LFE/SW", "SW"}):
                candidates = {
                    "TFL": 0,
                    "TFR": 4,
                    "TML": 11,
                    "TMR": 13,
                    "TRL": 15,
                    "TRR": 19,
                    "SW3": 2,
                    "SW4": 12,
                }
                slot = candidates.get(extra, 2)
                if grid[slot] in items:
                    slot = next(
                        (i for i in [2, 12, 11, 13, 3] if grid[i] not in items),
                        len(grid),
                    )
                if slot == len(grid):
                    grid.append(extra)
                else:
                    grid[slot] = extra
        step = 112 / max(4, (len(grid) + 4) // 5)
        for i, name in enumerate(grid):
            if name == "-" or name in ("SHL", "TS", "SHR") and name not in items:
                continue
            a = (
                name in items
                or name in ("SW", "LFE")
                and bool(items.intersection({"SW", "LFE", "LFE/SW"}))
            )
            xx = x + (i % 5) * 45
            yy = 25 + (i // 5) * step
            d.rounded_rectangle(
                (xx * S, yy * S, (xx + 41) * S, (yy + step - 4) * S),
                radius=5 * S,
                fill=c if a else "#383d44",
                outline=c if a else "#626973",
                width=S,
            )
            face = ImageFont.truetype(
                str(root / "DejaVuSans-Bold.ttf"), (16 if len(name) < 3 else 14) * S
            )
            box = d.textbbox((0, 0), name, font=face)
            while (
                box[2] - box[0] > 38 * S or box[3] - box[1] > (step - 6) * S
            ) and face.size > 9:
                face = face.font_variant(size=face.size - 2)
                box = d.textbbox((0, 0), name, font=face)
            d.text(
                (
                    (xx + 20.5) * S - (box[0] + box[2]) / 2,
                    (yy + (step - 4) / 2) * S - (box[1] + box[3]) / 2,
                ),
                name,
                font=face,
                fill="#101419" if a else "#d3d9e0",
            )

    panel(10, "EINGANG", fmt_in, inp, "#ffe15a", "#202020", "")
    panel(
        250,
        "AUSGANG",
        fmt_out,
        out,
        "#70b32b",
        "#101b06",
        "FHL SW1 - SW2 FHR FWL FL C FR FWR SL SHL TS SHR SR RHL SBL SB SBR RHR",
    )
    d.line((239 * S, 5 * S, 239 * S, 132 * S), fill="#64676c", width=S)
    if preset:
        cx, cy = 462 * S, 12 * S
        d.line((441 * S, cy - 7 * S, 441 * S, cy + 7 * S), fill="#d7dce2", width=4)
        radius = round(9.3 * S)
        d.ellipse(
            (cx - radius, cy - radius, cx + radius, cy + radius),
            fill="#30353c",
            outline="#d7dce2",
            width=3,
        )
        face = font(13, True)
        l, t, r, b = d.textbbox((0, 0), preset, font=face)
        d.text(
            (cx - (l + r) / 2, cy - (t + b) / 2),
            preset,
            font=face,
            fill="#f0f3f5",
            stroke_width=1,
        )
    im = im.resize((960, 276), Image.Resampling.LANCZOS)
    # Render entire notification as a small graphic on a transparent canvas.
    card = Image.new("RGBA", (960, 410), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, 959, 409), radius=18, fill="#232529")
    tx = 20
    if "ATMOS" in title.upper():
        try:
            atm = Image.open(logos / "atmos.png").convert("RGBA")
            atm.thumbnail((260, 37), Image.Resampling.LANCZOS)
            cd.rounded_rectangle((20, 5, 316, 59), radius=26, fill="#f2f3f5")
            card.alpha_composite(atm, (168 - atm.width // 2, 32 - atm.height // 2))
            tx = 334
            title = " / ".join(
                v for v in title.split(" / ") if "ATMOS" not in v.upper()
            )
        except OSError:
            pass
    if vol:
        cd.text(
            (479, 32),
            vol,
            font=font(12, True),
            fill="#f0f3f5",
            anchor="mm",
            stroke_width=1,
        )
        room = int(440 - cd.textlength(vol, font=font(12, True)) / 2)
    else:
        room = 400
    if mode:
        if "ATMOS" in mode.upper() and tx == 334:
            cd.rounded_rectangle((644, 5, 940, 59), radius=26, fill="#f2f3f5")
            card.alpha_composite(atm, (792 - atm.width // 2, 32 - atm.height // 2))
        else:
            ms = 12
            if mode.upper() in ("AURO-MATIC", "AURO-3D"):
                try:
                    au = Image.open(logos / "auro.png").convert("RGBA")
                    au.thumbnail(
                        (
                            max(
                                1,
                                int(
                                    room - 18 - cd.textlength(mode, font=font(ms, True))
                                ),
                            ),
                            48,
                        ),
                        Image.Resampling.LANCZOS,
                    )
                    ax = round(
                        922 - cd.textlength(mode, font=font(ms, True)) - au.width
                    )
                    card.alpha_composite(au, (ax, 31 - au.height // 2))
                except OSError:
                    pass
            while ms > 5 and cd.textlength(mode, font=font(ms, True)) > room:
                ms -= 1
            cd.text((940, 30), mode, font=font(ms, True), fill="#f0f3f5", anchor="rm")
    size = 12
    while size > 5 and cd.textlength(title, font=font(size, True)) > room:
        size -= 1
    cd.text((tx, 30), title, font=font(size, True), fill="#f0f3f5", anchor="lm")
    card.alpha_composite(im.convert("RGBA"), (0, 68))
    cd.line((20, 346, 940, 346), fill="#64676c", width=2)

    def ui_font(px):
        return ImageFont.load_default(size=px)

    label_x = 20
    if sky:
        try:
            mark = Image.open(logos / "sky.png").convert("RGBA")
            mark = mark.crop(mark.getbbox())
            mark.thumbnail((86, 50), Image.Resampling.LANCZOS)
            card.alpha_composite(mark, (20, 378 - mark.height // 2))
            label_x = 34 + mark.width
        except OSError:
            pass
    if shield or ps5:
        try:
            mark = Image.open(
                logos / "ps5.png" if ps5 else logos / "shield.png"
            ).convert("RGBA")
            mark = mark.crop(mark.getbbox())
            mark.thumbnail((70, 46), Image.Resampling.LANCZOS)
            card.alpha_composite(mark, (20, 378 - mark.height // 2))
            label_x = 34 + mark.width
        except OSError:
            pass
    if apple:
        try:
            mark = Image.open(logos / "appletv.png").convert("RGBA")
            mark.thumbnail((98, 49), Image.Resampling.LANCZOS)
            card.alpha_composite(mark, (20, 378 - mark.height // 2))
            label_x = 38 + mark.width
        except OSError:
            pass
    if (apple or sky) and label_x > 20:
        source = ""
    if internal and app:
        source = {
            "YT": "YouTube",
            "NF": "Netflix",
            "PV": "Prime Video",
            "DP": "Disney+",
            "AT": "Apple TV",
            "JF": "Jellyfin",
        }.get(app, "TCL App")
        if app == "YT":
            cd.rounded_rectangle((20, 356, 84, 400), 11, fill="#ff0033")
            cd.polygon([(46, 366), (46, 390), (66, 378)], fill="white")
            label_x = 100
        elif app == "AT":
            try:
                mark = Image.open(logos / "appletv.png").convert("RGBA")
                mark.thumbnail((87, 46), Image.Resampling.LANCZOS)
                card.alpha_composite(mark, (20, 378 - mark.height // 2))
                label_x = 36 + mark.width
            except OSError:
                pass
        elif app in ("NF", "PV", "DP", "JF"):
            cd.rounded_rectangle(
                (20, 353, 70, 403),
                10,
                fill={"NF": "black", "PV": "#087acc", "DP": "#00616d", "JF": "#101426"}[
                    app
                ],
            )
            if app == "NF":
                for x in (33, 49):
                    cd.rectangle((x, 360, x + 8, 396), fill="#b20710")
                cd.polygon([(33, 360), (42, 360), (57, 396), (48, 396)], fill="#ff1225")
            elif app == "JF":
                for y, w, c in [
                    (358, 21, "#a983ed"),
                    (368, 13, "#101426"),
                    (376, 6, "#49bcef"),
                ]:
                    cd.polygon(
                        [
                            (45, y),
                            (45 - w, y + int(w * 1.65)),
                            (45 + w, y + int(w * 1.65)),
                        ],
                        fill=c,
                    )
            elif app == "PV":
                cd.text((44, 372), "prime", font=ui_font(14), anchor="mm", fill="white")
                cd.arc((27, 370, 61, 392), 20, 150, fill="white", width=3)
                cd.polygon([(54, 383), (63, 382), (60, 391)], fill="white")
            else:
                cd.arc((25, 361, 65, 397), 194, 342, fill="#98ffff", width=2)
                cd.text((45, 382), "D+", font=ui_font(23), anchor="mm", fill="white")
            label_x = 86
    if source:
        face = ui_font(32)
        while cd.textlength(source, font=face) > 310 and face.size > 18:
            face = ui_font(face.size - 2)
        while cd.textlength(source, font=face) > 310:
            source = source[:-1]
        cd.text(
            (label_x, 378),
            source,
            font=face,
            fill="#f1f3f6",
            anchor="lm",
            stroke_width=1,
        )
        label_x += round(cd.textlength(source, font=face)) + 20
    if port:
        cd.rounded_rectangle(
            (label_x, 355, label_x + 137, 401),
            radius=15,
            fill="#363c45",
            outline="#8894a5",
            width=2,
        )
        cd.text(
            (label_x + 69, 377),
            port,
            font=ui_font(28),
            fill="#eef2f8",
            anchor="mm",
            stroke_width=1,
        )
    right = 940

    if hdr == "HDR10+":
        try:
            hp = Image.open(logos / "hdrplus.png").convert("RGBA")
            hp = hp.crop(hp.getbbox())
            hp.thumbnail((155, 42), Image.Resampling.LANCZOS)
            card.alpha_composite(hp, (right - hp.width, 378 - hp.height // 2))
            right -= hp.width + 18
            hdr = ""
        except OSError:
            pass
    if hdr == "Dolby Vision":
        try:
            logo = Image.open(logos / "dolby_vision.png").convert("RGBA")
            logo.thumbnail((230, 34), Image.Resampling.LANCZOS)
            cd.rounded_rectangle(
                (right - 270, 353, right, 403), radius=25, fill="#f2f3f5"
            )
            card.alpha_composite(
                logo, (right - 135 - logo.width // 2, 378 - logo.height // 2)
            )
            right -= 283
            hdr = ""
        except OSError:
            pass
    if hdr:
        video = " · ".join(filter(None, [video, hdr]))
    values = [v.strip() for v in video.split("·") if v.strip()][:4]
    if port:
        label_x += 152
    space = (right - label_x) // max(1, len(values)) - 13
    for value in reversed(values):
        value = value.strip()
        face = ui_font(36)
        while cd.textlength(value, font=face) > min(290, space - 24) and face.size > 14:
            face = ui_font(face.size - 2)
        if space < 40:
            break
        while cd.textlength(value, font=face) > space - 10:
            value = value[:-1]
        pill_width = min(space, max(90, round(cd.textlength(value, font=face)) + 38))
        cd.rounded_rectangle(
            (right - pill_width, 353, right, 403), radius=25, fill="#f2f3f5"
        )
        cd.text(
            (right - pill_width / 2, 377),
            value,
            font=face,
            anchor="mm",
            fill="#15161a",
            stroke_width=1,
        )
        right -= pill_width + 13
    card = card.resize((width, round(width * 410 / 960)), Image.Resampling.LANCZOS)
    stream = BytesIO()
    card.save(stream, format="PNG")
    return stream.getvalue()
