# SmartTube Nhà TV

Bản [SmartTube](https://github.com/yuliskov/SmartTube) (giấy phép MIT, tác giả yuliskov) với giao diện riêng cho TV box nhà mình:

- Thanh bên dạng kính mờ bo góc, mục đang chọn là viên thuốc đổ màu cam → hồng.
- Nền "đổ màu" theo ảnh video đang chọn, chuyển mượt (vẽ ảnh nhỏ rồi phóng to → nhẹ cho box yếu).
- Thẻ video bo góc 12dp, chữ trắng nằm trên nền màu, viền sáng quanh ảnh khi chọn.
- Cài song song với SmartTube gốc (`org.smarttube.nhatv`).

## Cách hoạt động
- `nhatv/apply.py` áp các thay đổi lên mã nguồn gốc (file mới trong `nhatv/overlay/`, các chỗ sửa có "mốc").
- `.github/workflows/build.yml` chạy mỗi ngày: lấy bản ổn định mới nhất của tác giả, áp giao diện, build, ký, đăng Releases.
  Nếu tác giả đổi mã làm mất "mốc", workflow báo lỗi chứ không build bản hỏng.
- App tự cập nhật bằng `smarttube_nhatv.json` ở release `latest`.

## Cần đặt trong Settings → Secrets and variables → Actions
- `NHATV_KEYSTORE_B64`: khóa ký app (base64)
- `NHATV_KEY_PASS`: mật khẩu khóa ký

Không bao giờ đưa khóa ký vào repo.
