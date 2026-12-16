# Khai báo sử dụng AI và mã trước cuộc thi

## Phạm vi

Ngày phát triển: **06/12/2026, múi giờ Asia/Saigon**, trước kỳ chung kết theo tài liệu BTC đã đọc. Công cụ: **OpenAI Codex, tác nhân dựa trên GPT-6**, chạy trong ứng dụng desktop. Mục đích: hỗ trợ nghiên cứu nguồn công khai, lập kiến trúc, viết và sửa Rust/Python/TypeScript/CSS, dựng tests, thực thi solver/benchmark và soạn tài liệu.

Đây là prototype nghiên cứu theo yêu cầu người dùng, không phải bài nộp chung kết. Không gửi thông tin đội, dữ liệu cá nhân, hồ sơ đăng ký, email hay tin nhắn tới BTC. Không công khai repository hoặc website. Các nguồn BTC và upstream được truy cập trong giai đoạn chuẩn bị; đường chạy solve offline không truy cập Internet.

## Phân định tác giả và nguồn

- Thuật toán kế thừa: Sparrow continuous placement search, GLS separation, overlap quantification, strip optimization; jagua-rs geometry/collision/index; PackingSolver native algorithms.
- Mã AI hỗ trợ phát triển riêng: schema adapter và f64 reconstruction, set-aware incremental feasibility, graph-driven repair wrapper, scheduler, validator độc lập, CLI watchdog, API/UI, tests, benchmark harness và tài liệu.
- Dữ liệu thử: 1.000 input gốc BTC được audit; pilot đầu chỉ benchmark development, đợt nâng cấp bổ sung validation và held-out xác nhận với lựa chọn cấu hình đã khóa trước. `examples/` là ca tổng hợp có gắn nguồn synthetic trong tài liệu, không dùng thay kết quả dataset BTC.
- Kết quả báo cáo: từ chạy chương trình thật; không sao chép số liệu paper hoặc tạo số giả.

Đội phải tự đọc, hiểu, kiểm tra và giải thích được mọi mã do AI hỗ trợ. Các cơ chế tự phát triển chưa được xác lập tính mới học thuật trên toàn bộ literature, và chưa có bằng chứng vượt state-of-the-art.

## Bản kê trước cuộc thi

```powershell
.venv/Scripts/python.exe scripts/upgrade_source_manifest.py
```

Snapshot ban đầu đã nằm ở `research/precontest/manifest.json` và `source-snapshot.zip`; không ghi đè chúng. Lệnh trên tạo bundle nâng cấp riêng dưới `research/upgrades/precontest/`, ghi đường dẫn và SHA-256 source/tài liệu hiện tại. Các clone third-party có commit hash riêng; patch upstream được lưu cùng mã. Archive được giữ local, không publish.

Manifest là chứng cứ nội bộ về byte snapshot, không phải chứng nhận thời gian độc lập, không thay Git history trong kỳ thi và không làm mã trước cuộc thi đủ điều kiện nộp tự động. Theo Điều 9.2, điều kiện công khai và khai báo mã có sẵn phải được đội xử lý trước khi dùng ở chung kết; prototype hiện chưa đáp ứng điều kiện công khai vì người dùng yêu cầu giữ local.

## Kiểm chứng cần giữ khi khai báo

Giữ tài liệu nguồn, commit dependency, patch timeout, requirements/lockfiles, dataset split, raw benchmark JSON/CSV, môi trường phần cứng, báo cáo tests và phân biệt checker nội bộ / web worker / submission checker. Không mô tả worker web là chứng nhận checker nộp bài.

## Đợt nâng cấp DAM-Sparrow — 06/12/2026

Theo yêu cầu bổ sung Non-destructive Sparrow Augmentation, Codex hỗ trợ audit lại upstream/paper v1, viết carrier và các candidate/operator có feature flag, prepared geometry cache, IPC acknowledgement, archive nhiều thế hệ, watchdog và benchmark đối chứng. Không có sub-agent, mô hình học sâu hay OR-Tools được thêm vào. Không công khai source hoặc gửi bài thi.

B2 đóng băng trước khi thay đổi. B0 checkout nguyên bản độc lập; B1 là adapter riêng. Patch augmentation MIT, source first-party, dependency versions và hash binary được lưu riêng dưới `research/upgrades/provenance/`. Archive `research/precontest/` của đợt đầu được giữ nguyên; snapshot nâng cấp có đường dẫn riêng và không ghi đè bằng chứng cũ.

Tham khảo Kaggle ban đầu bị chặn bởi JavaScript shell, sau đó đọc được indexed primary text của cả ba bài qua web search. Code được viết độc lập; không sử dụng CSV/đáp án có sẵn, không nhận diện dataset để xuất layout dựng trước. Kết quả thử lỗi được giữ và gắn lý do loại khỏi acceptance. Các lượt benchmark confirmation/held-out được đăng ký trước; kết quả held-out không dùng sửa tham số.

Các module tìm kiếm mới giữ ở chế độ opt-in; chỉ C0 được chấp nhận có điều kiện theo `MODULE_ACCEPTANCE_REPORT.md`, và không áp dụng cho corpus BTC nhiều loại mảnh đã audit. Tên DAM-Sparrow không hàm ý vượt Sparrow, vượt state of the art hoặc đủ điều kiện dùng mã trước cuộc thi ở chung kết.


Đã chạy 1.192 lượt nghiên cứu nâng cấp có raw artifacts, trên sáu input BTC khác nhau cùng dữ liệu stress/international, không tạo số liệu đại diện cho 1.000 input. Source Python phục vụ đối chứng được chụp riêng trước sửa vận hành cuối; lỗi/timeout và khác biệt clock được khai báo. Release có 46 Python + 4 Rust tests. Bản kê nâng cấp riêng dùng `scripts/upgrade_source_manifest.py`; không chạy lại công cụ cũ để ghi đè snapshot đợt đầu. Không có chứng nhận thời gian độc lập hoặc hành động công khai mã.


## Đợt giao diện Nestify — 06/12/2026

Theo yêu cầu người dùng, Codex thiết kế lại React/CSS, đổi thương hiệu thành Nestify, slogan Maximum Fit - Minimum Waste, tích hợp sáu PNG Nesty do người dùng cung cấp và hướng dẫn tương tác. Tham chiếu bố cục/màu sắc từ trang công khai https://farmchain-pi.vercel.app/; không sao chép mã, logo hay ảnh của trang đó. Sáu PNG được sao chép nguyên byte, có hash tại research/ui/mascot-assets.json; không tạo ảnh AI mới trong đợt này. Nesty trong app là FAQ/tour có kịch bản.

Thêm API đọc lịch sử và lưu benchmark qua restart; kiểm thử real solver/browser, 49 tests Python. Engine Rust, validator và baseline không sửa. Snapshot UI được lưu riêng trong research/ui, không ghi đè snapshot nghiên cứu trước đó. Không publish hoặc dùng thêm sub-agent.


## Landing Page Nestify — 06/12/2026

Người dùng yêu cầu tham khảo trực tiếp intro/comic của FarmChain. Codex quan sát trang công khai bằng browser, viết lại giao diện React/CSS độc lập: background toàn màn hình, logo từ mờ đến rõ, slogan theo sau, chuyển hero; năm chương comic cùng sticky navigation và speech bubbles xuất hiện lần lượt. Không sao chép mã, logo, ảnh FarmChain. Không đăng nhập, gửi thông tin liên hệ hoặc publish.

Dùng built-in ImageGen tạo năm background, không tạo hoặc sửa mascot. Prompts tại research/landing/image-prompts.json; ảnh ứng dụng tại frontend/public/landing/*.jpg. Bản gốc do công cụ tạo vẫn giữ ở thư mục generated_images; JPEG chỉ nén định dạng để phục vụ web. Sáu PNG Nesty giữ nguyên byte. Palette lấy mẫu pixel từ Nesty rồi chọn cobalt/violet/cyan/yellow. Hình comic được ghi là minh họa, không giả làm kết quả optimization.

Thay đổi chỉ frontend và tài liệu/artifact liên quan; backend, Rust engine, validator, baseline và benchmark giữ nguyên. UI smoke chạy solver thật rồi độc lập validate JSON; không dùng kết quả đó để tuyên bố gain thuật toán. Không dùng sub-agent.


Final release2026-12-06: AI assisted isolated candidate changes, fault recovery, release tests, packaging and Vercel/local gateway integration. Actual measured candidate lost its release gate; B2 remains default. No fabricated benchmark data or automatic repository publication.

Industrial Decision Support2026-12-07: AI assisted development only. Runtime recommendations are deterministic geometry/accounting rules over real input, validated results and explicit user assumptions. No LLM/network AI calls, fabricated incumbents or automatic performance claims.
