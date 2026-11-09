#!/usr/bin/env python3
"""Pre-deploy static-site validation without third-party packages."""
from pathlib import Path
import json, re, sys
site=Path(__file__).resolve().parents[1]/'public'
mandatory=['index.html','assets/site.js','assets/style.css','assets/logo-pv.png','assets/logo-quansu.png','data/videos.json','sitemap.xml','robots.txt']
for p in mandatory:
  if not (site/p).is_file(): sys.exit('THIẾU: '+p)
db=json.loads((site/'data/videos.json').read_text(encoding='utf-8'))
ids=[]
for k in ('khampha','quansu'):
  if k not in db['channels']:sys.exit('THIẾU KÊNH: '+k)
  cid=db['channels'][k].get('channelId','')
  if cid and not re.fullmatch(r'UC[A-Za-z0-9_-]{22}',cid):sys.exit('SAI CHANNEL ID: '+k)
for v in db.get('videos',[]):
  if v.get('channel') not in db['channels']:sys.exit('VIDEO SAI KÊNH: '+str(v))
  if not re.fullmatch(r'[A-Za-z0-9_-]{11}',v.get('id','')):sys.exit('VIDEO ID SAI: '+str(v))
  if v['id'] in ids:sys.exit('VIDEO TRÙNG: '+v['id'])
  ids.append(v['id'])
print('PASS: cấu trúc website, dữ liệu hai kênh,',len(ids),'video.')
