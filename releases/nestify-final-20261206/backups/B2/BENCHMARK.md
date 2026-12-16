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
