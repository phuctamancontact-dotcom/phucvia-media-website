# PHUCVIA MEDIA – Website tự đồng bộ video & tự triển khai Cloudflare Pages

**Dành cho website hiện tại:** `https://phucviamedia.pages.dev/` (dự án Cloudflare Pages tên `phucviamedia`).

Gói này sử dụng lại thiết kế website V2 có 2 kênh, 5 bài viết hiện hữu, logo và các liên kết. **Không tạo dự án Cloudflare mới, không dùng chung repository của các tool khác.**

## Những việc gói này làm được

- Quản lý kênh **PHUCVIA MEDIA – KHÁM PHÁ** và **PHUCVIA MEDIA – QUÂN SỰ** riêng biệt.
- Sau khi nhập Channel ID chính xác, **mỗi 2 giờ** GitHub Actions kiểm tra nguồn cấp video công khai của YouTube; cập nhật 15 video mới nhất mỗi kênh vào thư viện.
- Tạo trang giới thiệu/video nhúng riêng và cập nhật sitemap; đoạn giới thiệu lấy từ **mô tả YouTube của bạn**, không tự sáng tác dữ kiện.
- Khi có thay đổi trên GitHub, triển khai website lên dự án Cloudflare Pages `phucviamedia` bằng Wrangler.
- Không lấy video riêng tư từ YouTube; nếu xóa/chuyển riêng tư một video, danh sách RSS có thể cập nhật chậm. YouTube có thể chặn nhúng trên một số video.

**Giới hạn quan trọng:** Việc tự đồng bộ video khác với tự viết **bài nghiên cứu chuyên sâu**. 5 bài cũ vẫn còn. Muốn có bài nghiên cứu mới được biên tập theo kịch bản, cần tạo và đưa bài mới lên repo; từ đó GitHub Actions sẽ triển khai tự động. Bản thân file ZIP không thể xuất bản khi chưa cấp quyền Cloudflare.

## 1. Tạo repo GitHub riêng (một lần)

1. Mở `https://github.com/new` bằng tài khoản GitHub đang dùng.
2. Repository name: **`phucvia-media-website`**. Chọn **Private** và **không tích** vào README, `.gitignore` hay license lúc tạo.
3. Giải nén ZIP này ra một thư mục.
4. Cách dễ nếu đã cài Git for Windows: nhấp đôi file `DAY_WEBSITE_LEN_GITHUB.bat`. Đường dẫn repository `phuctamancontact-dotcom/phucvia-media-website` đã điền sẵn, bạn không cần nhập. Git có thể yêu cầu đăng nhập qua trình duyệt. Nếu không dùng Git, từ trang repository chọn `Add file → Upload files`, tải các file/thư mục đã giải nén, gồm thư mục ẩn `.github`, thư mục `public`, thư mục `scripts` và README.
5. Không nhập mật khẩu, token hoặc API Key vào mã nguồn hay gửi vào chat.

*Lưu ý:* Repository website đã được tạo và đã xác minh. Bộ ZIP **chưa được đẩy lên GitHub**; sau khi chạy BAT, kiểm tra các thư mục `public`, `scripts`, `.github` trong repo. Không sửa repository ấy để tránh ảnh hưởng công cụ.

## 2. Lấy mã hai kênh YouTube (một lần)

Tại `https://www.youtube.com/account_advanced` khi đang dùng từng kênh, sao chép **Channel ID** gồm 24 ký tự bắt đầu `UC`.

Mở file `public/data/videos.json` (có thể sửa trên GitHub), thay `channelId` rỗng của `khampha` và `quansu` bằng ID đúng. Commit thay đổi.

**Không thay bằng @handle hoặc ID video.** Không cần YouTube API Key. Video mới chỉ có trong RSS sau khi công khai và YouTube cập nhật nguồn cấp.

## 3. Cấp quyền triển khai Cloudflare (một lần)

Để **giữ nguyên** `phucviamedia.pages.dev`, dùng **GitHub Actions + Wrangler** với dự án Direct Upload đã có. Cloudflare **không cho đổi** Direct Upload sang Git Integration trực tiếp.

1. Mở `https://dash.cloudflare.com/profile/api-tokens` → **Create Token** → **Custom Token**.
2. Đặt tên `PHUCVIA Pages Deploy`, chỉ cấp quyền **Account → Cloudflare Pages → Edit**, giới hạn đúng Cloudflare account đang dùng. Chọn hạn dùng phù hợp.
3. Lấy **Account ID** của tài khoản Cloudflare đang sở hữu dự án `phucviamedia` (Cloudflare Dashboard → chọn account → Overview, Account ID). Đừng nhầm Zone ID.
4. Trong GitHub repo website → **Settings → Secrets and variables → Actions → New repository secret**. Tạo đúng 2 secrets:
   - `CLOUDFLARE_API_TOKEN`: token vừa tạo (chỉ nhập trực tiếp vào GitHub Secrets).
   - `CLOUDFLARE_ACCOUNT_ID`: Account ID.
5. Vào GitHub → **Actions** → `PHUCVIA - Đồng bộ YouTube và Cloudflare` → **Run workflow**. Kiểm tra trạng thái chạy và mở `https://phucviamedia.pages.dev/` bằng tab ẩn danh.
6. Nếu action không thể ghi nội dung cập nhật do `Permission denied`, kiểm tra **Settings → Actions → General → Workflow permissions** (cần `Read and write permissions` cho repository khi chính sách tài khoản cho phép).

**Không gửi token, mật khẩu hoặc khóa bí mật qua ChatGPT**. Không chụp màn hình phần hiển thị token.

## 4. Sau khi hoàn tất

- Bạn công khai một video YouTube ở một trong hai kênh.
- Website chờ ít nhất 6 giờ kể từ khi phát hiện video công khai; sau đó cập nhật trong lần kiểm tra mỗi 2 giờ kế tiếp, cộng độ trễ YouTube RSS/GitHub Actions. Khi đó website cập nhật danh sách video và trang nhúng tương ứng; có thể chạy thủ công ngay trong tab Actions.
- GitHub tự triển khai lên Cloudflare nếu 2 secrets còn hiệu lực.
- Các bài phân tích dài vẫn cần biên tập. Khi có bài nghiên cứu mới, đưa file vào `public/bai-viet/...` và thêm thẻ bài tương ứng vào `public/index.html`; GitHub Actions sẽ tự xuất bản sau mỗi lần cập nhật repo.

Nếu cần bổ sung video thủ công: `python scripts/add_video_manually.py khampha "Tiêu đề" "https://youtu.be/XXXXXXXXXXX"` rồi commit thay đổi. Chỉ thêm video đã công khai.

## Bố cục dự án

```
.github/workflows/phucvia-auto.yml   # tự kiểm tra 2 giờ/lần, xuất bản sau thời gian chờ
scripts/sync_youtube.py              # đọc RSS của hai kênh
scripts/check_site.py                # kiểm tra mã nguồn trước khi triển khai
scripts/add_video_manually.py        # thêm video cụ thể khi cần
public/index.html                    # trang chủ hai kênh
public/bai-viet/                     # năm bài viết hiện tại
public/video/                        # trang video tự tạo từ RSS
public/assets/                       # hình ảnh và CSS/JS
public/data/videos.json              # Channel ID và danh sách video
public/sitemap.xml                   # sitemap được cập nhật tự động
```

## Độ an toàn và giới hạn

Không nhúng token vào file public. Nguồn cấp công khai từ YouTube không cần mật khẩu. Hệ thống chỉ đăng **tiêu đề và nội dung mô tả mà bạn tự công khai trên YouTube**; không tự làm giả bài báo hoặc hình tư liệu. Video tải lên có thể cần thêm thời gian để xuất hiện trong RSS. GitHub Actions chạy lịch không bảo đảm đúng từng phút.
