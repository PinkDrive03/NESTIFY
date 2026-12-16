# Nhật ký phát triển

## 06/12/2026 — prototype nghiên cứu trước cuộc thi

### Phase 1: tài liệu và source

Clone dataset và ba repository tham chiếu. Drive/demo không đọc được qua công cụ web tổng quát ban đầu, nhưng tải trực tiếp thành công. Xác định đề/thể lệ là DOCX, hồ sơ là legacy Word OLE `.doc`; trích xuất đủ nội dung bằng OOXML và Word piece table. Đọc paper arXiv v4 và source tìm kiếm/collision thực tế.

Ghi nhận Điều 9/10/22 về mã có sẵn và AI. Không công khai mã hoặc nộp hồ sơ. Không sử dụng private data.

### Phase 2: dữ liệu và validator

Parse/validate 1.000 dataset gốc, lưu feature audit, hash và split 600/200/200. Xác nhận dữ liệu 4–96 đỉnh thay vì tự dựa trên khoảng mô tả trong đề. Viết independent rigid-fit validator, analytic circles và STRtree broad phase. Tests bao gồm border/gap, containment, cavity, reflection, scale/order/count, NaN/Inf.

### Phase 3–6: engine và cơ chế SA

Cài Rust toolchain và Python dependency. Dùng portable LLVM-MinGW khi GNU dlltool thiếu assembler và gặp đường dẫn tiếng Việt; chuyển intermediates sang ASCII cache. Build release dùng jagua-rs/Sparrow thật.

Viết M0 shelf bbox, M1 bounded LBF, M2 strip adapter, M3 PackingSolver feasibility adapter. Triển khai M4 incremental complete-set search, warm start, collision-graph targeted perturb/repair, operator scoring, continuous rotation, compaction và adaptive slices. Tọa độ output luôn dựng lại từ dữ liệu gốc f64, in 12 decimal.

### Phase 7: profiling và chẩn đoán

Chạy benchmark nhỏ trước; phát hiện validation từng candidate cũ chiếm phần lớn ngân sách. Bổ sung coalescing và vectorized bbox query. cProfile trên lời giải 510 mảnh cho thấy rigid fitting, Shapely construction và serialization là các phần tốn thời gian; không giả số throughput native.

Lượt smoke và pilot-v1 ban đầu được đánh dấu `comparison_eligible=false`: có chạy CLI song song/đổi runner hoặc thiếu kiểm tra timeout inner loop, không dùng cho comparative claim. Phát hiện upstream separation chỉ kiểm tra terminator outer loop; bổ sung guard inner loop bằng patch một dòng có lưu provenance, áp dụng chung M2/M4.

### Phase 8–9: backend và frontend

FastAPI REST/SSE một job tại một thời điểm; import, validate, Run/Stop, JSON/CSV export. React/TypeScript/Vite build thành công, SVG giữ aspect ratio và trục y đúng. Tạo 5 tab, số liệu thực, trạng thái chưa hợp lệ đánh dấu rõ và canvas best feasible riêng. Ước lượng Industrial Impact gắn nhãn scenario, tính từ baseline/M4 cùng dataset.

### Phase 10: tích hợp

CLI mẫu thật tạo checkpoint 17 bộ trên development set_000286, validator nội bộ hợp lệ; worker phân tích web công khai của BTC cùng adapter trả valid=true, n=17. Ca synthetic mixed gồm rectangle/circle/concave tạo 14 bộ hợp lệ trong smoke; ca circle không vừa chiều rộng trả placements rỗng hợp lệ. Những số này là smoke của revision tại thời điểm chạy, không thay kết quả benchmark đã freeze.

Đã kiểm tra HTTP local và giao diện Chrome. In-app browser không attach được nên chuyển sang Chrome hiện có. Không thay đổi những tab cá nhân khác. Báo cáo kiểm thử cuối và phép đo so sánh được ghi trong BENCHMARK.md và research artifacts.

Kiểm thử UI thật: Run 6 giây trên set_000286 trả 16 bộ; Export JSON tải được và file download qua validator độc lập; Run tiếp rồi Stop giữ 23 bộ hợp lệ, UI chuyển “Đã dừng”. Đã đổi màu theo set và kiểm tra zoom viewBox 6000×1500 → 4800×1200 → reset. Không có console error trong lượt này. File chooser upload tự động bị chặn bởi quyền “Allow access to file URLs” của extension; không tự đổi quyền. Endpoint import được kiểm tra qua API; UI file chooser chưa được kiểm chứng hoàn tất.

Pilot cuối: 48 lượt = 3 development × 2 seed × 8 biến thể, 10 giây/lượt, cùng engine frozen và supervisor. M4 trung bình 19.5 bộ, M1 17.0, no-set 16.33, no-repair 19.33, no-adaptive 20.33. Scheduler adaptive chưa có lợi trong pilot này. Các output đều qua validator nội bộ, bao gồm output rỗng n=0 của M3. Raw results và hashes lưu cùng báo cáo, không kết luận SOTA.

Lệnh CLI mặc định được chạy thật với audit guard chặn API mạng Python: kết thúc sau 115.067 giây, exit 0, n=24, utilization 73.2551%, WA=2407038.369156 mm². Worker phân tích web BTC + adapter cũng trả valid=true, n=24. Guard không phải firewall OS; solve source Rust không có network API. Lượt này là smoke riêng, không trộn vào benchmark 10 giây. Cuối phiên chạy lại 20 tests (JUnit `research/tests.xml`), build TS/Vite và bootstrap kiểm tra repo/patch/build thành công.

Kiểm tra giao diện bản build cuối: Benchmark hiển thị đúng 48 lượt, bar chart từ raw metrics, CSV tải được. Industrial Impact ghép cùng dataset/seed/time limit: với M1=19 và M4=21 bộ/tấm, đơn hàng 1.000 bộ dùng 53→48 tấm, ước tính tiết kiệm 45 m²; UI gắn nhãn ước tính và tính 3.600.000 đ khi giá nhập 80.000 đ/m². Đây là kiểm tra công thức/giao diện, không phải phép đo tiết kiệm sản xuất.

## Cách tiếp tục nghiên cứu

Giữ held-out chưa chạy. Mở rộng nhiều seed/time budget sau khi pilot ổn định; tối ưu validation/serialization theo profiling; cân nhắc reusable geometry/demand cho M2/M3 để giảm overhead, và đo safety margin/near-boundary trên máy chấm. Chỉ thay engine ưu tiên sau khi có so sánh đủ đại diện; không kết luận lựa chọn tối ưu từ vài dataset.
# Bổ sung đợt DAM-Sparrow, 2026-12-06

- Đọc yêu cầu non-destructive trong attachment; audit source hiện có trước khi viết module mới. Phát hiện M4 cũ dùng Separator rút gọn và không chạy toàn bộ native exploration/compression; đóng băng B2 thay vì sửa baseline.
- Tách checkout Sparrow nguyên bản B0 và augmented fork; build original CLI bằng toolchain GNU release. Reproduction ban đầu FU seed42, native search3s hoàn tất với strip width33.110126; artifact tại `research/upgrades/original-reproduction/`, không phải điểm IU.
- Kiểm tra API upstream, release/issues/PR và paper v1. Xác nhận warm start, capped GLS và index jagua2.0 đã tồn tại. Không gán các chức năng này thành đóng góp mới.
- Viết D0 carrier với exact target quantities, native GLS/search/exploration/compression; candidate motif, demand scoring, QMC, boundary contact và local-region SA là các feature tùy chọn. E2 cache/batch chỉ ở validator độc lập theo profiling.
- Kiểm thử phát hiện và sửa f32 boundary rounding bằng rigid f64 translation và final pair gate; sửa nhầm local separation deadline làm kết thúc vòng toàn cục. Giữ raw smoke và không dùng chúng làm acceptance.
- Phát hiện OneDrive khóa atomic checkpoint replacement và lỗi cp1252 khi báo đường dẫn Unicode. Chuyển checkpoint sang numbered immutable generations ở system temp, ép UTF-8 và truyền rõ worker errors. Tăng dự phòng kết thúc/xuất file. Calibration v1/v2 có `EXCLUDED.json`; không xóa để che lỗi.
- Python project tests: 27 passed; Rust module tests: 3 passed. Giới hạn pytest discovery vào `tests/` để không vô tình chạy bộ test của các repository vendor với dependency/test-data khác.
- Đăng ký ma trận 5/15/30/60/120s, seed42/123, CPU affinity một logical processor trên mỗi P core. Benchmark chính nằm ngoài OneDrive trong lúc chạy, sau đó sao chép artifacts về project. Cold-start failures/timeouts trong ma trận chính được giữ và tính vào acceptance; không thay bằng số liệu đẹp hơn.
- Đăng ký trước confirmation suite và acceptance policy; giữ nguyên default CLI/Web App cho đến khi có quyết định dựa trên kết quả.



## 06/12/2026 — hoàn tất đợt augmentation có bảo toàn baseline

Đọc yêu cầu nâng cấp đính kèm; giữ nguyên snapshot đầu, B2 byte-for-byte, thêm B0 pristine và B1 adapter riêng, tách augmented Sparrow checkout với patch seam/telemetry/deadline. Audit paper v1, source/release/issues hiện tại, jagua 2.0, PackingSolver và ba write-up Kaggle; metadata/coverage được giữ. Profiling dẫn tới prepared original-geometry cache và native snapshot experiment; không tạo SAT-LUT lớn hoặc thay native collision engine.

Triển khai D0 exact-demand carrier với native GLS/exploration/compression, soft pair motifs/demand/decomposition, Halton/contact proposals, local-region annealing và kill switch. Sửa calibration: sai số biên f32→f64, local deadline kết thúc outer loop, OneDrive checkpoint lock, cp1252 diagnostic. Không tính các calibration superseded vào acceptance; vẫn giữ raw và lý do loại.

Hoàn thành 1.192 lượt nâng cấp: 1.002 generic, 160 certificate/control, 30 original strip. Sáu input BTC thực sự được chạy solver; 1.000 input chỉ audit metadata. Đóng băng parameters, IO selection trước IO held-out và lựa chọn default trước khi strict repeat kết thúc. Không dùng held-out để chọn lại module. Giữ các regression (E8 worst −2; IO worst −3), không bật portfolio chỉ vì mean dương. C0 một loại mảnh có bound/chứng nhận được tích hợp vào CLI/web bằng wrapper độc lập; corpus BTC nhiều loại nằm ngoài phạm vi C0.

Revalidate 1.162 JSON IU/stress, count khớp báo cáo; B0 có 17 final JSON kiểm tra strip và 13 thiếu export. Strict repeat 130 lượt đúng hạn/không lỗi, diagnostic development-v3 vẫn ghi 4 vượt hạn và 7 lỗi khởi động. Source Python được lưu ở baselines/python-study-v1 trước sửa vận hành cuối. Thêm cleanup cả cây tiến trình, unique staging/bounded retry, input-output alias guard, nonzero CLI exit trên lỗi và giữ clock qua bootstrap; không tính đây là gain thuật toán hồi tố.

46 project Python tests pass (một deprecation warning); 4 release Rust tests pass. API release trả 3 circle sets có certificate và Stop giữ 8 valid sets. CLI release mặc định chạy offline đạt 25 bộ / 76,3074% / 113,818 giây toàn lệnh ở P-core 0; đây là smoke độc lập, không dùng làm paired superiority claim. Public web worker + rigidity adapter cũng chấp nhận n=25, vẫn không phải submission checker. Frontend source không đổi; server localhost được khởi động lại với code release. Không công khai repository.


## 06/12/2026 — Nestify và Nesty

Thay giao diện theo yêu cầu: dashboard xanh lá/kem, mascot gốc người dùng, bốn menu chính, cấu hình nâng cao thu gọn, tour bốn bước, FAQ hướng dẫn, responsive mobile. Bỏ màn hình ước tính chi phí khỏi UI. Bổ sung lịch sử report/JSON nguyên byte và benchmark persistence; không sửa engine/validator/baseline.

Build TypeScript/Vite đạt. 49 tests Python đạt (một cảnh báo deprecation thư viện). Browser: chạy M4 15s trên set_000286 được 24 bộ; chạy rồi Stop trên set_000624 giữ 26 bộ, độc lập revalidate đạt. Benchmark UI M0/M4 cùng seed42/5s trên set_000624 được 10/25 bộ; CSV tải thành công. Đây là smoke chức năng, không phải nghiên cứu gain thuật toán. Desktop/mobile 390×844, tour, dataset search, zoom, màu set, reset/new-layout đã kiểm tra. Browser automation upload bị giới hạn bởi quyền extension; không tự thay quyền, không ghi là đã kiểm tra file chooser thành công.


## 06/12/2026 — Landing Page Nestify

Đọc yêu cầu mới và trực tiếp quan sát intro/comic FarmChain. Tạo background xưởng may/dữ liệu/tối ưu/kết quả/sản xuất; tích hợp Nesty gốc, palette blue-violet-cyan, intro4.4s có Skip/Escape, một hero CTA, comic năm chương, footer liên hệ do người dùng cung cấp. Cấu hình reduced-motion ngừng chuyển động. Lazy-load ảnh comic; JPEG nền tổng khoảng1.85MB.

Thêm root landing / #studio; App được giữ mounted sau lần mở đầu để browser Back/Forward không hủy SSE/trạng thái. Giữ các tab và chức năng hiện tại. Browser test desktop/mobile390×844, sticky horizontal chapter navigation, hội thoại, CTA, footer, Back/Forward khi solver đang chạy; không console error. Smoke thật set_000624/seed42/budget15s trả24 bộ trong13.58s, JSON độc lập valid. Đây là kiểm thử tích hợp, không phải so sánh thuật toán. API tests5 pass với một Starlette deprecation warning; TypeScript/Vite build pass. Không sửa backend, thuật toán, validation hoặc benchmark.


2026-12-06 final.1: isolated release; candidate locked before24 acceptance runs. Gate failed (187 vs185sets, W/T/L1/8/3), frozen B2 retained.34 tests pass;24/24 outputs pass internal validator and public BTC worker. Public Vercel frontend verified against local B2 backend, upload/events/export/cancel. Integrity manifest, reconnect and rollback included. Original229-file prototype unchanged.

2026-12-07 Industrial Decision Support: frozen B2/core/CLI hashes unchanged. Added sidecar scenario and trace APIs, rule-based geometry/planning/economics and actual-layout comparison; retained rollback archive. No broad optimization benchmark rerun.
