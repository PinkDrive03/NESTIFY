# Nghiên cứu nguồn và yêu cầu BTC

Ngày truy cập: **06/12/2026, Asia/Saigon**. Hash commit có trong `research/dataset-audit.json`; bản tải và text trích xuất ở `research/sources/` trên máy hiện tại. Thư mục nguồn tải không được tự công khai hoặc coi là mã tự viết.

## Nguồn chính thức và khả năng truy cập

| Nguồn | Kết quả |
|---|---|
| [Thư mục BTC](https://drive.google.com/drive/folders/1qbiFZDVQR2JTLp1Ldg--HhynToMFABuj) | Đọc được qua HTTP; xác nhận ba tài liệu được liên kết |
| [Đề thi](https://drive.google.com/file/d/1njmnKPSuhtUYkZwaulVTtCOkXdtalkSG/view) | Tải được DOCX 3.49 MB; đọc toàn bộ text OOXML |
| [Thể lệ](https://drive.google.com/file/d/1jIezSsPTNhp5ivj2uzhcDu2BRN-9w39J/view) | Tải DOCX, đọc đủ 36 điều và bảng; không diễn giải các viện dẫn pháp luật thành tư vấn pháp lý |
| [Hồ sơ đăng ký](https://drive.google.com/file/d/1MsSBKgikpohKFWonOSFVT1WQr196bjm5/view) | File Word `.doc` dạng OLE; đọc WordDocument/1Table piece table, gồm mẫu S1, thông tin đội và B1–B6 |
| [Dataset](https://github.com/miqua2308/ITHackathon) | Clone, đọc README, parse và kiểm tra hình học đủ 1.000 file |
| [Demo / checker web](https://it-hackathon-2026.vercel.app/) | Tải HTML/JS và worker phân tích công khai; xem giới hạn bên dưới |

Công cụ web tổng quát ban đầu không mở được Drive/demo. HTTP download trong môi trường local đã truy cập được; không còn nguồn chính nào phải suy đoán từ prompt. Không render lại layout các tài liệu chỉ đọc; nội dung đã được trích xuất trực tiếp từ cấu trúc Word, không sửa tài liệu nguồn.

## Những gì xác minh từ đề

Input là `{L,W,pieces:[{id,quantity,vertices} hoặc {id,quantity,radius}]}`. Polygon đơn không lỗ, CCW, 3–256 đỉnh; circle bán kính nguyên >=1. Không có trường `type` bắt buộc. Output `{placements:[{set_id,piece_id,vertices} hoặc {set_id,piece_id,center}]}`; không cần nộp góc xoay.

Checker fit phép quay + dời từ đúng thứ tự đỉnh, residual tối đa 1e-6 mm; dùng bản fit từ đỉnh gốc cho biên và khe. Khe đúng 1 mm hợp lệ, chạm biên vải được phép. Một bộ thiếu quantity hoặc một vi phạm bất kỳ khiến toàn output không hợp lệ. Output rỗng hợp lệ, n=0. WA chênh dưới 0.01 mm² được xem như bằng nhau; thời gian là tie-break, cách đo chính thức chưa được tài liệu này xác định đầy đủ.

Audit dữ liệu thực tế: 6–16 loại, 9–40 mảnh/bộ, 4–96 đỉnh, không có circle. README khớp audit. Một số mô tả khoảng số đỉnh và số mảnh trong phần diễn giải của đề khác dữ liệu thực tế; triển khai dựa trên schema/ràng buộc tổng quát và file gốc, không dựa trên các khoảng mô tả này.

## Thể lệ và prototype trước cuộc thi

Điều 9.1 yêu cầu mã sản phẩm chung kết được viết trong khoảng thi và repository mới sau công bố đề. Điều 9.2 có điều kiện riêng cho mã đội tự viết trước cuộc thi: phải công khai trước khai mạc và khai báo; phần đó không tính điểm sáng tạo/kỹ thuật. Điều 10 yêu cầu khai báo công cụ AI và tự kiểm tra, hiểu mã. Điều 22 yêu cầu khai báo mã có sẵn/mã mở và giấy phép.

Prototype này được phát triển trước cuộc thi và **chưa được công khai**, theo chỉ thị người dùng. Manifest/hash local phục vụ khai báo nguồn gốc; không thay thế điều kiện công khai hay xác nhận chấp thuận của BTC. Không xem prototype là bài chung kết sẵn để nộp. Lịch trong tài liệu cũng có chỗ ghi “24 giờ” nhưng các mốc giờ không hoàn toàn khớp; dùng thông báo cuối của BTC cho triển khai thi thực tế.

Hồ sơ S1 yêu cầu tổng quan nghiên cứu B1, ý tưởng/tính mới B2, kết quả sơ khởi B3, tham khảo B4, phương pháp/kế hoạch B5 và sản phẩm B6. Các báo cáo trong repo cung cấp bằng chứng cho phần nghiên cứu sơ khởi, chưa điền thông tin cá nhân hay gửi hồ sơ thay đội.

## Sparrow

[Repository](https://github.com/JeroenGar/sparrow), commit `6186a79ecc33ba74a4b559b74eb68910c830e073`, MIT; Cargo khai báo Sparrow 0.3.0, Rust 1.90+, jagua-rs 2.0.0. README có dòng đề cập phiên bản jagua cũ; chọn Cargo/source đã clone làm nguồn API thực tế.

Sparrow giải strip packing với số item cố định, biến thiên chiều dài. Nó phân rã thành chuỗi feasibility, dùng overlap proxy, penalty scaling theo hình, GLS weight updates, sampling toàn container/focused và continuous coordinate descent. Exploration thu hẹp strip và disruptive swaps; compression tinh chỉnh shrink step. Separator có nhiều worker, chọn kết quả loss tốt nhất. SA dùng một worker để giảm biến động và tránh so sánh khác số luồng.

Giới hạn cho đề: không tự tối ưu n bộ; cần wrapper đặt đúng n×quantity trong rectangle cố định. Nội bộ f32 không đáp ứng trực tiếp ngưỡng rigidity f64; không được xuất đỉnh đã sửa/simplify. Constructor của bản gốc không nhận deadline ở mọi bước và vòng separation trong thiếu kiểm tra timeout. Patch thêm guard timeout được lưu riêng, không tuyên bố đây là cải tiến chất lượng packing.

M2 gọi constructor/strip optimizer kế thừa cho các target bộ cố định; không dùng set-insertion warm start, targeted repair hay scheduler M4. Do conversion và time guard, đây là baseline adapter, không phải sao chép nguyên các thí nghiệm strip packing của paper.

## jagua-rs

[Repository](https://github.com/JeroenGar/jagua-rs), commit `c698d366f470ff22c0f90dc1ff6382ec901d5c2c`, MPL-2.0, version 2.0.0. Source hiện tại hỗ trợ polygon/rectangle cho item; enum input không có native circle. `Circle` tồn tại ở các phép primitive/surrogate nhưng không đồng nghĩa hỗ trợ circle item đầu vào.

`with_min_item_separation` inflate item và deflate container bằng nửa khoảng cách. Điều này cũng tạo inset ở mép, bảo thủ so với BTC. SA dùng 1.06 mm và không simplify/close concavity trong adapter. Circle chuyển sang polygon ngoại tiếp; output/validator vẫn dùng circle gốc. Source hiện tại dùng `HazardIndex` với mảng bbox sắp theo x_min, chunk 64 và narrow-phase edge chains; không gọi đây là quadtree chỉ vì các phiên bản paper cũ có thể dùng cơ chế khác.

MPL áp dụng ở cấp file của jagua, cần giữ license/source availability theo giấy phép khi phân phối. Source jagua không bị sửa trong phiên này.

## PackingSolver

[Repository](https://github.com/fontanf/packingsolver), commit nghiên cứu `89be6988c37f97c2e0c7b2dbb79266fd9149d0ff`, MIT. Bộ solver C++ gồm nhiều problem type; irregular hỗ trợ polygon/circular arcs, continuous rotation, no mirror khi cấu hình, spacing và feasibility. Có tree search, các biến thể search và local-search tùy build/binding.

Prototype cài wheel **packingsolver 0.1.1411**, không khẳng định wheel tương đương commit HEAD đã đọc. API wheel thiếu một số option trong source mới; adapter chỉ dùng option thực có. `SolutionItem.bl_corner` thực tế được cộng như translation sau rotation của tọa độ gốc; conversion được đối chiếu `solution.cpp`, không suy diễn từ tên biến.

M3 dùng feasibility target n, một bin, copies=n×quantity, spacing 1.0001, rotations (0,360,false). Full solution mới được export; không tận dụng lời giải partial knapsack để giả n. Binding không expose seed trong OptimizeParameters, nên chưa đảm bảo tái lập seed cho M3. Chi phí tiền xử lý/khởi tạo và search cho polygon phức tạp có thể lớn; cần đọc phép đo, không kết luận PackingSolver yếu hơn từ vài lượt ngân sách ngắn.

## Bài báo

[Gardeyn, Vanden Berghe, Wauters, arXiv:2509.13329v4](https://arxiv.org/html/2509.13329v4), bản sửa 06/10/2026; đã tải toàn văn HTML và đọc các phần định nghĩa, collision quantification, sampling/coordinate descent, GLS separation, exploration/compression, experiments và limitations/future research.

Thiết kế SA lấy feasibility decomposition, continuous search và separation của Sparrow làm nền. Đóng góp được triển khai riêng ở mức orchestration: tăng nguyên bộ bằng warm start, failure-driven perturbation từ collision graph, operator rewards và ngân sách theo stagnation. Đây là cơ chế prototype cần ablation, không phải bằng chứng tính mới tuyệt đối trong toàn bộ literature.

Paper báo kết quả trên strip packing, nhiều ngân sách dài hơn và benchmark khác. Không chuyển các kết luận state-of-the-art trong paper thành tuyên bố cho SA hoặc cho fixed-size set nesting.

## Checker BTC: phạm vi xác nhận

Dataset repo chỉ có README và `train/`, không có CLI checker. Website công khai asset `layoutAnalysis.worker-ClhI_8TV.js`, SHA-256 `707eb94db130da8a1c61be21bbfdb58a635995837cc1f74e9ec36fbf0e9707a2`.

`scripts/check_btc_web.mjs` chạy nguyên worker này trong Node VM, đưa placements qua adapter rigid fit/centroid-radius giống hệ tọa độ UI. Kết quả mẫu 17 bộ trả valid=true; bằng chứng ở `research/web-checker-sample.json`.

Worker nhận model UI có transformation, không trực tiếp nhận JSON submission gốc. Vì adapter rigidity nằm ngoài worker và không có CLI checker nộp bài được công bố trong dataset, **không gắn nhãn “official submission checker passed”**. Benchmark chính dùng validator nội bộ thống nhất; cross-check web là bằng chứng bổ sung có phạm vi rõ ràng.


## Audit nâng cấp và bằng chứng mới

Yêu cầu augmentation được nghiên cứu riêng theo paper v1 (đặc biệt Sections 4–10, 11.3, 12) và source hiện tại, không mặc định hạn chế của paper còn tồn tại. [SPARROW_LIMITATION_AUDIT.md](SPARROW_LIMITATION_AUDIT.md) phân biệt warm-start/capped GLS/indexing đã có upstream với vấn đề của adapter cũ; [RESEARCH_REFERENCES.md](RESEARCH_REFERENCES.md) ghi truy cập tài liệu, Kaggle indexed primary text và phần toàn văn Elkeran không truy cập được. Không sao chép code Kaggle hay layout nộp bài.

Kết quả mới, ablation, phân nhóm, lỗi/timeout và clock scope nằm trong BENCHMARK.md cùng raw study folders. Không có bằng chứng đủ mạnh để nhận các module motif/search làm mặc định; C0 chỉ giải sớm khi đạt bound có chứng minh và qua validator. Đây là đóng góp triển khai/đánh giá có điều kiện, không phải tuyên bố định lý mới hoặc vượt SOTA. Chưa tìm thấy executable submission checker chính thức để xác nhận lời giải như bài nộp.
