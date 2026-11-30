#!/usr/bin/env python3
"""Sync public videos from each PHUCVIA YouTube channel's official Atom feed.

Only a verified UC... channel ID is accepted. YouTube's public video feed is the
source of truth; no private/unlisted videos are fabricated. Generate small video
landing pages directly from YouTube metadata, not a claim of researched articles.
No API key and no external Python package are required.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from html import escape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from time import sleep
import argparse
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

ATOM = '{http://www.w3.org/2005/Atom}'
YT = '{http://www.youtube.com/xml/schemas/2015}'
MEDIA = '{http://search.yahoo.com/mrss/}'
CHANNELS = ('khampha', 'quansu')
WEB_DELAY_HOURS = 1  # 30/11: RSS chỉ có video đã công khai, chờ 1 giờ là đủ
CURATED_ARTICLES = {
    '97FRYQcBO0g': 'truoc-iphone-palm-handspring-lich-su-smartphone',
    '3AffzPdZisI': 'nikola-tesla-dong-dien-xoay-chieu-va-huyen-thoai',
}
SITE_ORIGIN = 'https://phucviamedia.pages.dev'
UA = 'PHUCVIA-MEDIA-website-sync/1.0'
RSS_RETRY_DELAYS = (2, 5, 10)  # Seconds between the 4 total attempts.
RSS_RETRY_HTTP_CODES = {404, 408, 425, 429, 500, 502, 503, 504}


def fetch_entries(channel_id: str, expected_key: str | None = None) -> list[dict]:
    feed_url = 'https://www.youtube.com/feeds/videos.xml?channel_id=' + channel_id
    req = Request(feed_url, headers={'User-Agent': UA, 'Accept': 'application/atom+xml,application/xml'})
    # YouTube RSS occasionally returns HTTP 404 to a valid feed and succeeds later.
    # Retry short-lived HTTP/network failures, but never treat a failed fetch as an
    # empty successful feed (which could remove previously synchronized videos).
    for attempt in range(1, len(RSS_RETRY_DELAYS) + 2):
        try:
            with urlopen(req, timeout=22) as resp:
                contents = resp.read(1_000_000)
            break
        except HTTPError as exc:
            if exc.code not in RSS_RETRY_HTTP_CODES or attempt > len(RSS_RETRY_DELAYS):
                raise
            reason = f'HTTP {exc.code}'
        except (URLError, TimeoutError) as exc:
            if attempt > len(RSS_RETRY_DELAYS):
                raise
            reason = str(exc)
        delay = RSS_RETRY_DELAYS[attempt - 1]
        print(f'[{expected_key or "channel"}] RSS lỗi ({reason}), lần {attempt}; thử lại sau {delay}s.', flush=True)
        sleep(delay)
    root = ET.fromstring(contents)
    feed_id = root.findtext(ATOM + 'channelId') or root.findtext(YT + 'channelId')
    # YouTube Atom sometimes reports channelId without the UC prefix.
    if feed_id and feed_id not in (channel_id, channel_id[2:]):
        raise ValueError(f'Channel ID mismatch: expected {channel_id}, got {feed_id}')
    author = (root.findtext(ATOM + 'author/' + ATOM + 'name') or '').strip()
    normalized = ''.join(c for c in unicodedata.normalize('NFKD', author.lower())
                         if not unicodedata.combining(c))
    expected_word = {'khampha': 'kham', 'quansu': 'quan'}.get(expected_key)
    if expected_word and expected_word not in normalized:
        raise ValueError(f'Channel mismatch for {expected_key}: feed is {author!r}; stop to avoid wrong section.')
    print(f'[{expected_key or "channel"}] Tên kênh RSS: {author or "(không có tên)"}')
    entries = []
    for node in root.findall(ATOM + 'entry'):
        vid = node.findtext(YT + 'videoId') or ''
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
            continue
        title = (node.findtext(ATOM + 'title') or 'PHUCVIA MEDIA').strip()
        published = (node.findtext(ATOM + 'published') or '').strip()
        desc = (node.findtext('.//' + MEDIA + 'description') or '').strip()
        entries.append({'id':vid, 'title':title, 'published':published,
                        'description':desc})
    return entries


def video_page(video: dict, channel_name: str) -> str:
    vid = video['id']
    title = video['title']
    description = video.get('description', '')
    # Use only published channel metadata. No rewritten or invented facts.
    summary = re.sub(r'\s+', ' ', description).strip()
    if not summary:
        summary = f'Xem video {title} từ kênh {channel_name}.'
    summary = summary[:155].rstrip()
    paras = [escape(p.strip()) for p in re.split(r'\n\s*\n', description[:3200]) if p.strip()][:10]
    if not paras:
        paras = [escape(summary)]
    paras_html = '\n'.join('<p>' + p.replace('\n','<br>') + '</p>' for p in paras)
    article_slug = CURATED_ARTICLES.get(vid, 'video-' + vid)
    article_label = 'Đọc bài phân tích' if vid in CURATED_ARTICLES else 'Đọc bài giới thiệu video'
    canonical = f'{SITE_ORIGIN}/video/{vid}/'
    embed = f'https://www.youtube-nocookie.com/embed/{vid}'
    youtube = f'https://www.youtube.com/watch?v={vid}'
    thumb = f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'
    schema = {'@context':'https://schema.org','@type':'VideoObject',
              'name':title, 'description':summary, 'thumbnailUrl':[thumb],
              'embedUrl':embed, 'url':youtube}
    if video.get('published'): schema['uploadDate']=video['published']
    return f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | PHUCVIA MEDIA</title>
<meta name="description" content="{escape(summary, quote=True)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="video.other"><meta property="og:title" content="{escape(title,quote=True)}">
<meta property="og:description" content="{escape(summary,quote=True)}"><meta property="og:image" content="{thumb}">
<link rel="stylesheet" href="../../assets/style.css"><link rel="icon" href="../../assets/logo-pv.png">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')}</script>
<style>main.phucvia-video{{max-width:850px;margin:4rem auto;padding:0 1.3rem}}.phucvia-video iframe{{width:100%;aspect-ratio:16/9;border:0;border-radius:16px}}.phucvia-video .description{{padding:1.5rem 0;white-space:normal;line-height:1.8}}.phucvia-video a.return{{color:#f6c889}}</style>
</head><body>
<main class="phucvia-video"><p><a class="return" href="../../">← PHUCVIA MEDIA – Trang chủ</a></p>
<p class="kicker">{escape(channel_name)}</p><h1>{escape(title)}</h1>
<p><a class="return" href="../../bai-viet/{article_slug}/">📖 {article_label} →</a></p>
<iframe loading="lazy" title="{escape(title,quote=True)}" src="{embed}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
<p><a class="return" href="{youtube}" target="_blank" rel="noopener noreferrer">▶ Xem trên YouTube</a></p>
<section class="description"><h2>Giới thiệu video</h2>{paras_html}</section>
<p class="smallprint">Thông tin giới thiệu được lấy từ mô tả video YouTube công khai của kênh. Đây là trang video tự đồng bộ, không phải bài nghiên cứu lịch sử đã được biên tập độc lập.</p>
</main></body></html>'''


def linked_text(raw: str) -> str:
    """Escape untrusted YouTube text and make source URLs clickable."""
    pattern = r'https?://[^\s<>"\x27]+'
    parts = []
    previous = 0
    for match in re.finditer(pattern, raw):
        parts.append(escape(raw[previous:match.start()]))
        original = match.group(0)
        url = original.rstrip('.,;')
        trailing = original[len(url):]
        parts.append(
            '<a href="' + escape(url, quote=True) +
            '" target="_blank" rel="noopener noreferrer">' +
            escape(url) + '</a>' + escape(trailing)
        )
        previous = match.end()
    parts.append(escape(raw[previous:]))
    return ''.join(parts).replace('\n', '<br>')


def description_to_html(description: str) -> str:
    """Publish the whole available description with sections and preserved credits."""
    blocks = re.split(r'\n[ \t]*\n+', description.strip())
    html = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if len(lines) == 1 and len(lines[0]) <= 110 and lines[0].isupper() and not lines[0].startswith('#'):
            html.append('<h2>' + linked_text(lines[0]) + '</h2>')
            continue
        if all(line.startswith(('🔹', '•', '- ')) for line in lines):
            html.append('<ul>' + ''.join(
                '<li>' + linked_text(re.sub(r'^(?:🔹|•|-)\s*', '', line)) + '</li>'
                for line in lines) + '</ul>')
            continue
        html.append('<p>' + linked_text(block.strip()) + '</p>')
    return '\n'.join(html)


def intro_article_page(video: dict, channel_name: str) -> str:
    """Full metadata-based video post; never claim it is independently researched."""
    vid = video['id']
    title = video['title']
    desc = (video.get('description') or '').strip()
    summary = re.sub(r'\s+', ' ', desc).strip()[:160].rstrip()
    if not summary:
        summary = f'Xem phim tài liệu {title} của {channel_name} trên PHUCVIA MEDIA.'
    content = description_to_html(desc) if desc else '<p>Video hiện chưa có mô tả công khai.</p>'
    canonical = f'{SITE_ORIGIN}/bai-viet/video-{vid}/'
    thumb = f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'
    watch = f'https://www.youtube.com/watch?v={vid}'
    embed = f'https://www.youtube-nocookie.com/embed/{vid}'
    published = video.get('published') or ''
    display_date = published[:10] if published else 'Chưa có ngày công khai trong nguồn cấp'
    published_meta = (f'<meta property="article:published_time" content="{escape(published, quote=True)}">'
                      if published else '')
    article_schema = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type':'Article',
             'headline': title,
             'description': summary,
             'image': thumb,
             'mainEntityOfPage': canonical,
             'author': {'@type':'Organization','name':'PHUCVIA MEDIA'},
             'publisher': {'@type':'Organization','name':'PHUCVIA MEDIA',
                           'url':SITE_ORIGIN},
             **({'datePublished':published} if published else {})},
            {'@type':'VideoObject',
             'name':title, 'description':summary,
             'thumbnailUrl':thumb, 'embedUrl':embed,
             'url':watch,
             **({'uploadDate':published} if published else {})}
        ]
    }
    structured = json.dumps(article_schema,ensure_ascii=False).replace('<','\\u003c')
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow">
<title>{escape(title)} | PHUCVIA MEDIA</title>
<meta name="description" content="{escape(summary,quote=True)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="PHUCVIA MEDIA">
<meta property="og:title" content="{escape(title,quote=True)}">
<meta property="og:description" content="{escape(summary,quote=True)}">
<meta property="og:image" content="{thumb}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="../../assets/logo-pv.png">
<link rel="stylesheet" href="../../assets/style.css">
{published_meta}
<script type="application/ld+json">{structured}</script>
</head><body>
<header class="navshell"><div class="container nav">
<a class="brand" href="../../"><img src="../../assets/logo-pv.png" alt="PV">
<span>PHUCVIA <b>MEDIA</b></span></a>
<nav class="navlinks">
<a href="../../#kenh">Hai kênh</a><a href="../../#video">Video</a>
<a href="../../#bai-viet">Bài viết</a></nav></div></header>
<main class="articleWrap"><article>
<div class="articlehero">
<div class="kicker">{escape(channel_name)} · Bài đăng video tự động</div>
<h1>{escape(title)}</h1>
<p class="articlelead">{escape(summary)}</p>
<p class="smallprint">Ngày công khai trên YouTube: {escape(display_date)} ·
Dữ liệu được đồng bộ từ kênh YouTube chính thức</p>
</div>
<img class="articlecover" src="{thumb}" alt="Thumbnail {escape(title, quote=True)}" loading="lazy">
<div class="prose">
<h2>Xem phim tài liệu</h2>
<iframe title="{escape(title, quote=True)}" loading="lazy"
style="width:100%;aspect-ratio:16/9;border:0;border-radius:12px"
src="{embed}" referrerpolicy="strict-origin-when-cross-origin"
allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
allowfullscreen></iframe>
<p><a href="{watch}" target="_blank" rel="noopener noreferrer">▶ Xem video trên YouTube</a>
 · <a href="../../video/{vid}/">Trang thông tin video</a></p>
<h2>Mô tả và thông tin do kênh công bố</h2>
{content}
</div>
<div class="endbar">
<strong>Nguồn và phương pháp cập nhật</strong>
<p>Toàn bộ nội dung mục mô tả phía trên lấy từ mô tả công khai trên kênh YouTube {escape(channel_name)}:
<a href="{watch}" target="_blank" rel="noopener noreferrer">xem nguồn gốc</a>.
Nếu kênh cung cấp danh mục tư liệu, nguồn hình ảnh hoặc giấy phép trong mô tả,
chúng được giữ lại ở trên. Đây là bài đăng video tự động; dữ kiện chưa được đối chiếu độc lập.</p>
<div class="actions"><a class="btn secondary" href="../../#bai-viet">← Thư viện bài viết</a></div>
</div></article></main></body></html>'''


def update_sitemap(site: Path, vids: list[dict]) -> None:
    # Keep articles already included in the original sitemap.
    locs = [SITE_ORIGIN + '/']
    for page in sorted((site / 'bai-viet').glob('*/index.html')):
        locs.append(SITE_ORIGIN + '/bai-viet/' + page.parent.name + '/')
    for video in vids:
        if video.get('public') and re.fullmatch(r'[A-Za-z0-9_-]{11}', video.get('id','')):
            locs.append(SITE_ORIGIN + '/video/' + video['id'] + '/')
    locs = list(dict.fromkeys(locs))
    site.joinpath('sitemap.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          ''.join('  <url><loc>'+escape(x)+'</loc></url>\n' for x in locs) +
          '</urlset>\n', encoding='utf-8')


def sync(site: Path, feeds_override: dict|None=None) -> tuple[int,int]:
    db_path = site/'data/videos.json'
    db = json.loads(db_path.read_text(encoding='utf-8'))
    existing = db.get('videos', [])
    existing_ids = {v.get('id') for v in existing if v.get('public')}
    state_path = site.parent/'sync_state.json'
    try:
        state = json.loads(state_path.read_text(encoding='utf-8')) if state_path.exists() else {'first_seen':{}}
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'Cannot read sync state: {exc}')
    seen = state.setdefault('first_seen', {})
    current_utc = datetime.now(timezone.utc)

    # Keep videos added manually; replace auto entries for channels successfully fetched.
    updates = {}
    missing = 0
    for key in CHANNELS:
        cfg = db.get('channels',{}).get(key,{})
        channel_id = (cfg.get('channelId') or '').strip()
        if not re.fullmatch(r'UC[A-Za-z0-9_-]{22}',channel_id):
            print(f'[{key}] Chưa có Channel ID; giữ nguyên thư viện.')
            missing+=1
            continue
        try:
            fetched = (feeds_override[key] if feeds_override is not None else fetch_entries(channel_id, key))
            print(f'[{key}] Đã xác nhận {len(fetched)} video từ RSS công khai.')
            eligible = []
            for v in fetched:
                vid = v['id']
                if vid in existing_ids:
                    eligible.append(v)
                    continue
                if vid not in seen:
                    seen[vid] = current_utc.isoformat()
                try:
                    first_seen = datetime.fromisoformat(seen[vid])
                    if first_seen.tzinfo is None:
                        raise ValueError('timestamp missing timezone')
                except (ValueError, TypeError) as exc:
                    raise RuntimeError(f'Invalid first_seen for video {vid}: {exc}')
                if current_utc >= first_seen + timedelta(hours=WEB_DELAY_HOURS):
                    eligible.append(v)
                else:
                    print(f'[{key}] Video {vid} đang chờ ít nhất {WEB_DELAY_HOURS} giờ từ khi được phát hiện công khai.')
            updates[key]=[{**v,'channel':key,'public':True,'source':'youtube_rss'} for v in eligible]
        except Exception as exc:
            print(f'[{key}] LỖI đọc feed: {exc}; không xóa nội dung đã có.')
    new = []
    for key in CHANNELS:
        if key in updates:
            new.extend(updates[key])
        else:
            new.extend([v for v in existing if v.get('channel')==key and v.get('source')=='youtube_rss'])
    new.extend(v for v in existing if v.get('source')!='youtube_rss')
    seen = set()
    unique=[]
    for v in new:
        vid=v.get('id','')
        if vid in seen or not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid): continue
        seen.add(vid);unique.append(v)
    db['videos']=unique
    content=json.dumps(db,ensure_ascii=False,indent=2)+'\n'
    if db_path.read_text(encoding='utf-8')!=content:
        db_path.write_text(content,encoding='utf-8')
    # Only auto-create pages for verified RSS entries (other entries may be manual).
    output_dir = site/'video'
    if output_dir.exists():
        for page in output_dir.glob('*/index.html'):
            if page.parent.name not in {v['id'] for v in unique if v.get('source')=='youtube_rss'}:
                page.unlink()
                try: page.parent.rmdir()
                except OSError: pass
    for v in unique:
        if v.get('source')!='youtube_rss': continue
        cfg=db['channels'][v['channel']]
        page=output_dir/v['id']/'index.html'
        page.parent.mkdir(parents=True, exist_ok=True)
        html=video_page(v,cfg['name'])
        if not page.exists() or page.read_text(encoding='utf-8')!=html:
            page.write_text(html,encoding='utf-8')
    # Create a short introductory article for videos without a curated essay.
    # Do not overwrite researched essays already present on the website.
    for v in unique:
        if v.get('source') != 'youtube_rss' or v['id'] in CURATED_ARTICLES:
            continue
        cfg = db['channels'][v['channel']]
        page = site/'bai-viet'/('video-'+v['id'])/'index.html'
        page.parent.mkdir(parents=True, exist_ok=True)
        html = intro_article_page(v, cfg['name'])
        if not page.exists() or page.read_text(encoding='utf-8') != html:
            page.write_text(html, encoding='utf-8')
    update_sitemap(site,unique)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if missing==2:
        print('CHƯA KẾT NỐI YouTube: hãy nhập Channel ID thật của 2 kênh vào public/data/videos.json.')
    return (len(unique),len(updates))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--site-dir',type=Path,default=Path(__file__).resolve().parents[1]/'public')
    args=ap.parse_args()
    count, updated=sync(args.site_dir)
    print(f'Xong: {count} video trong thư viện, {updated} kênh đồng bộ thành công.')
    if updated==0 and any(re.fullmatch(r'UC[A-Za-z0-9_-]{22}', v.get('channelId','')) for v in json.loads((args.site_dir/'data/videos.json').read_text())['channels'].values()):
        raise SystemExit('Không truy xuất được feed của kênh đã cấu hình; dừng xuất bản cập nhật tự động.')

if __name__=='__main__': main()
