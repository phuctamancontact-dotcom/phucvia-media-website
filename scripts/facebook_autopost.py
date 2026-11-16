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
    "0,15 20 * * 1,3,5,6,0": "khampha",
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


def build_ai_prompt(channel: str, video: dict) -> str:
    """Give Gemini a separate, source-grounded Facebook editorial brief per channel."""
    title = re.sub(r"\s+", " ", (video.get("title") or "")).strip()
    description = (video.get("description") or "").strip()[:7000]
    if not title:
        raise RuntimeError("YouTube video has no title; cannot write a Facebook post.")
    if channel == "khampha":
        voice = (
            "PHUCVIA MEDIA – KHÁM PHÁ. Giọng phim tài liệu khoa học, lịch sử, "
            "con người và thiên nhiên: gợi tò mò, khách quan, dễ hiểu. "
            "Mở bài bằng một câu hỏi hoặc nghịch lý bám sát chủ đề, không dùng "
            "câu mở đầu rập khuôn. Tập trung vào điều người xem có thể khám phá."
        )
        tags = "#PHUCVIAMEDIA #KhamPha"
    else:
        voice = (
            "PHUCVIA MEDIA – QUÂN SỰ. Giọng phim tài liệu lịch sử quân sự: "
            "sắc sảo, nghiêm túc, có bối cảnh và góc nhìn phân tích. "
            "Mở đầu bằng một câu hỏi lịch sử hay mâu thuẫn đáng tìm hiểu, "
            "không giật tít khẳng định quá mức, không tôn vinh bạo lực hay cực đoan."
        )
        tags = "#PHUCVIAMEDIA #QuanSu #LichSuQuanSu"
    return f"""Bạn là biên tập viên nội dung Facebook cho kênh {voice}

VIỆC CẦN LÀM:
Viết MỘT bài đăng Facebook HOÀN CHỈNH riêng cho video mới dưới đây.
Đây là bài đăng giới thiệu video, không phải bản sao mô tả YouTube.
Chỉ dùng dữ kiện được cung cấp; không tự bịa con số, ngày tháng, tên người,
tuyên bố nghiên cứu, nguồn tin hay thông tin chưa được kiểm chứng.
Nếu tư liệu đầu vào ngắn, dùng câu hỏi mở và mô tả phạm vi tìm hiểu,
không thêm dữ kiện cụ thể để kéo dài bài.

TIÊU ĐỀ VIDEO:
{title}

MÔ TẢ VIDEO DO CHÍNH KÊNH CÔNG KHAI:
{description if description else "(Chưa có mô tả video.)"}

YÊU CẦU BIÊN TẬP:
- Viết tiếng Việt tự nhiên, nguyên bản, giàu nhịp điệu và gây tò mò ngay 1–2 câu đầu.
- Khoảng 110–170 từ, 3–5 đoạn ngắn cách nhau bằng dòng trống.
- Bám sát nội dung RIÊNG của video này; không dùng lời dẫn sáo rỗng,
  không lặp "Bạn có biết" trong mọi bài và không nhồi từ khóa.
- Giới thiệu vì sao video đáng xem nhưng không kể hết câu trả lời.
- Kết bằng lời mời xem video đầy đủ trên YouTube và 1 câu hỏi bình luận
  liên quan đúng chủ đề, không ép buộc tương tác.
- Thêm đúng các hashtag sau ở cuối bài: {tags}
- Không thêm bất kỳ URL nào (Facebook sẽ tự đính kèm link video).
- Không dùng Markdown, dấu sao, tiêu đề kiểu "Bài viết:", dấu nháy bao toàn bài
  hoặc thông tin không có trong nguồn.
- Chỉ xuất ra nội dung bài đăng sẵn sàng đăng, không nhận xét hay giải thích.
"""


def write_facebook_post_with_gemini(channel: str, video: dict, api_key: str) -> str:
    """No API key or AI failure means no Facebook post. Never silently fall back to boilerplate."""
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY secret; refusing to publish a template post.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    allowed = {"gemini-2.5-flash", "gemini-2.5-flash-lite"}
    if model not in allowed:
        raise RuntimeError("GEMINI_MODEL must be gemini-2.5-flash or gemini-2.5-flash-lite.")
    payload = {
        "contents": [{"role": "user", "parts": [{"text": build_ai_prompt(channel, video)}]}],
        "generationConfig": {
            "temperature": 0.65,
            "maxOutputTokens": 1800,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    req = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=65) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("Gemini free-tier rate limit (429); no Facebook post was made.") from exc
        raise RuntimeError(f"Gemini API HTTP {exc.code}; no Facebook post was made.") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError("Gemini API was unreachable; no Facebook post was made.") from exc
    candidates = result.get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts", []) if candidates else []
    message = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    message = message.strip(chr(96) + '"“”\n ').replace("**", "")
    message = re.sub(r"(?m)^\s*Bài đăng Facebook\s*:\s*", "", message, count=1, flags=re.I).strip()
    if len(message) < 280 or len(message) > 2500:
        raise RuntimeError("Gemini returned empty/too short/too long content; post withheld.")
    if re.search(r"https?://|www\.", message, flags=re.I):
        raise RuntimeError("Gemini unexpectedly included a URL; post withheld for review.")
    required = ("#PHUCVIAMEDIA", "#KhamPha") if channel == "khampha" else (
        "#PHUCVIAMEDIA", "#QuanSu", "#LichSuQuanSu")
    if not all(tag.lower() in message.lower() for tag in required):
        raise RuntimeError("Gemini omitted channel hashtags; post withheld for review.")
    return message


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


def run_channel(channel: str, state: dict, mode: str, now: datetime, page_id: str, token: str, gemini_key: str) -> bool:
    cfg = read_json(CHANNEL_CONFIG, {})
    info = cfg.get("channels", {}).get(channel, {})
    channel_id = info.get("channelId", "")
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", channel_id):
        raise RuntimeError(f"Invalid YouTube channel ID for {channel}.")
    entries = fetch_entries(channel_id, expected_key=channel)
    if mode == "preview":
        if not entries:
            raise RuntimeError(f"No public video available for AI preview on {channel}.")
        message = write_facebook_post_with_gemini(channel, entries[0], gemini_key)
        print(f"\n===== FACEBOOK AI PREVIEW: {channel} =====\n{message}\n===== END PREVIEW =====\n")
        return False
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
        message = write_facebook_post_with_gemini(channel, item, gemini_key)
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
    parser.add_argument("--mode", choices=["bootstrap", "dry_run", "preview", "publish"], default="publish")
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
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    changed = False
    for channel in selected:
        changed = run_channel(channel, state, args.mode, now, page_id, token, gemini_key) or changed
    if changed and args.mode != "dry_run":
        save_state(state)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
