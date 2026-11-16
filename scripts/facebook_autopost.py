#!/usr/bin/env python3
"""Publish newly public PHUCVIA YouTube videos to one Facebook Page.

Zero paid AI calls: copy is derived from the public YouTube title/description.
Initial run only records a baseline of existing RSS videos (no old reposts).
Requires Facebook Page ID and Page Access Token through GitHub Actions secrets.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from sync_youtube import fetch_entries

ROOT = Path(__file__).resolve().parent.parent
CHANNEL_CONFIG = ROOT / "public" / "data" / "videos.json"
STATE_FILE = ROOT / "facebook_post_state.json"
DELAY_MINUTES = {"khampha": 30, "quansu": 60}
MAX_VIDEO_AGE = timedelta(days=4)
GRAPH_VERSION = "v27.0"

SCHEDULE_CHANNELS = {
    "45,0 19 * * 1,3,5,6,0": "khampha",
    "45 19 * * 1,3,5,6,0": "khampha",
    "0,15,30 20 * * 1,3,5,6,0": "khampha",
    "0,15,30 12 * * 6,0": "khampha",
    "0 13 * * 6,0": "khampha",
    "0,15,30 21 * * 2,4,6,0": "quansu",
    "0,15 13 * * 0": "quansu",
}


def read_json(path: Path, fallback: dict) -> dict:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_utc(iso_date: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else None
    except (ValueError, AttributeError):
        return None


def make_message(channel: str, video: dict) -> str:
    title = re.sub(r"\s+", " ", video.get("title", "")).strip()[:230]
    desc_lines = video.get("description", "").splitlines()
    desc = ""
    for line in desc_lines:
        line = re.sub(r"\s+", " ", line).strip()
        if line and not line.startswith(("http", "#", "▶", "👉")):
            desc = line[:240]
            break
    if channel == "khampha":
        heading = "🔎 PHUCVIA MEDIA – KHÁM PHÁ | VIDEO MỚI"
        hashtags = "#PHUCVIAMEDIA #KhamPha"
    else:
        heading = "🎬 PHUCVIA MEDIA – QUÂN SỰ | HỒ SƠ MỚI"
        hashtags = "#PHUCVIAMEDIA #QuanSu #LichSuQuanSu"
    caption = f"{heading}\n\n{title}"
    if desc and desc != title:
        caption += f"\n\n{desc}"
    return caption + f"\n\nMời bạn xem video đầy đủ trên YouTube.\n\n{hashtags}"


def publish_to_facebook(page_id: str, token: str, video: dict, message: str) -> str:
    data = urlencode({
        "access_token": token,
        "message": message,
        "link": "https://www.youtube.com/watch?v=" + video["id"],
    }).encode("utf-8")
    req = Request(
        f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/feed",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        # Never log the access token, request headers or sensitive response URLs.
        raise RuntimeError(f"Facebook API returned HTTP {exc.code}. Check Page access token and permissions.") from exc
    except URLError as exc:
        raise RuntimeError("Unable to reach Facebook Graph API.") from exc
    fb_id = result.get("id")
    if not fb_id:
        raise RuntimeError("Facebook response did not contain a post ID.")
    return fb_id


def run_channel(channel: str, state: dict, mode: str, now: datetime, page_id: str, token: str) -> bool:
    cfg = read_json(CHANNEL_CONFIG, {})
    info = cfg.get("channels", {}).get(channel, {})
    channel_id = info.get("channelId", "")
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", channel_id):
        raise RuntimeError(f"Invalid YouTube channel ID for {channel}.")
    entries = fetch_entries(channel_id, expected_key=channel)
    c_state = state.setdefault("channels", {}).setdefault(channel, {"initialized": False, "videos": {}})
    old = c_state.setdefault("videos", {})

    if mode == "bootstrap" or not c_state.get("initialized"):
        for item in entries:
            old.setdefault(item["id"], {"status": "baseline", "first_seen": now.isoformat()})
        c_state["initialized"] = True
        print(f"[{channel}] Baseline recorded: {len(entries)} current feed items. No Facebook post.")
        return True

    changed = False
    for item in reversed(entries):
        video_id = item["id"]
        if video_id in old:
            continue
        pub_time = parse_utc(item.get("published", ""))
        if not pub_time:
            print(f"[{channel}] No reliable publication timestamp for {video_id}; skipped.")
            continue
        age = now - pub_time
        if age < timedelta(minutes=DELAY_MINUTES[channel]):
            print(f"[{channel}] {video_id} is not old enough to post yet.")
            continue
        if age > MAX_VIDEO_AGE:
            old[video_id] = {"status": "ignored_old", "published": pub_time.isoformat()}
            changed = True
            continue
        message = make_message(channel, item)
        if mode == "dry_run":
            print(f"[{channel}] DRY RUN candidate: {video_id}; title: {item['title']}")
            continue
        if not page_id or not token:
            raise RuntimeError("Missing FACEBOOK_PAGE_ID or FACEBOOK_PAGE_ACCESS_TOKEN in GitHub Actions secrets.")
        post_id = publish_to_facebook(page_id, token, item, message)
        old[video_id] = {
            "status": "posted", "facebook_post_id": post_id,
            "posted_at": now.isoformat(), "published": pub_time.isoformat(),
        }
        # Persist immediately after a successful POST so the next run can deduplicate.
        save_state(state)
        changed = True
        print(f"[{channel}] Published {video_id} successfully; Facebook ID: {post_id}")
    return changed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["bootstrap", "dry_run", "publish"], default="publish")
    parser.add_argument("--channel", choices=["khampha", "quansu", "both", "auto"], default="auto")
    args = parser.parse_args()
    if args.channel == "auto":
        schedule = os.getenv("GITHUB_EVENT_SCHEDULE", "")
        chosen = SCHEDULE_CHANNELS.get(schedule)
        if not chosen:
            raise RuntimeError(f"Unknown schedule {schedule!r}; refusing to post to the wrong channel.")
        selected = [chosen]
    else:
        selected = ["khampha", "quansu"] if args.channel == "both" else [args.channel]
    state = read_json(STATE_FILE, {"channels": {}})
    now = datetime.now(timezone.utc)
    page_id = os.getenv("FACEBOOK_PAGE_ID", "")
    token = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "")
    changed = False
    for channel in selected:
        changed = run_channel(channel, state, args.mode, now, page_id, token) or changed
    if changed and args.mode != "dry_run":
        save_state(state)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
