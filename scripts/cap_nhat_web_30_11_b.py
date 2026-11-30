# -*- coding: utf-8 -*-
"""Cập nhật website PHUCVIA MEDIA lần 2 (30/11/2026):
1. Bước đồng bộ RSS YouTube lỗi (từ 12/11 không lấy được video mới) làm cả lần chạy dừng, website không được
   triển khai. Nay bước đó lỗi thì vẫn triển khai website.
2. Thư viện video: đưa "Video mới nhất của kênh" (danh sách phát YouTube tự cập nhật) lên đầu mỗi cột;
   các thẻ video cũ chỉ giữ 3 và hiện ảnh thu nhỏ có nút phát thay vì 8 khung YouTube nặng -> trang nhẹ, gọn, đẹp.
Chạy lại nhiều lần không sao.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "public"
loi = []


def patch(path, pairs, mark):
    s = path.read_text(encoding="utf-8")
    if mark in s:
        print(f"{path.name}: đã sửa trước đó, bỏ qua.")
        return
    for name, old, new in pairs:
        if old in s:
            s = s.replace(old, new, 1)
            print("  sửa:", name)
        else:
            loi.append(f"{path.name}: {name}")
    path.write_text(s, encoding="utf-8")


WF_OLD = "      - name: Kiểm tra video YouTube công khai\n        run: python scripts/sync_youtube.py\n"
WF_NEW = ("      - name: Kiểm tra video YouTube công khai\n        continue-on-error: true  # RSS lỗi vẫn triển khai web\n"
          "        run: python scripts/sync_youtube.py\n")

PLAY_OLD = ("const play=document.createElement('iframe');play.className='embed';play.loading='lazy';"
            "play.title='Video '+(v.title||channelNames[key]);play.referrerPolicy='strict-origin-when-cross-origin';"
            "play.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; "
            "web-share';play.allowFullscreen=true;play.src='https://www.youtube-nocookie.com/embed/'+v.id;")
PLAY_NEW = ("/* thumb-30-11 */const play=document.createElement('a');play.className='thumb';"
            "play.href='https://www.youtube.com/watch?v='+v.id;play.target='_blank';play.rel='noopener noreferrer';"
            "play.setAttribute('aria-label','Xem '+(v.title||channelNames[key]));"
            "const ti=document.createElement('img');ti.loading='lazy';ti.alt='';"
            "ti.src='https://i.ytimg.com/vi/'+v.id+'/hqdefault.jpg';play.append(ti);")
SLICE_OLD = "      entries.slice(0,8).forEach(v=>{"
SLICE_NEW = "      entries.slice(0,3).forEach(v=>{"
H4_OLD = "h.textContent='Video mới từ kênh';"
H4_NEW = "h.textContent='Video mới nhất của kênh (tự cập nhật)';h.className='plhead';"
HOLD_OLD = "holder.append(h,f);"
HOLD_NEW = "holder.append(h,f);const lst=document.getElementById('videos-'+key);if(lst){const hh=document.createElement('h4');hh.className='plhead';hh.textContent='Video nổi bật';lst.before(hh);}"

IDX_PAIRS = []
for k in ("khampha", "quansu"):
    lst = f'<div class="videoList" id="videos-{k}" aria-live="polite"><div class="smallprint">Thư viện đang nạp…</div></div>'
    pl = f'<div id="playlist-{k}"></div>'
    IDX_PAIRS.append((f"playlist {k} lên đầu", lst + pl, pl + lst))

CSS_ADD = ("\n/* thumb-30-11 */\n.thumb{position:relative;display:block;margin-top:12px;border-radius:12px;overflow:hidden;"
           "aspect-ratio:16/9;background:#0c111a}.thumb img{width:100%;height:100%;object-fit:cover;transition:transform .3s}"
           ".thumb:after{content:'▶';position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:64px;height:44px;"
           "border-radius:12px;background:rgba(228,49,77,.92);color:#fff;font-size:20px;display:flex;align-items:center;"
           "justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.45)}.thumb:hover img{transform:scale(1.04)}"
           ".plhead{margin:16px 0 0;font-size:14px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold)}"
           "#playlist-khampha .embed,#playlist-quansu .embed{margin-top:10px}\n")


def main() -> int:
    wf = ROOT / ".github" / "workflows" / "phucvia-auto.yml"
    patch(wf, [("bước RSS không chặn triển khai", WF_OLD, WF_NEW)], "RSS lỗi vẫn triển khai web")
    patch(SITE / "assets" / "site.js", [("ảnh thu nhỏ thay khung YouTube", PLAY_OLD, PLAY_NEW),
                                        ("3 video nổi bật", SLICE_OLD, SLICE_NEW),
                                        ("tiêu đề danh sách tự cập nhật", H4_OLD, H4_NEW),
                                        ("tiêu đề Video nổi bật", HOLD_OLD, HOLD_NEW)], "thumb-30-11")
    idx = SITE / "index.html"
    patch(idx, IDX_PAIRS, '<div id="playlist-khampha"></div><div class="videoList" id="videos-khampha"')
    css = SITE / "assets" / "style.css"
    c = css.read_text(encoding="utf-8")
    if "thumb-30-11" not in c:
        css.write_text(c + CSS_ADD, encoding="utf-8")
    if loi:
        print("KHÔNG TÌM THẤY:", "; ".join(loi))
        return 2
    print("XONG lần 2.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
