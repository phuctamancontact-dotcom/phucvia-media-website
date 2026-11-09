#!/usr/bin/env python3
"""Sync public videos from each PHUCVIA YouTube channel's official Atom feed.

Only a verified UC... channel ID is accepted. YouTube's public video feed is the
source of truth; no private/unlisted videos are fabricated. Generate small video
landing pages directly from YouTube metadata, not a claim of researched articles.
No API key and no external Python package are required.
"""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import argparse
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

ATOM = '{http://www.w3.org/2005/Atom}'
YT = '{http://www.youtube.com/xml/schemas/2015}'
MEDIA = '{http://search.yahoo.com/mrss/}'
CHANNELS = ('khampha', 'quansu')
CURATED_ARTICLES = {
    '97FRYQcBO0g': 'truoc-iphone-palm-handspring-lich-su-smartphone',
    '3AffzPdZisI': 'nikola-tesla-dong-dien-xoay-chieu-va-huyen-thoai',
}
SITE_ORIGIN = 'https://phucviamedia.pages.dev'
UA = 'PHUCVIA-MEDIA-website-sync/1.0'


def fetch_entries(channel_id: str, expected_key: str | None = None) -> list[dict]:
    feed_url = 'https://www.youtube.com/feeds/videos.xml?channel_id=' + channel_id
    req = Request(feed_url, headers={'User-Agent': UA, 'Accept': 'application/atom+xml,application/xml'})
    with urlopen(req, timeout=22) as resp:
        contents = resp.read(1_000_000)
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
                        'description':desc[:7500]})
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


def intro_article_page(video: dict, channel_name: str) -> str:
    """Short article sourced only from the published YouTube description.

    This is NOT independent research. Curated editorial articles take precedence.
    """
    vid = video['id']
    title = video['title']
    desc = (video.get('description') or '').strip()
    blocks = [p.strip() for p in re.split(r'\n\s*\n', desc) if p.strip()]
    intro_blocks = blocks[:2]
    if not intro_blocks:
        intro_blocks = [f'Giới thiệu bộ phim tài liệu {title} của {channel_name}.']
    intro_html = ''.join('<p>' + escape(p.replace('\n', ' ')) + '</p>' for p in intro_blocks)
    points = []
    for line in desc.splitlines():
        line = line.strip()
        if line.startswith(('🔹', '•', '- ')):
            point = re.sub(r'^(?:🔹|•|-)\s*', '', line).strip()
            if point and len(point) > 10 and point not in points:
                points.append(point)
        if len(points) >= 8:
            break
    points_html = '<ul>' + ''.join('<li>' + escape(p) + '</li>' for p in points) + '</ul>' if points else ''
    summary = re.sub(r'\s+', ' ', intro_blocks[0])[:155]
    canonical = f'{SITE_ORIGIN}/bai-viet/video-{vid}/'
    thumb = f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'
    watch = f'https://www.youtube.com/watch?v={vid}'
    embed = f'https://www.youtube-nocookie.com/embed/{vid}'
    published = escape(video.get('published') or '', quote=True)
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} – Giới thiệu phim tài liệu | PHUCVIA MEDIA</title>
<meta name="description" content="{escape(summary,quote=True)}">
<meta property="og:type" content="article"><meta property="og:title" content="{escape(title,quote=True)}">
<meta property="og:description" content="{escape(summary,quote=True)}">
<meta property="og:image" content="{thumb}"><meta property="og:url" content="{canonical}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="../../assets/logo-pv.png"><link rel="stylesheet" href="../../assets/style.css">
<meta property="article:published_time" content="{published}">
</head><body><header class="navshell"><div class="container nav">
<a class="brand" href="../../"><img src="../../assets/logo-pv.png" alt="PV"><span>PHUCVIA <b>MEDIA</b></span></a>
<nav class="navlinks"><a href="../../#video">Video</a><a href="../../#bai-viet">Bài viết</a></nav>
</div></header>
<main class="articleWrap"><article>
<div class="articlehero"><div class="kicker">{escape(channel_name)} · Giới thiệu video</div>
<h1>{escape(title)}</h1><p class="articlelead">{escape(summary)}</p></div>
<img class="articlecover" src="{thumb}" alt="Hình thu nhỏ video {escape(title,quote=True)}" loading="lazy">
<div class="prose"><h2>Giới thiệu bộ phim</h2>{intro_html}
{('<h2>Nội dung được đề cập trong video</h2>' + points_html) if points_html else ''}
<h2>Xem phim tài liệu</h2>
<iframe title="{escape(title,quote=True)}" loading="lazy" style="width:100%;aspect-ratio:16/9;border:0;border-radius:12px" src="{embed}" allowfullscreen></iframe>
<p><a href="{watch}" target="_blank" rel="noopener noreferrer">Mở video gốc trên YouTube ↗</a></p></div>
<div class="endbar"><strong>Lưu ý về biên tập</strong>
<p>Bài giới thiệu này được tạo tự động từ tiêu đề và mô tả công khai của video trên YouTube. Đây không phải bài nghiên cứu độc lập hay bản đối chiếu tài liệu gốc.</p>
<div class="actions"><a class="btn secondary" href="../../#bai-viet">← Các bài viết khác</a></div>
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
            updates[key]=[{**v,'channel':key,'public':True,'source':'youtube_rss'} for v in fetched]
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
