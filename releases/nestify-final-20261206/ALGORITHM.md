# SA-Sparrow: thuật toán prototype

Phần chính dưới đây mô tả engine SA ban đầu, được giữ nguyên ở B2. Chi tiết carrier native đầy đủ và module nghiên cứu nằm trong [ALGORITHM_UPGRADES.md](ALGORITHM_UPGRADES.md); quyết định bật/tắt theo [MODULE_ACCEPTANCE_REPORT.md](MODULE_ACCEPTANCE_REPORT.md). CLI/worker mặc định bổ sung C0 có điều kiện qua `production.py`: chỉ trả bố trí đạt cận trên đã chứng minh sau khi kiểm tra hình học gốc và serialization, nếu không sẽ tiếp tục engine SA. C0 không thu hẹp miền xoay hoặc thay đổi native sampling.

## Bài toán và bound

Vải cố định L×W, diện tích một bộ A_set = Σ quantity_i × area_i. Tối đa hóa số bộ hoàn chỉnh n tương đương tối thiểu WA=L×W−nA_set. Upper bound thuần diện tích U=floor(LW/A_set); không có khe/border trong U nên U thường không đạt được.

Không áp dụng recognition theo tên file, hash, instance ID hoặc bảng bố cục dựng sẵn. Seed chỉ điều khiển sampling. Hash dataset chỉ dùng trong audit/manifest, không đi vào engine.

## Tiền xử lý

Python xác minh schema và polygon đơn CCW, quantity, count/type limits, số hữu hạn; tính diện tích, trọng tâm diện tích, bbox và convexity. Giữ nguyên đỉnh gốc trong input. Rust tính lại diện tích để bound và chuyển hình sang jagua.

Hình tròn được search bằng polygon ngoại tiếp 96 đỉnh, bán kính dựng `r/cos(pi/96)+0.003`. Không dùng polygon nội tiếp vì sẽ bỏ lọt va chạm của circle thật. Clearance search 1.06 mm chừa sai số f32; container bị inset khoảng 0.53 mm do cơ chế import thư viện.

## Incumbent và tăng bộ

M0 shelf packing theo bbox tạo incumbent đầu tiên nhanh. Mỗi bộ được commit atomically; thử thất bại thì loại toàn bộ mảnh của lần thêm đó. Các mảnh có thể nằm ở các shelf và xen giữa những bộ khác.

M4 nạp incumbent vào `SPProblem`, giữ rectangle 6000×1500. Sau đó lần lượt thử n+1 bộ, ưu tiên mảnh diện tích lớn. Các mảnh đã đặt được giữ làm warm start. Mỗi mảnh mới tìm vị trí bằng sampling + coordinate descent của Sparrow, dùng collision detector jagua. Khi không tìm được vị trí sạch, đặt seed trong container dù có chồng lấn và gọi separation.

Một target chỉ thành best khi đủ mọi demand của n+1 bộ và không collision. Python validator là gate thứ hai; nếu reject thì incumbent hợp lệ trước đó không mất. Gán set_id sau search theo từng nhóm quantity của mỗi piece type, nên không ràng buộc các mảnh một bộ phải gần nhau.

## Separation và rotation kế thừa

Sparrow ước lượng overlap bằng surrogate/shape loss, giữ pairwise collision matrix và weights cho GLS. Sampling toàn container/focused cộng coordinate descent tinh chỉnh liên tục cả translation và góc; tập góc seed ban đầu hữu hạn không giới hạn miền góc cuối.

Không lật: `reflection_axes` rỗng, transform tạo với reflected=false, M3 rotations mirror=false. Export áp dụng sin/cos f64 trực tiếp lên tọa độ gốc. Kết quả bị mirror, scale, thiếu đỉnh hoặc đổi thứ tự bị validator từ chối.

## Failure-aware repair

Collision tracker cung cấp loss từng mảnh và ma trận loss từng cặp. Sau một target thất bại:

1. Xếp mảnh theo loss để xác định bottleneck.
2. Chọn operator bằng roulette sampling với score học từ loss reduction.
3. Perturb nhóm nhỏ, thường 6 mảnh, tăng tới 12 khi stagnation cao.
4. Gọi separation lại, chỉ nhận target khi loss bằng 0 và collision-free.

Ba neighborhood hiện có: nhóm bottleneck loss lớn; nhóm blocking neighbours của bottleneck từ collision graph; tinh chỉnh ngẫu nhiên góc liên tục quanh pose hiện tại. Chọn lại vị trí hoặc góc là bước destroy; separator tái bố trí là repair. Không giả vờ đã triển khai một dense-region optimizer độc lập ngoài các nhóm loss/graph này.

Reward score sử dụng EMA: 0.8×score + 0.2×(1+5×relative_positive_loss_reduction). Đây là credit assignment theo loss, chưa phải reward trực tiếp theo n/time; benchmark ablation cần đánh giá giới hạn đó. Sau vài lần thất bại, compact tối đa 12 mảnh của incumbent bằng remove + LBF search; move thất bại được rollback.

## Adaptive allocation

Deadline chung; luôn giữ best feasible. Ngân sách separation cục bộ tăng từ 0.25 giây theo stagnation và chặn ở 4 giây, đồng thời giới hạn bởi thời gian còn lại. Stagnation cũng tăng kích thước perturbation. Khả năng dừng được bổ sung tại vòng inner separation bằng patch đã ghi nguồn.

Giới hạn: sampling/move nội bộ vẫn là đơn vị không thể ngắt tức thì, nên Rust terminator chưa đủ để chứng minh hard real-time. Python CLI parent có watchdog process tree; sau khi kill, giữ output checkpoint hoàn chỉnh đã kiểm tra. Không chạy network ở solve path.

## Validator độc lập

Với các đỉnh P,Q theo thứ tự, fit phép quay số phức từ các điểm trừ trung bình; chỉ chấp nhận residual mỗi đỉnh <=1e-6. Fit chỉ gồm rotation có determinant +1 và translation, nên không chấp nhận reflection hoặc scale. Geometry checks dùng fitted original, tương ứng mô tả BTC.

Biên lấy min/max đỉnh; circle lấy center±radius. Khoảng cách polygon/polygon dùng Shapely/GEOS f64; circle/circle dùng center distance−r1−r2; circle/polygon dùng distance(center,polygon)−r. Nếu center nằm trong polygon thì giá trị âm và bị từ chối. Kiểm tra khe >=1−1e-6 và biên trong ±1e-6. STRtree trên bbox thực có radii chỉ bỏ cặp chắc chắn xa; không thay đổi narrow-phase geometry.

Đây là double-precision robust geometry, không phải số học chính xác tượng trưng. Circle không bị polygon hóa trong validator. Quantity từng bộ phải bằng toàn bộ multiset input, không chỉ đủ tổng số mảnh.

## Baseline và ablation

| ID | Cơ chế |
|---|---|
| M0 | Shelf bounding boxes, không tìm nesting theo polygon |
| M1 | Sparrow LBF trong rectangle cố định, không overlap repair |
| M2 | Upstream constructor + strip optimize cho từng n; conversion tối thiểu + guard time |
| M3 | PackingSolver feasibility cho từng n, native circle/continuous rotation |
| M4 | Set-insertion warm start + targeted perturb/repair + adaptive budget |
| no-set | Cùng mục tiêu nguyên bộ nhưng dựng lại toàn target thay cho incremental warm start |
| no-repair | Bỏ các operator failure-aware; giữ native separation |
| no-adaptive | Ngân sách separation cố định 1 giây, kích thước nhóm không tăng theo stagnation |

Mọi biến thể dùng cùng validator, constraint và output schema. Kết quả rỗng khi hết ngân sách vẫn là kết quả có n=0, không phải dữ liệu bị thiếu hay số liệu thay thế.
