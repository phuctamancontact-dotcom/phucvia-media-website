# -*- coding: utf-8 -*-
"""Cập nhật website PHUCVIA MEDIA lần 2 (30/11/2026) - THIẾT KẾ MỚI cho web chung 2 kênh:
1. Trang chủ thiết kế lại (BAN_MOI_30_11/public/index.html): ảnh bìa chung 2 kênh, lưới "Video mới nhất"
   có lọc Tất cả / Khám Phá / Quân Sự, thẻ 2 kênh dùng banner mới + danh sách phát tự cập nhật,
   lịch đăng dạng tuần, bài viết, cách làm video, cộng đồng, chân trang có Chính sách.
2. Ảnh mới: banner-2-kenh.jpg, banner-kham-pha.jpg, banner-quan-su.jpg.
3. Danh sách video: thêm đủ 25 video công khai của 2 kênh (đọc từ YouTube 30/11), giữ dữ liệu cũ.
4. Bước đồng bộ RSS YouTube lỗi (từ 12/11) không còn chặn việc đưa website lên mạng.
Chạy lại nhiều lần không sao.
"""
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "public"
NEW = ROOT / "BAN_MOI_30_11"
sys.path.insert(0, str(NEW))


def main() -> int:
    import videos_moi as vm
    # 1-2. trang chủ, script, ảnh
    for rel in ("index.html", "assets/site.js", "assets/banner-2-kenh.jpg", "assets/banner-kham-pha.jpg",
                "assets/banner-quan-su.jpg"):
        src, dst = NEW / "public" / rel, SITE / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print("  chép:", rel)
    css = SITE / "assets" / "style.css"
    c = css.read_text(encoding="utf-8")
    if "thiết kế v4" not in c:
        css.write_text(c + (NEW / "style_v4.css").read_text(encoding="utf-8"), encoding="utf-8")
        print("  thêm: kiểu thiết kế v4 vào style.css")
    # 3. danh sách video
    vf = SITE / "data" / "videos.json"
    data = json.loads(vf.read_text(encoding="utf-8")) if vf.exists() else {"channels": {}, "videos": []}
    byid = {v.get("id"): v for v in data.get("videos", []) if v.get("id")}
    keep = []
    for ch, rows in (("khampha", vm.KP), ("quansu", vm.QS)):
        for vid, title, dur, pub in rows:
            v = byid.get(vid, {})
            v.update({"id": vid, "channel": ch, "title": title, "duration": dur, "public": True})
            v.setdefault("published", pub)
            keep.append(v)
    # chỉ giữ video dài đang công khai (Short và video đã gỡ không hiện trên lưới)
    data["videos"] = sorted(keep, key=lambda v: str(v.get("published", "")), reverse=True)
    vf.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("  danh sách video:", len(data["videos"]), "video")
    # 4. RSS lỗi không chặn triển khai
    wf = ROOT / ".github" / "workflows" / "phucvia-auto.yml"
    w = wf.read_text(encoding="utf-8")
    old = "      - name: Kiểm tra video YouTube công khai\n        run: python scripts/sync_youtube.py\n"
    if "RSS lỗi vẫn triển khai web" not in w:
        if old in w:
            w = w.replace(old, "      - name: Kiểm tra video YouTube công khai\n        continue-on-error: true  # RSS lỗi vẫn triển khai web\n"
                               "        run: python scripts/sync_youtube.py\n", 1)
            wf.write_text(w, encoding="utf-8")
            print("  sửa: bước RSS không chặn triển khai")
        else:
            print("KHÔNG TÌM THẤY bước RSS trong phucvia-auto.yml")
            return 2
    print("XONG lần 2: thiết kế mới đã sẵn sàng.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
