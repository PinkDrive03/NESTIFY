# Benchmark prototype SA-Sparrow

**Phép đo thật trên development; validator nội bộ, không phải chứng nhận checker nộp bài chính thức.**

## Điều kiện thực nghiệm

Ngày: 06/12/2026 (Asia/Saigon). 48 lượt = 3 dataset × 2 seed × 8 phương pháp; ngân sách 10 giây / lượt.
Các phương pháp chạy tuần tự trên cùng máy, cùng supervisor và validator. Runtime tính cả khởi động tiến trình Python, import scientific stack, Rust/native initialization, validation và giao tiếp. Build và tải dependency nằm ngoài timer.
Máy Windows desktop dùng chung, không CPU affinity hoặc môi trường chấm chuyên dụng; có nhiễu scheduling/background apps. Không diễn giải các chênh lệch nhỏ như có ý nghĩa thống kê.
Phần cứng: 12th Gen Intel(R) Core(TM) i5-12450H; 12 logical CPUs; Windows-11-10.0.26300-SP0. Sparrow/M4 dùng một separator worker. PackingSolver dùng binding/version và seed limitation đã ghi trong RESEARCH.md.

## Số bộ hoàn chỉnh từng lượt

| Dataset | Seed | M0 | M1 | M2 | M3 | M4 | no-set | no-repair | no-adaptive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| set_000286.json | 42 | 8 | 19 | 7 | 0 | 21 | 15 | 21 | 22 |
| set_000286.json | 123 | 8 | 19 | 7 | 0 | 21 | 15 | 20 | 22 |
| set_000324.json | 42 | 11 | 12 | 11 | 0 | 15 | 14 | 15 | 15 |
| set_000324.json | 123 | 11 | 12 | 9 | 0 | 14 | 14 | 14 | 15 |
| set_000624.json | 42 | 10 | 20 | 7 | 0 | 23 | 20 | 23 | 24 |
| set_000624.json | 123 | 10 | 20 | 6 | 0 | 23 | 20 | 23 | 24 |

## Các chỉ số tổng hợp

| Method | Sets trung bình | Sử dụng vải | WA trung bình (m²) | Runtime trung bình (s) | Runtime max (s) | Validity nội bộ | Gap tới U |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 9.67 | 34.77% | 5.871 | 1.772 | 2.087 | 100.0% | 64.68% |
| M1 | 17.00 | 56.96% | 3.873 | 4.594 | 5.765 | 100.0% | 42.11% |
| M2 | 7.83 | 28.88% | 6.401 | 9.036 | 9.175 | 100.0% | 70.64% |
| M3 | 0.00 | 0.00% | 9.000 | 8.945 | 9.017 | 100.0% | 100.00% |
| M4 | 19.50 | 65.74% | 3.084 | 9.002 | 9.053 | 100.0% | 33.20% |
| no-set | 16.33 | 56.02% | 3.958 | 9.193 | 9.397 | 100.0% | 43.11% |
| no-repair | 19.33 | 65.23% | 3.129 | 9.078 | 9.307 | 100.0% | 33.73% |
| no-adaptive | 20.33 | 68.48% | 2.837 | 9.047 | 9.318 | 100.0% | 30.42% |

## Ablation và diễn giải

- M4 so với M0: chênh trung bình +9.83 bộ; thắng/hòa/thua 6/0/0 trên 6 cặp cùng dataset/seed.
- M4 so với M1: chênh trung bình +2.50 bộ; thắng/hòa/thua 6/0/0 trên 6 cặp cùng dataset/seed.
- M4 so với M2: chênh trung bình +11.67 bộ; thắng/hòa/thua 6/0/0 trên 6 cặp cùng dataset/seed.
- M4 so với M3: chênh trung bình +19.50 bộ; thắng/hòa/thua 6/0/0 trên 6 cặp cùng dataset/seed.
- M4 so với no-set: chênh trung bình +3.17 bộ; thắng/hòa/thua 5/1/0 trên 6 cặp cùng dataset/seed.
- M4 so với no-repair: chênh trung bình +0.17 bộ; thắng/hòa/thua 1/5/0 trên 6 cặp cùng dataset/seed.
- M4 so với no-adaptive: chênh trung bình -0.83 bộ; thắng/hòa/thua 0/1/5 trên 6 cặp cùng dataset/seed.

Trong pilot này, no-adaptive có số bộ trung bình cao hơn full M4. Vì vậy chưa có bằng chứng scheduler adaptive cải thiện chất lượng; đây là hạn chế thực nghiệm cần cải tiến tiếp, không che bằng số liệu trung bình chọn lọc.
Các ablation giải cùng fixed-container complete-set problem và dùng chung validator; xem ALGORITHM.md để biết cơ chế bị tắt. Lợi ích của mỗi cơ chế cần đánh giá trên nhiều instance, seed và ngân sách hơn; không kết luận tính mới hoặc vượt state-of-the-art từ pilot này.
M3 có thể trả output rỗng hợp lệ nếu không tạo kịp target đầu tiên trong thời gian cho phép. Đây là kết quả n=0 đã đo, không phải dữ liệu thiếu; việc đó chưa chứng minh thuật toán PackingSolver không phù hợp. Native geometry/continuous-rotation và setup costs trong adapter cần profiling riêng trước khi so sánh ở ngân sách dài.
Validity rate gồm output rỗng (n=0) theo đúng đề. Do đó đọc đồng thời số bộ, không xem 100% validity là 100% thành công xếp được bộ.
Area upper bound U không tính khe cắt; optimality gap trong bảng là khoảng cách tới bound lỏng này, không phải gap tới optimum đã biết.

## Tái lập và bằng chứng

- Raw: `research/benchmarks/pilot-final/results.json`, `results.csv`, từng file method/seed gồm solution, metrics, events.
- `environment.json` ghi phần cứng, seed, time limit, source hashes và engine binary hash. `summary.csv` và `complete-sets.csv` là tổng hợp bằng Pandas từ các phép đo này.
- Split cố định seed 20261206: 600 development, 200 validation, 200 held-out. Chỉ 3 file đầu development được dùng trong pilot. Không benchmark/tune held-out.
- `smoke` và `pilot-v1` là chẩn đoán `comparison_eligible=false`, bị loại khỏi UI comparative results và kết luận.
- Kết quả public web worker + adapter nằm riêng ở `research/web-checker-sample.json`; không thay checker chung của pilot.
- Tests và kiểm thử UI/CLI được ghi trong `research/verification.json`.

Lệnh thực tế:

```text
.venv/Scripts/python.exe scripts/benchmark.py --count 3 --time-limit 10 --seeds 42,123 --output research/benchmarks/pilot-final
.venv/Scripts/python.exe scripts/report_benchmark.py research/benchmarks/pilot-final
```

## Kiểm tra riêng CLI mặc định 120 giây

Trên development `set_000286.json`, `python solver.py input.json output.json` đạt 24 bộ, utilization 73.26%, WA 2.407038 m²; wall time toàn lệnh 115.067 giây, exit code 0. Đây là một lượt smoke ngân sách dài, không gộp vào bảng so sánh 10 giây.
Có Python audit guard chặn connect/DNS/urllib trong các tiến trình Python; binary Rust được kiểm tra source không chứa network API. Guard này không phải firewall hệ điều hành.
Lời giải 24 bộ qua validator nội bộ và public web worker + rigidity adapter (`research/web-checker-default-cli.json`). Vẫn không phải chứng nhận submission checker chính thức. Thời gian này chỉ xác nhận trên máy local hiện tại.


## Đợt nâng cấp DAM-Sparrow — dữ liệu hoàn tất

Đã đo **1.192 lượt nâng cấp**: 1.002 lượt IU/stress/ablation/IO/primary, 160 lượt certificate/control và 30 lượt Sparrow nguyên bản theo objective strip. Có sáu input BTC khác nhau được chạy solver; audit cấu trúc toàn bộ 1.000 input không được gọi là benchmark solver 1.000 case. Các ngân sách 5/15/30/60/120 giây, seed 42/123 và affinity phần cứng nằm trong manifest từng study. 72 lượt leave-one-out dùng 15/30 giây. Không tinh chỉnh theo held-out.

Tổng hợp tái tạo từ raw: [SUMMARY.md](research/upgrades/benchmarks/SUMMARY.md), [final-evidence.json](research/upgrades/final-evidence.json), [evidence-summary.json](research/upgrades/evidence-summary.json). Mỗi study có REPORT.md, summary.csv, paired.csv, seed-variance.csv và verification.json; các study BTC có thêm phân nhóm hình học/độ lặp và coverage. Raw JSON, telemetry, log lỗi và source/binary hashes đều được giữ.

| Study | Lượt | JSON không hợp lệ | Vượt ngân sách | Lỗi worker |
|---|---:|---:|---:|---:|
| development-v3 | 260 | 0 | 4 | 7 |
| validation-v1 | 80 | 0 | 0 | 0 |
| stress-v1 | 160 | 0 | 0 | 0 |
| held-out-v1 | 40 | 0 | 0 | 0 |
| ablations-v1 | 72 | 0 | 0 | 0 |
| io-development-v1 | 80 | 0 | 0 | 0 |
| io-validation-v1 | 30 | 0 | 0 | 0 |
| io-stress-v1 | 120 | 0 | 0 | 0 |
| io-held_out-v1 | 30 | 0 | 0 | 0 |
| strict-primary-v1 | 130 | 0 | 0 | 0 |

Bảng này gồm output rỗng hợp lệ n=0. Bốn lần vượt giờ và bảy lỗi khởi động của development-v3 vẫn hiển thị; không gộp chúng thành tuyên bố toàn bộ solver luôn thành công. Ma trận strict-primary-v1 có 130 lượt với thời gian bắt đầu trước launch tiến trình, tất cả output hợp lệ và đúng ngân sách. Hai ma trận development-v3/validation-v1 dùng mốc Python statement nên chỉ giữ vai trò diagnostic, không đổi nhãn hồi tố thành startup-inclusive.

Trong strict repeat tại 120 giây trên set_000286, B1/B2/D0 trung bình 24 bộ, E2 và full E8-trial 24,5; E4 25. Mỗi phương pháp chỉ có hai seed tại ngân sách này. E8-trial lại giảm trung bình 0,5 bộ ở 5 giây, còn diagnostic validation có ca giảm 2 bộ; không đủ điều kiện thay mặc định. IO0/IO1 bị loại trước khi chạy held-out do development không cải thiện trung bình và stress có ca giảm 3 bộ. Xem [MODULE_ACCEPTANCE_REPORT.md](MODULE_ACCEPTANCE_REPORT.md) và [REGRESSION_REPORT.md](REGRESSION_REPORT.md).

C0 có 80 lượt prototype/control trên P-core 0 và 80 lượt CLI thật/control trên E-core 8, gồm bốn ca exact-fit độc lập × năm ngân sách × hai seed. Mọi output đều được kiểm tra lại và đúng hạn. So sánh thời gian trong từng study; không so tốc độ chéo hai phân bổ CPU. Ba ca container nhỏ là kiểm thử hình học, không phải test BTC. Ca circle-fabric-line dùng đúng vải 6000×1500. Chỉ chấp nhận nhánh có construction đạt cận chứng minh và validator gốc; các input khác vẫn tìm kiếm native.

B0 có 17 final JSON qua kiểm tra strip và 13 lần thiếu final export trước watchdog. Log cho thấy một số lời giải trung gian khả thi; thiếu JSON không chứng minh thuật toán không tìm được bố trí. Width của B0 không quy đổi thành số bộ IU. PackingSolver B3 đã chạy thật với adapter tương đương; setup/search và binding không expose seed vẫn là hạn chế của phép so sánh, không kết luận PackingSolver nói chung yếu hơn.

Sau benchmark, source Python được lưu ở baselines/python-study-v1 trước các sửa lỗi xử lý tiến trình/ghi file/exit status. Các sửa vận hành của release không được cộng vào lợi ích thuật toán của số liệu cũ. Baseline native B2 và D0-v3 vẫn nguyên hash. Bản kê source nâng cấp riêng không ghi đè snapshot đợt đầu.

Kiểm thử CLI release riêng: **25 bộ, 76.31% utilization, 113.82 giây toàn lệnh**, exit 0 trên set_000286 ở một P core, với Python offline audit guard. JSON qua validator nội bộ và worker web công khai BTC; chưa phải chứng nhận checker nộp bài. Đây là smoke sau sửa vận hành, không phải so sánh tăng chất lượng với lượt lịch sử khác phần cứng/ngân sách engine.
