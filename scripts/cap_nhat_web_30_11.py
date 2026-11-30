# -*- coding: utf-8 -*-
"""Cập nhật website PHUCVIA MEDIA (30/11/2026, anh Phúc dặn sửa đầy đủ):
- menu có nút riêng cho kênh Khám Phá và kênh Quân Sự + mục Lịch đăng
- chủ đề mẫu của 2 kênh = video đã đăng thật
- bỏ dòng kỹ thuật "sau khi thiết lập Channel ID..."
- thêm mục LỊCH ĐĂNG và mục CÁCH CHÚNG TÔI LÀM VIDEO (giọng đọc AI, tư liệu thật có nguồn)
- thêm trang Chính sách & minh bạch (/chinh-sach/), link ở chân trang và mục liên hệ
Chạy lại nhiều lần không sao: phần đã sửa thì bỏ qua.
"""
from pathlib import Path
import sys

SITE = Path(__file__).resolve().parent.parent / "public"
MARK = "<!-- cap-nhat-30-11 -->"

NAV_OLD = ('<a class="navcta" href="https://www.youtube.com/@PHUCVIAMedia" target="_blank" '
           'rel="noopener noreferrer">YouTube ↗</a>')
NAV_NEW = ('<a href="#lich-dang">Lịch đăng</a>'
           '<a class="navcta" href="https://www.youtube.com/@PHUCVIAMedia" target="_blank" '
           'rel="noopener noreferrer">Khám Phá ↗</a>'
           '<a class="navcta" style="background:#b8913f" href="https://www.youtube.com/@PhucviaMediaQuanSu" '
           'target="_blank" rel="noopener noreferrer">Quân Sự ↗</a>')

CHIP_KP_OLD = '<span class="chip">Tesla · Smartphone · Fukushima · Vũ trụ</span>'
CHIP_KP_NEW = '<span class="chip">Chernobyl · Lỗ đen · Kim tự tháp · Tần Thủy Hoàng · Tesla & Edison</span>'
CHIP_QS_OLD = '<span class="chip">Lịch sử · Nhân vật · Hậu cần · Tái thiết</span>'
CHIP_QS_NEW = '<span class="chip">Điện Biên Phủ · Đường Trường Sơn · Đảo chính 9/3/1945 · Tàu ngầm hạt nhân</span>'

SMALL_OLD = ('<p class="smallprint">Khi có URL video công khai, hệ thống có thể đưa video vào đúng kênh mà '
             'không sửa bố cục. Thư viện sẽ tự nhận các video công khai mới sau khi thiết lập Channel ID và '
             'chức năng đồng bộ.</p>')
SMALL_NEW = ('<p class="smallprint">Thư viện tự cập nhật video công khai mới của hai kênh. Video mới ra mắt '
             'lúc 18:00 theo lịch bên dưới.</p>')

NEW_SECTIONS = MARK + """
<section class="section container" id="lich-dang"><div class="secHead"><div class="kicker">Lịch đăng cố định</div><h2>Video mới lúc 18:00, thứ Hai đến thứ Bảy</h2><p>Hai kênh xen kẽ nhau: mỗi ngày từ thứ Hai đến thứ Bảy có một video tài liệu mới (giờ Việt Nam).</p></div><div class="channels"><article class="channel"><div class="kicker">Kênh 01</div><h3>KHÁM PHÁ</h3><p style="font-size:17px;color:#fff;margin:12px 0 4px"><b>Thứ Ba · Thứ Năm · Thứ Bảy</b></p><p>18:00 — khoa học, vũ trụ, phát minh, bí ẩn được giải bằng bằng chứng.</p></article><article class="channel military"><div class="kicker" style="color:var(--gold)">Kênh 02</div><h3>QUÂN SỰ</h3><p style="font-size:17px;color:#fff;margin:12px 0 4px"><b>Thứ Hai · Thứ Tư · Thứ Sáu</b></p><p>18:00 — lịch sử chiến tranh Việt Nam và thế giới, chiến lược, hậu cần, khí tài.</p></article></div><p class="smallprint">Lịch tuần được nhắc trước trong mục Bài đăng (Cộng đồng) của mỗi kênh trên YouTube.</p></section>
<section class="section container" id="cach-lam"><div class="secHead"><div class="kicker">Minh bạch</div><h2>Cách chúng tôi làm video</h2><p>Chúng tôi nói rõ phần nào do công nghệ hỗ trợ và phần nào là tư liệu thật, để người xem tự đánh giá.</p></div><div class="hero-stats" style="grid-template-columns:repeat(3,1fr)"><div class="stat"><b>Giọng đọc AI</b><span>Lời dẫn được đọc bằng giọng AI. Từ cuối tháng 11/2026, video có dòng "Giọng đọc AI · Tư liệu thật" dưới logo và được khai báo với YouTube là có nội dung tổng hợp.</span></div><div class="stat"><b>Tư liệu thật, ghi nguồn</b><span>Hình ảnh và phim lấy từ kho lưu trữ công cộng (Wikimedia Commons, Thư viện Quốc hội Mỹ, archive.org...). Nguồn và giấy phép ghi trong mô tả mỗi video. Không dùng hình do AI tạo để giả làm tư liệu lịch sử.</span></div><div class="stat"><b>Kiểm chứng trước khi đăng</b><span>Kịch bản đối chiếu với tài liệu gốc; ngày tháng, số liệu, tên người được soát lại. Điều còn tranh luận được nói rõ là còn tranh luận. Thấy sai, bạn bình luận dưới video — chúng tôi đính chính.</span></div></div></section>
"""

COMMUNITY_ANCHOR = '<section class="section community" id="cong-dong">'

CONTACT_OLD = ('Liên hệ và đề xuất chủ đề qua <a style="text-decoration:underline" '
               'href="https://www.facebook.com/PhucviaMedia" target="_blank" rel="noopener noreferrer">'
               'Facebook Page chính thức</a>.')
CONTACT_NEW = (CONTACT_OLD + ' Đọc <a style="text-decoration:underline" href="chinh-sach/">Chính sách &amp; '
               'minh bạch</a> của PHUCVIA MEDIA.')

FOOT_OLD = '<a href="/#kenh">Kênh YouTube</a></span>'
FOOT_NEW = '<a href="/#kenh">Kênh YouTube</a> · <a href="/chinh-sach/">Chính sách</a></span>'

POLICY = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0a0d14"><meta name="description" content="Chính sách quyền riêng tư, nguồn tư liệu và cách PHUCVIA MEDIA dùng giọng đọc AI."><link rel="canonical" href="https://phucviamedia.pages.dev/chinh-sach/"><title>Chính sách &amp; minh bạch | PHUCVIA MEDIA</title><link rel="icon" type="image/png" href="../assets/logo-pv.png"><link rel="stylesheet" href="../assets/style.css"></head><body><header class="navshell"><div class="container nav"><a class="brand" href="../index.html" aria-label="Về trang chủ PHUCVIA MEDIA"><img src="../assets/logo-pv.png" alt="Biểu tượng PV"><span>PHUCVIA <b>MEDIA</b></span></a><nav class="navlinks" aria-label="Điều hướng"><a href="../#kenh">Hai kênh</a><a href="../#video">Video</a><a href="../#bai-viet">Bài viết</a><a href="../#lich-dang">Lịch đăng</a><a class="navcta" href="https://www.youtube.com/@PHUCVIAMedia" target="_blank" rel="noopener noreferrer">Khám Phá ↗</a><a class="navcta" style="background:#b8913f" href="https://www.youtube.com/@PhucviaMediaQuanSu" target="_blank" rel="noopener noreferrer">Quân Sự ↗</a></nav></div></header><main class="articleWrap"><article><div class="articlehero"><div class="kicker">PHUCVIA MEDIA · Cập nhật 30/11/2026</div><h1>Chính sách &amp; minh bạch</h1><p class="articlelead">Trang này nói rõ website thu thập gì, chúng tôi làm video thế nào và dùng tư liệu ra sao.</p></div><div class="prose">
<h2>1. Quyền riêng tư</h2><p>Website không có tài khoản, không có biểu mẫu và không thu thập họ tên, email hay số điện thoại của bạn. Website được lưu trữ trên Cloudflare Pages; như mọi máy chủ web, Cloudflare có thể ghi nhật ký kỹ thuật (địa chỉ IP, loại trình duyệt) để vận hành và chống tấn công.</p><p>Video được nhúng qua chế độ youtube-nocookie.com của YouTube. Khi bạn bấm phát video, YouTube (Google) có thể xử lý dữ liệu theo chính sách quyền riêng tư của Google. Các liên kết sang YouTube và Facebook mở trang của bên đó và theo chính sách của bên đó.</p>
<h2>2. Giọng đọc AI và nội dung</h2><p>Lời dẫn trong video của hai kênh PHUCVIA MEDIA – KHÁM PHÁ và PHUCVIA MEDIA – QUÂN SỰ được đọc bằng giọng AI. Từ cuối tháng 11/2026, điều này được ghi trong video (dòng "Giọng đọc AI · Tư liệu thật"), trong mô tả và được khai báo với YouTube. Kịch bản do chúng tôi biên soạn và kiểm chứng; chúng tôi không dùng hình ảnh do AI tạo ra để giả làm tư liệu lịch sử hay sự kiện có thật.</p>
<h2>3. Nguồn tư liệu và bản quyền</h2><p>Hình ảnh và phim tư liệu lấy từ các kho công cộng hoặc có giấy phép cho phép sử dụng lại (như Wikimedia Commons, Thư viện Quốc hội Mỹ, Cục Lưu trữ Quốc gia Mỹ, archive.org, Pexels, Pixabay). Tên tác giả và giấy phép được ghi trong mô tả hoặc bình luận dưới mỗi video. Nếu bạn là chủ sở hữu một tư liệu và thấy ghi nguồn chưa đúng, vui lòng nhắn cho chúng tôi để sửa hoặc gỡ.</p>
<h2>4. Độ chính xác và đính chính</h2><p>Chúng tôi đối chiếu ngày tháng, số liệu và tên riêng với tài liệu gốc trước khi đăng. Những điểm giới nghiên cứu còn tranh luận được nói rõ là còn tranh luận. Khi phát hiện sai, chúng tôi ghi đính chính trong mô tả hoặc bình luận ghim của video.</p>
<h2>5. Chiến tranh và nội dung nhạy cảm</h2><p>Video lịch sử chiến tranh được làm với mục đích giáo dục và tư liệu: kể nguyên nhân, con người và bài học, không cổ vũ bạo lực, không dùng hình ảnh gây sốc làm điểm nhấn.</p>
<h2>6. Liên hệ</h2><p>Liên hệ, góp ý hoặc đề xuất chủ đề qua <a href="https://www.facebook.com/PhucviaMedia" target="_blank" rel="noopener noreferrer">Facebook Page PHUCVIA MEDIA</a>, hoặc bình luận dưới video trên YouTube.</p>
</div><div class="endbar"><strong>PHUCVIA MEDIA</strong><p>Hai kênh tài liệu, một hành trình tri thức.</p><div class="actions"><a class="btn primary" href="https://www.youtube.com/@PHUCVIAMedia" target="_blank" rel="noopener noreferrer">Kênh Khám Phá ↗</a><a class="btn primary" style="background:#b8913f" href="https://www.youtube.com/@PhucviaMediaQuanSu" target="_blank" rel="noopener noreferrer">Kênh Quân Sự ↗</a><a class="btn secondary" href="../index.html">← Trang chủ</a></div></div></article></main><footer class="foot"><div class="container footInner"><span>© <span id="year">2026</span> PHUCVIA MEDIA · Hai kênh, một hệ thống tri thức.</span><span><a href="https://www.facebook.com/PhucviaMedia" target="_blank" rel="noopener noreferrer">Facebook</a> · <a href="/#bai-viet">Bài viết</a> · <a href="/#kenh">Kênh YouTube</a> · <a href="/chinh-sach/">Chính sách</a></span></div></footer><script>document.getElementById('year').textContent=new Date().getFullYear()</script></body></html>
"""

CSS_ADD = ("\n/* cap-nhat-30-11 */\n.navlinks .navcta+.navcta{margin-left:-8px}"
           "@media(max-width:980px){#cach-lam .hero-stats{grid-template-columns:1fr!important}}\n")


def main() -> int:
    idx = SITE / "index.html"
    s = idx.read_text(encoding="utf-8")
    loi = []
    if MARK in s:
        print("index.html: đã cập nhật trước đó, bỏ qua.")
    else:
        for name, old, new in (("menu", NAV_OLD, NAV_NEW), ("chủ đề Khám Phá", CHIP_KP_OLD, CHIP_KP_NEW),
                               ("chủ đề Quân Sự", CHIP_QS_OLD, CHIP_QS_NEW), ("dòng Channel ID", SMALL_OLD, SMALL_NEW),
                               ("liên hệ", CONTACT_OLD, CONTACT_NEW), ("chân trang", FOOT_OLD, FOOT_NEW)):
            if old in s:
                s = s.replace(old, new, 1)
                print("  sửa:", name)
            else:
                loi.append(name)
        if COMMUNITY_ANCHOR in s:
            s = s.replace(COMMUNITY_ANCHOR, NEW_SECTIONS + COMMUNITY_ANCHOR, 1)
            print("  thêm: Lịch đăng + Cách chúng tôi làm video")
        else:
            loi.append("chỗ chèn mục mới")
        idx.write_text(s, encoding="utf-8")
    pol = SITE / "chinh-sach" / "index.html"
    pol.parent.mkdir(parents=True, exist_ok=True)
    pol.write_text(POLICY, encoding="utf-8")
    print("  ghi: chinh-sach/index.html")
    css = SITE / "assets" / "style.css"
    c = css.read_text(encoding="utf-8")
    if "cap-nhat-30-11" not in c:
        css.write_text(c + CSS_ADD, encoding="utf-8")
    if loi:
        print("KHÔNG TÌM THẤY (website trên GitHub đã khác bản Claude xem):", ", ".join(loi))
        return 2
    print("XONG: website đã được cập nhật trong thư mục public.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
