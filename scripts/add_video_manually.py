#!/usr/bin/env python3
# Usage: python CAP_NHAT_VIDEO.py khampha "Tên video" "https://youtu.be/XXXXXXXXXXX"
#        python CAP_NHAT_VIDEO.py quansu "Tên video" "https://www.youtube.com/watch?v=XXXXXXXXXXX"
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import json,sys,re
if len(sys.argv)!=4: raise SystemExit('Cú pháp: python CAP_NHAT_VIDEO.py khampha|quansu "Tieu de" "URL YouTube"')
channel,title,url=sys.argv[1:]
if channel not in ('khampha','quansu'):raise SystemExit('Kênh không hợp lệ')
u=urlparse(url)
if u.hostname in ('youtu.be','www.youtu.be'): vid=u.path.strip('/').split('/')[0]
elif u.hostname in ('youtube.com','www.youtube.com','m.youtube.com'):
 vid=parse_qs(u.query).get('v',[''])[0] if u.path=='/watch' else (u.path.split('/')[2] if u.path.startswith('/shorts/') else '')
else: raise SystemExit('Chỉ chấp nhận URL YouTube')
if not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid):raise SystemExit('Video ID không hợp lệ')
p=Path(__file__).resolve().parents[1]/'public/data/videos.json'
d=json.loads(p.read_text(encoding='utf-8'))
d['videos']=[v for v in d['videos'] if v['id']!=vid]
d['videos'].insert(0,{'id':vid,'title':title,'channel':channel,'public':True})
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Đã thêm video:',vid,'vào kênh:',channel,'– Hãy triển khai lại website sau khi chắc chắn video công khai.')
