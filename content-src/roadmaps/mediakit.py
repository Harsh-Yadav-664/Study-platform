"""Shared helpers for roadmap diagrams and videos (every track's media.py uses these).

Diagrams are our own: boxes on a small grid, joined by arrows. The site draws them as SVG.
Videos are embedded with YouTube's own player (privacy-enhanced mode), never downloaded or re-hosted.
Add `start` / `end` (seconds) only after watching the part you mean, so the clip is exactly that part.

    box(id, label, col, row, sub=None, tone="plain")      tone: plain | name | object | accent | muted
    arrow(a, b, label=None, dashed=False)
    diagram(title, caption, boxes, arrows)
    video(youtube_id, title, by, why, start=None, end=None)
"""

from __future__ import annotations

def box(id: str, label: str, col: int, row: int, sub: str | None = None, tone: str = "plain") -> dict:
    return {"id": id, "label": label, "sub": sub, "col": col, "row": row, "tone": tone}


def arrow(a: str, b: str, label: str | None = None, dashed: bool = False) -> dict:
    return {"from": a, "to": b, "label": label, "dashed": dashed}


def diagram(title: str, caption: str, boxes: list[dict], arrows: list[dict]) -> dict:
    return {"kind": "diagram", "title": title, "caption": caption, "boxes": boxes, "arrows": arrows}


def video(youtube_id: str, title: str, by: str, why: str, start: int | None = None, end: int | None = None,
          lang: str = "en") -> dict:
    """lang is the language the video is spoken in: "en" or "hi" (Hindi videos are listed first in Hindi mode)."""
    return {"kind": "video", "youtube": youtube_id, "title": title, "by": by, "why": why, "start": start, "end": end,
            "lang": lang}


TONES = {"plain", "name", "object", "accent", "muted"}


def validate(media: dict[str, list[dict]], topic_ids: set[str], errors: list[str]) -> None:
    for tid, items in media.items():
        if tid not in topic_ids:
            errors.append(f"media: unknown topic {tid}")
        for m in items:
            where = f"media[{tid}] {m.get('title')!r}"
            if m["kind"] == "video":
                if len(m["youtube"]) != 11:
                    errors.append(f"{where}: YouTube id must be 11 characters")
                if m.get("lang", "en") not in ("en", "hi"):
                    errors.append(f"{where}: lang must be en or hi")
                s, e = m["start"], m["end"]
                if s is not None and s < 0 or e is not None and (e <= (s or 0)):
                    errors.append(f"{where}: clip end must come after start")
            else:
                ids = [b["id"] for b in m["boxes"]]
                if len(ids) != len(set(ids)):
                    errors.append(f"{where}: duplicate box id")
                cells = [(b["col"], b["row"]) for b in m["boxes"]]
                if len(cells) != len(set(cells)):
                    errors.append(f"{where}: two boxes in one cell")
                for b in m["boxes"]:
                    if b["tone"] not in TONES:
                        errors.append(f"{where}: unknown tone {b['tone']}")
                    if not (0 <= b["col"] <= 4 and 0 <= b["row"] <= 4):
                        errors.append(f"{where}: box {b['id']} outside the 5x5 grid")
                    if len(b["label"]) > 24 or (b["sub"] and len(b["sub"]) > 26):
                        errors.append(f"{where}: box {b['id']} text too long")
                for a in m["arrows"]:
                    if a["from"] not in ids or a["to"] not in ids:
                        errors.append(f"{where}: arrow {a['from']} -> {a['to']} names a missing box")
