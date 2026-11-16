# PHUCVIA – Tự đăng Facebook không dùng Make (bản tiết kiệm GitHub Free)

## Trạng thái hiện tại

- Đã thêm workflow `.github/workflows/phucvia-facebook.yml`.
- Đã thêm script `scripts/facebook_autopost.py`.
- Đã thêm `facebook_post_state.json` để tránh gửi lại video đã xử lý.
- Không thay đổi giao diện website, Cloudflare, YouTube Channel ID, hay thông tin tài khoản.
- Workflow Facebook **chưa tự đăng** trước khi cấu hình Meta và bật biến `FB_AUTOPUBLISH_ENABLED`.
- Nội dung Facebook được **Gemini AI viết mới riêng cho từng video** từ tiêu đề và mô tả YouTube công khai. Tông giọng riêng cho KHÁM PHÁ và QUÂN SỰ; không tự bịa dữ kiện. KHÔNG dùng OpenAI API trả phí. Nếu Gemini lỗi hoặc hết lượt miễn phí, **không đăng bài mẫu**.
- Chỉ chia sẻ liên kết video YouTube lên Facebook Page; không tự tải/chuyển video từ YouTube thành video Facebook.

## 1. Lấy quyền Facebook Page (người sở hữu tự thực hiện)

1. Vào https://developers.facebook.com/apps/ và sử dụng ứng dụng Meta Developer có quyền quản lý Page, hoặc tạo ứng dụng phù hợp.
2. Xin quyền quản lý trang để đăng bài qua Graph API: `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`. Tài khoản cấp quyền cần có quyền tạo nội dung trên Page. Có thể cần đáp ứng các yêu cầu kiểm duyệt của Meta.
3. Lấy **Page ID** và **Page Access Token** cho Page PHUCVIA MEDIA. Token phải còn hiệu lực lúc workflow chạy.
4. Không gửi Page Access Token vào chat, mã nguồn, ảnh chụp màn hình hay issue GitHub.

Cách đăng hiện tại: POST `/{page-id}/feed` của Meta Graph API. Không hỗ trợ Facebook Group hoặc đăng trực tiếp nội dung video dài lên Facebook.

## 2. Gắn khóa bí mật trong GitHub

Mở https://github.com/phuctamancontact-dotcom/phucvia-media-website/settings/secrets/actions

Trong **Repository secrets**, tạo chính xác:
- `FACEBOOK_PAGE_ID` = ID của Page.
- `FACEBOOK_PAGE_ACCESS_TOKEN` = token Page có quyền đăng bài.
- `GEMINI_API_KEY` = API key lấy tại https://aistudio.google.com/api-keys từ dự án Free tier chưa bật thanh toán.

Gemini API có hạn mức miễn phí, không vô hạn. Nếu dự án đã bật tính phí thì có thể phát sinh chi phí; hãy kiểm tra Billing Tier của đúng dự án. Model mặc định là `gemini-2.5-flash`; có thể đổi biến Repository variables `GEMINI_MODEL` thành `gemini-2.5-flash-lite` để dự phòng hạn mức nếu model này được cấp free-tier cho dự án.

Không đặt token ở `Variables` vì Variables không bảo mật.

## 3. Khởi tạo để tránh đăng lại video cũ

1. Mở https://github.com/phuctamancontact-dotcom/phucvia-media-website/actions/workflows/phucvia-facebook.yml
2. Nhấn `Run workflow`.
3. Chọn `mode = bootstrap`, `channel = both`.
4. Chạy, mở log; thấy hai dòng **Baseline recorded** và cập nhật `facebook_post_state.json` là đạt. **Bước này tuyệt đối không đăng Facebook.**
5. Nếu chưa thành công, dừng ở đây, đừng bật tự động.

## 4. XEM TRƯỚC BÀI AI — CHƯA ĐĂNG FACEBOOK

1. Mở tab Actions của workflow Facebook. Bấm Run workflow.
2. Chọn `mode = preview`, `channel = khampha` để thử bài KHÁM PHÁ (hoặc `quansu` cho QUÂN SỰ).
3. Mở run vừa chạy -> bước **Kiem tra feed va dang Facebook neu co video moi** -> xem log **FACEBOOK AI PREVIEW**. Chỉ sinh bài để đọc, **KHÔNG đăng Facebook**.
4. Kiểm tra bài có đúng sự kiện trong video không, tránh trùng lặp, độ dài, lời mời xem. Nếu sai, cần điều chỉnh prompt trong `scripts/facebook_autopost.py` trước khi bật.
5. Nếu log báo 429 thì dự án Gemini hết quota, phải chờ quota cấp lại hoặc dùng model free-tier khác; **không tự đăng bài sơ sài**.

## 5. Bật tự động

1. Mở https://github.com/phuctamancontact-dotcom/phucvia-media-website/settings/variables/actions
2. Trong **Repository variables**, thêm `FB_AUTOPUBLISH_ENABLED` có giá trị `true`.
3. Từ lúc đó, workflow Facebook tự chạy theo lịch Việt Nam:
   - KHÁM PHÁ: thứ 2, 4, 6, 7, Chủ Nhật, khoảng 19:45/20:00/20:15 sau khi video công khai lúc 19:15.
   - KHÁM PHÁ: thứ 7 và Chủ Nhật, 12:00/12:15/12:30 sau video 11:30.
   - QUÂN SỰ: thứ 3, 5, 7, Chủ Nhật, 21:00/21:15/21:30 sau video 20:00.
   - QUÂN SỰ: Chủ Nhật 13:00/13:15 cho video trưa (nếu có).
4. Khi video chưa xuất hiện trong nguồn công khai hoặc chưa đủ thời gian từ `published`, script không đăng.
5. Nếu lịch công khai thay đổi, hoặc GitHub/YouTube xử lý chậm, thời gian đăng Facebook có thể bị trễ. Video ngoại lệ ngoài lịch cần chạy thủ công sau khi xác minh video đã công khai và đủ thời gian.

## 6. Kiểm thử an toàn

- `Run workflow` với `mode = dry_run` và kênh tương ứng: chỉ liệt kê ứng viên mới, không đăng; với `mode = preview` thì Gemini tạo bài AI hoàn chỉnh từ video mới nhất trong nguồn cấp, cũng không đăng.
- Khi chuẩn bị thử với một video mới, xác nhận Page ID và token đúng, kiểm tra hành động qua GitHub Actions và Page Facebook.
- Sau khi có bài thành công, kiểm tra `facebook_post_state.json` có ID video và `facebook_post_id`.
- Nếu Facebook API báo 403/permissions, quyền Meta chưa đủ; nếu 190, token hết hạn. Nếu Gemini báo 429 thì tạm không đăng và thử lại ở lần lên lịch tiếp theo. Không có API key thì script dừng, không đăng bài mẫu.

## 7. Không vượt ngân sách GitHub

GitHub Free thường có 2.000 GitHub Actions minutes/tháng cho repository riêng tư. Workflow website trước đó chạy mỗi 15 phút nên rất dễ vượt hạn mức; để hạn chế, đã đổi sang **mỗi 2 giờ** ở phút 17. Cơ chế đồng bộ website vẫn chờ tối thiểu 6 giờ kể từ khi phát hiện công khai, vì vậy giờ lên website có thể chậm hơn trước tối đa khoảng 2 giờ.

Kiểm tra https://github.com/settings/billing -> **Budgets and alerts**. Đặt ngân sách dùng thêm $0 hoặc mức giới hạn phù hợp với tùy chọn **Stop usage when budget limit is reached** khi khả dụng; bật cảnh báo sử dụng. GitHub có thể tạm dừng workflow khi vượt quota miễn phí.

## 8. Không tắt Make trước khi kiểm thử

Dù Make đang hết credit, không xóa Scenario. Sau khi GitHub thử đăng Facebook thành công, mới tắt hai Scenario Make để tránh đăng trùng. Tại thời điểm tạo mã, chưa kiểm thử thực tế Facebook vì chưa có Page Access Token trong GitHub Secrets.
