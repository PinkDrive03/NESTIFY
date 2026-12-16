# Nestify UI — 06/12/2026

Thiết kế theo yêu cầu người dùng: **Nestify**, **Maximum Fit - Minimum Waste**, trợ lý **Nesty**. Tham chiếu https://farmchain-pi.vercel.app/ ở mức màu xanh lá, nền kem, khoảng trắng và luồng đơn giản. Dashboard dùng Nesty thước/compa; các pose còn lại dùng cho hướng dẫn, đang chạy, hoàn tất, so sánh. Sáu ảnh do người dùng cung cấp được giữ nguyên byte, có tên nguồn/hash/kích thước trong mascot-assets.json.

## Thay đổi

- Dashboard mặc định, KPI/lịch sử/layout thật, không tạo dữ liệu giả.
- Bốn mục: Tổng quan, Tối ưu sơ đồ, Bộ dữ liệu, So sánh. Bỏ ước tính chi phí; thu gọn giải thuật nâng cao và ablation.
- Onboarding bốn bước, có thể bỏ qua/mở lại, hỗ trợ Escape và focus trong dialog. Nesty là FAQ theo kịch bản.
- Import JSON, tìm dataset, preview hình gốc/quantity, Run/Stop/Reset, zoom/pan, màu loại mảnh/bộ, xuất JSON giữ schema BTC.
- Lịch sử chạy/benchmark qua restart. Biểu đồ chỉ so cùng dataset/seed/time budget; CSV xuất toàn bộ số đo.
- Không thay đổi Rust engine, CLI hoặc validator; không tuyên bố cải thiện nesting do UI.

## Kiểm chứng

TypeScript/Vite production build đạt; 49 project Python tests đạt, một Starlette/httpx deprecation warning. Tests gồm đọc lịch sử, chặn ID sai, xuất nguyên byte JSON và tránh trùng benchmark qua restart. Bộ 4 Rust tests của release trước không chạy lại vì source Rust không đổi.

Browser Chrome: dashboard desktop, mobile390×844, menu mobile, tour bốn bước/spotlight/Escape, tìm dataset624, zoom125%/reset100%, màu theo bộ, FAQ, tạo sơ đồ mới mặc định30s. Không có console error khi smoke.

M4 official286 budget15s: 24 bộ, utilization73.26%, runtime13.42s. JSON tải qua browser được revalidate độc lập (browser-export-validation.json).

Stop M4 official624 budget30s: 26 bộ, utilization73.65%, runtime15.55s; stop-validation.json xác nhận hợp lệ nội bộ. Benchmark UI cùng official624/seed42/5s: M0=10 bộ (0.69s), M4=25 bộ (4.58s); CSV tải qua browser, lưu browser-benchmark.csv. Chỉ là kiểm thử tích hợp trên máy local, không phải paired research hoặc chứng nhận submission checker BTC.

Upload: UI mở được file chooser, nhưng automation setFiles bị extension chặn do chưa bật Allow access to file URLs. Không tự thay quyền trình duyệt và không ghi nhận upload qua browser là đạt. API parse/upload đã nhập và đọc lại examples/mixed.json thành công; thao tác file chooser thủ công vẫn cần kiểm chứng. Các kết quả xuất chỉ được gọi hợp lệ theo validator nội bộ.

## Bảo toàn mã

Snapshot trước UI (before-nestify-*.zip) và snapshot nâng cấp trước đó giữ nguyên. Snapshot/hash mới nằm riêng tại research/ui/precontest, phục vụ khai báo mã phát triển trước cuộc thi; đây là dấu vết local, không phải chứng nhận thời gian độc lập. Không công khai repository.
