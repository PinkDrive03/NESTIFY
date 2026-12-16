# Audit Nestify / SA-Sparrow — 06/12/2026

Kết luận: chưa có bằng chứng nâng cấp tìm kiếm vượt Sparrow một cách tổng quát. Nestify mặc định giữ engine B2; C0 chỉ là nhánh chứng nhận một loại mảnh, không áp dụng cho 1.000 input BTC đã audit. Giao diện mới không tạo cải thiện thuật toán. Báo cáo này không dùng pass unit tests làm bằng chứng chất lượng tối ưu.

Chỉ thêm artifact audit trong thư mục này; không sửa source ứng dụng, baseline, tham số mặc định hay dữ liệu benchmark lịch sử. Bản kê bảo toàn trước/sau và kiểm tra baseline đính kèm.

## 1. Đối chứng đúng mục tiêu, dataset và điều kiện

- B0: Sparrow nguyên bản pristine, commit6186a79ecc33ba74a4b559b74eb68910c830e073; giải strip width cho danh sách mảnh cố định. Không nhận trực tiếp JSON BTC hoặc tối đa hóa số bộ. Không thể gọi điểm IU của B0 là 0 vì khác mục tiêu/schema.
- B1: adapter tối thiểu dùng checkout pristine độc lập, thử số bộ tăng dần và strip optimizer/LBF; có giới hạn lát tối ưu mỗi target. Đây là đối chứng Sparrow thích ứng BTC, không phải executable B0 nguyên xi. Không thay thế B1 bằng M2 trong UI: M2 là adapter khác trong engine cũ.
- B2: SA-Sparrow trước đợt augmentation, byte đóng băng. Default Nestify vẫn dùng đường tìm kiếm này khi C0 không áp dụng. D0 là carrier nghiên cứu khác, không được đồng nhất với B2.
- Lượt audit mới: set_000286.json, seed42/123, ngân sách toàn lệnh120s, tuần tự trên cùng logical CPU0 (P core), Intel Core i5-12450H, Windows11/Python3.13.15; native một worker, OPENBLAS/OMP/RAYON=1. Thứ tự B1/42 → Nestify/42 → Nestify/123 → B1/123 nhằm đảo thứ tự phương pháp giữa seed. Không dùng Internet trong controller/solver, không tải dependency.
- Cùng checker nội bộ internal-shapely-f64 trên JSON đã serialize. Chưa có submission checker chính thức; kết quả không phải chứng nhận BTC. Post-hoc revalidation thực hiện ngoài clock solver và báo riêng.
- Trong ma trận cũ, máy giống nhau nhưng từng cặp thường chạy trên logical core khác, bốn trial đồng thời; strict-primary có99/120 cặp non-B2 khác affinity với B2. Chúng không đáp ứng kiểm soát cùng một logical core chặt như audit mới. Không loại dữ liệu cũ, nhưng không diễn giải thành thí nghiệm nhân quả sạch.
- Lượt đầu của controller audit lỗi import khi thu thập sau khi B1 kết thúc; đầu ra giữ tại fresh-120/ cùng EXCLUDED.json, không dùng thời gian không được lưu. Đã chạy lại toàn bộ trong fresh-120-v2/. Lỗi này thuộc công cụ audit, không thuộc 1.192 lượt lịch sử.

## 2. Bảng so sánh 120 giây mới — toàn lệnh

| Phương pháp | Seed | Complete Sets | Waste m² | Utilization % | Wall s | Validity |
|---|---|---|---|---|---|---|
| B1 | 42 | 24 | 2.407038 | 73.2551 | 112.407 | Nội bộ hợp lệ |
| Nestify | 42 | 25 | 2.132332 | 76.3074 | 113.627 | Nội bộ hợp lệ |
| Nestify | 123 | 25 | 2.132332 | 76.3074 | 113.795 | Nội bộ hợp lệ |
| B1 | 123 | 24 | 2.407038 | 73.2551 | 112.371 | Nội bộ hợp lệ |

Clock bắt đầu trước Popen và dừng sau communicate trả về; bao gồm startup, preprocessing, search, validation của solver, serialize/ghi JSON, ghi report và thoát tiến trình. Mỗi lượt có lệnh, hash JSON, exit code và forced/deadline flags trong fresh-120-v2/results.json. Cùng ngân sách120s không có nghĩa phải chạy hết120s. Solver default dự phòng1s ở parent nên worker nhận119s; research runner có dự phòng riêng. Đây là so sánh hai stack hoàn chỉnh, không phải cô lập một module.

Bảng lịch sử strict-primary-v1 dưới đây là trung bình hai seed42/123, cùng input286, budget120s; clock ngoài tiến trình nhưng affinity khác nhau và source Python lịch sử khác release hiện tại. Không gộp vào bảng audit mới:

| Variant | Sets TB | Waste m² | Utilization % | Wall s | Validity |
|---|---|---|---|---|---|
| B1 | 24.00 | 2.407038 | 73.2551 | 112.283 | 2/2 |
| B2 | 24.00 | 2.407038 | 73.2551 | 112.273 | 2/2 |
| B2-cache | 24.00 | 2.407038 | 73.2551 | 112.234 | 2/2 |
| B3 | 1.00 | 8.725293 | 3.0523 | 112.224 | 2/2 |
| D0 | 24.00 | 2.407038 | 73.2551 | 112.340 | 2/2 |
| E1 | 24.00 | 2.407038 | 73.2551 | 112.304 | 2/2 |
| E2 | 24.50 | 2.269685 | 74.7813 | 112.265 | 2/2 |
| E3 | 24.00 | 2.407038 | 73.2551 | 112.291 | 2/2 |
| E4 | 25.00 | 2.132332 | 76.3074 | 112.299 | 2/2 |
| E5 | 24.00 | 2.407038 | 73.2551 | 112.287 | 2/2 |
| E6 | 24.00 | 2.407038 | 73.2551 | 112.267 | 2/2 |
| E7 | 24.00 | 2.407038 | 73.2551 | 112.295 | 2/2 |
| E8-trial | 24.50 | 2.269685 | 74.7813 | 112.260 | 2/2 |

## 3. Phân rã 1.192 lượt và thống kê tốt / bằng / kém

1.192 là số lần chạy, không phải số dataset hay số cặp. Gồm1.002 generic,160 certificate/control,30 B0 strip. Chỉ6 input BTC khác nhau,10 stress hình học và3 strip input. Không cộng các lượt audit mới, pilot48 cũ hoặc smoke CLI/Web vào1.192.

| Nhóm candidate / control | Số cặp | Tốt hơn | Bằng | Kém hơn |
|---|---|---|---|---|
| D0/E1–E8/B2-cache/IO so B2 cùng study/input/seed/budget | 680 | 215 | 321 | 144 |
| A-no-* so A-full cùng ablation study | 64 | 0 | 47 | 17 |
| C0 so B2 hoặc CLI tắt C0 | 80 | 80 | 0 | 0 |
| Cộng mô tả, control và mục tiêu KHÁC NHAU | 824 | 295 | 368 | 161 |

368 lượt còn lại là190 B2 control +60 B1/B3 control +8 A-full control +80 certificate control +30 B0 strip. Chúng không phải368 chiến thắng/thất bại có thể tự phân loại. Không có tỷ lệ thắng hợp lệ với mẫu số1.192. Tổng824 dùng nhiều control và lặp lại control, không thể gọi là tỷ lệ thắng của Nestify mặc định.

Điểm hiệu dụng trong bảng = n nếu JSON hợp lệ, đúng ngân sách đăng ký và không lỗi worker; ngược lại0. Nếu chỉ xét n trong JSON, bỏ điều kiện vận hành,680 cặp thành215 tốt /322 bằng /143 kém. Khác biệt là E4/624/15s/seed42:23 bộ nhưng15.251s, so B2=23 bộ đúng giờ. Tính0 ở đây vì vượt budget15s của phép đo; không phải tuyên bố vượt hard120s.

| Module / variant vs B2 | Cặp | Tốt | Bằng | Kém | Δ bộ TB | Δ tệ nhất |
|---|---|---|---|---|---|---|
| B2-cache | 50 | 11 | 33 | 6 | +0.280 | -8 |
| D0 | 110 | 37 | 49 | 24 | +1.145 | -4 |
| E1 | 30 | 6 | 9 | 15 | -0.133 | -8 |
| E2 | 30 | 5 | 13 | 12 | +0.000 | -8 |
| E3 | 30 | 5 | 14 | 11 | -0.067 | -8 |
| E4 | 30 | 10 | 12 | 8 | -0.133 | -23 |
| E5 | 30 | 5 | 12 | 13 | +0.167 | -2 |
| E6 | 30 | 5 | 13 | 12 | +0.333 | -2 |
| E7 | 70 | 32 | 24 | 14 | +1.600 | -4 |
| E8-trial | 110 | 39 | 55 | 16 | +1.273 | -4 |
| IO0 | 80 | 28 | 45 | 7 | +0.325 | -3 |
| IO1 | 80 | 32 | 42 | 6 | +0.375 | -3 |

Trong680 cặp:480 cặp BTC có104 tốt /244 bằng /132 kém;200 cặp stress có111 tốt /77 bằng /12 kém. Đếm lặp budgets/seed/variant không làm tăng số input độc lập. Trung bình Δ trên các dataset khác diện tích bộ không đại diện trực tiếp cho lượng vải tiết kiệm toàn corpus.

| Study | Lượt | JSON invalid | Trễ budget | Lỗi worker | Có n>0 | Clock |
|---|---|---|---|---|---|---|
| ablations-v1 | 72 | 0 | 0 | 0 | 72 | external controller before launch |
| development-v3 | 260 | 0 | 4 | 7 | 224 | diagnostic first Python statement |
| held-out-v1 | 40 | 0 | 0 | 0 | 40 | external controller before launch |
| io-development-v1 | 80 | 0 | 0 | 0 | 80 | external controller before launch |
| io-held_out-v1 | 30 | 0 | 0 | 0 | 30 | external controller before launch |
| io-stress-v1 | 120 | 0 | 0 | 0 | 92 | external controller before launch |
| io-validation-v1 | 30 | 0 | 0 | 0 | 30 | external controller before launch |
| stress-v1 | 160 | 0 | 0 | 0 | 126 | external controller before launch |
| strict-primary-v1 | 130 | 0 | 0 | 0 | 122 | external controller before launch |
| validation-v1 | 80 | 0 | 0 | 0 | 70 | diagnostic first Python statement |

Bốn lượt trễ và bảy lỗi tập trung development-v3, có phần giao nhau (tổng8 lượt bị ảnh hưởng). Ba trễ ởbudget5s, một ở15s; không có trễ120s trong các artifact được kiểm kê. Bảy lỗi đều No validated archive. JSON rỗng có thể hợp lệ với n=0; không gọi là thành công tối ưu. Các trường hợp cụ thể nằm recomputed.json/operational_issues.

## 4. Ablation: đóng góp của từng cơ chế

Pilot ban đầu48 lượt, ngoài1.192, ba development input × hai seed ×10s, cho mean M4=19.5; no-set=16.333; no-repair=19.333; no-adaptive=20.333. Full trừ ablated:

| Cơ chế | Cặp | Full tốt / bằng / kém | Δ bộ TB | Diễn giải |
|---|---|---|---|---|
| Set-Aware | 6 | 5 / 1 / 0 | +3.167 | Có ích ở pilot10s; bao gồm warm-start và cách rebuild, chưa có ablation120s diện rộng |
| Failure-Aware Repair | 6 | 1 / 5 / 0 | +0.167 | Lợi ích nhỏ, chưa đủ tính ổn định |
| Adaptive Time | 6 | 0 / 1 / 5 | −0.833 | Adaptive đang làm giảm chất lượng ở pilot này |

Geometric preprocessing và validator là điều kiện hợp lệ; không bỏ chúng để tạo ablation không cùng hard constraints. Continuous rotation/GLS/CDE là phần kế thừa, chưa có thí nghiệm tắt riêng để gán đóng góp mới.

Ablation augmentation72 lượt =9 biến thể ×2 dataset ×2 seed ×2 budgets15/30. Mỗi module có8 cặp. Bảng dưới dùng hướng full trừ phiên bản bỏ module:

| Module bị bỏ | Cặp | Full tốt / bằng / kém | Δ bộ TB |
|---|---|---|---|
| boundary | 8 | 2 / 6 / 0 | +0.250 |
| cache | 8 | 3 / 5 / 0 | +0.375 |
| decompose | 8 | 5 / 3 / 0 | +0.625 |
| demand | 8 | 2 / 6 / 0 | +0.250 |
| motif | 8 | 0 / 8 / 0 | +0.000 |
| qmc | 8 | 1 / 7 / 0 | +0.125 |
| region | 8 | 3 / 5 / 0 | +0.375 |
| select | 8 | 1 / 7 / 0 | +0.125 |

Hiệu ứng trong portfolio không phải hiệu ứng độc lập, không cộng các Δ để suy ra full gain. Motif có0/8 cải thiện count trong leave-one-out. Select chỉ là kill switch sau4096 đề xuất nếu chưa có đề xuất nào vào native sample pool, chưa phải bandit. Telemetry cả8 A-full đều automatic_disable=false (cờ này giữ trạng thái sau khi kích hoạt), nên đường vô hiệu hóa không được kích hoạt; chênh1 bộ khi tắt select không chứng minh cơ chế thích nghi hữu ích. Motifs cuối8 lượt đều0 nhưng đó không chứng minh không từng có motif trong suốt lượt chạy.

Cô lập theo strict-primary (10 cặp/module,5 budgets,1 input,2 seed): E1−D0 mean−0.3,0/7/3; E2−D0−0.1,1/7/2; E3−D0+0.1,2/7/1; E4−D0+0.3,4/4/2; E5−E1+0.1,1/9/0; E6−E1+0.2,2/8/0; E7−D0+0.1,2/7/1. Đây mới là control phù hợp để tách module, thay vì gán mọi E−B2 cho module. Cỡ mẫu nhỏ và nhiễu thời gian còn lớn.

## 5. Regression opt-in: điều biết được và điều chưa chứng minh

| Cơ chế | Quan sát thực nghiệm / source | Nguyên nhân được hỗ trợ và giới hạn |
|---|---|---|
| D0 carrier | Thin-offset40 vs44 (B2),15s/seed123; nhiều native work hơn | Carrier/target initialization và lát search khác B2; mất cơ hội tăng target là giả thuyết phù hợp, chưa có decomposition time đủ để chứng minh nhân quả |
| E1 motif | Dev5s/286/seed123 n0 vs8, không candidate/rejection/telemetry; strict E1−D0 âm | Ca5s cho thấy startup/không kịp candidate; không đủ log để đổ cho motif. Mã học tối đa128 anchor, hai neighbor, bias theo mật độ có thể tốn CPU/bias cục bộ |
| E2 / B2-cache | B2-cache worst−8 ở5s diagnostic, strict worst−3; profiler validator nhanh hơn | Tăng tốc validator không đảm bảo n tăng: thay timing/coalescing/archive và cơ hội search. Không có candidate trong ca−8, nên không được gọi là lỗi hình học cache |
| E3 QMC | Dev5s n0 vs8; strict có cả+1 và−1 theo target/budget | Đề xuất Halton bổ sung evaluation và đổi quỹ đạo dưới deadline. Chưa có bằng chứng causal về sampling bias; cần gain/CPU của operator |
| E4 local region | Dev624/15s trễ15.251,23 bộ vs23; strict120s25 vs24 nhưng budget ngắn có loss | Watchdog/export và lịch host gây regression vận hành đã quan sát. Move8 mảnh,±40mm/±0.2rad có thể phá cấu trúc tốt; chưa log accepted/reverted/time để xác nhận |
| E5 demand | So B2 từng mất2; E5−E1 mean+0.1 strict nhưng mẫu nhỏ | Heuristic demand refresh theo target, không phải tối ưu phân bổ motif toàn cục. Không thể gán toàn bộ loss do demand vì có carrier/motif chung |
| E6 decompose | So B2 từng mất2; full/no-decompose pilot có gain nhưng chưa validation rộng | Chỉ xóa/cho hết hạn soft suggestion sau failure, không destroy/repair rigid cluster. Chưa có event-level attribution cho từng loss |
| E7 contact/boundary | Thin-offset40 vs44; exact-fit stress vẫn thất bại với search | Contact theo proxy f32/search gap1.02mm/circle surrogate; chưa phục hồi toàn bộ fit hình học gốc1mm. Phần−4 cũng có ở D0 nên không gán riêng E7 |
| E8 full | Validation worst−2, stress worst−4, strict120+0.5 mean | Tương tác carrier/operator/validation với deadline; trung bình dương stress không bù severe loss. Chưa có factorial study để quy lỗi từng tương tác |
| IO0 nonblocking | Thin-offset40 vs43 cả2 seed15s; mean development−0.05 | Bỏ ACK chưa sửa granularity/target initializer, zero candidate rejection trong ca thin-offset. Không có bằng chứng external validation là nguyên nhân loss |
| IO1 snapshot | Thin-offset cũng−3; IO1−IO0 có6 tốt/72 bằng/2 kém trong80 cặp | Reuse constructor nhanh hơn khoảng13% ở microbenchmark nhưng không giải quyết bottleneck chung; gain chất lượng rất nhỏ, có loss riêng. Không đồng nhất tốc độ constructor với runtime solver |

Đây là phân tích log/source và giả thuyết có điều kiện. Chưa có thiết kế thí nghiệm đủ để khẳng định nguyên nhân nhân quả của từng regression; báo cáo không biến giả thuyết thành kết luận. Không sửa hoặc bật module trong audit.

## 6. C0: chứng nhận gì và được kích hoạt thế nào

production.run chỉ thử C0 khi method=M4, SA_SPARROW_CERTIFICATES khác0, đúng một loại mảnh, input qua Instance.parse. certify tính grid gap1mm từ bbox hình học gốc, quantity/set q, và một upper bound số bộ. Polygon dùng shoelace với Fraction trên số đã parse (chính xác theo biểu diễn số đó, không phải chứng minh toàn bộ checker dùng exact arithmetic); circle dùng lower bound3r²; radius,L,W bị parser yêu cầu số nguyên.

Nếu tỷ số diện tích là nguyên và có ít nhất hai mảnh positive-area, bound được thắt1 vì gap dương không thể phủ kín một miền chữ nhật liên thông. Khi đường kính circle bằng đúng một chiều container, tâm bị ép trên một đường; dùng interval upper bound floor((D+1)/(2r+1)), quy đổi quantity/set. Giới hạn output≤10.000 mảnh.

Chỉ chấp nhận khi số bộ construction bằng upper bound được chứng minh, JSON serialize12 decimals rồi parse lại, validator hình học gốc báo hợp lệ và count bằng bound; chưa Stop và vẫn còn reserve. Nếu không có certificate/exception/hết khả năng, về native với thời gian còn lại; không gọi search failure là chứng minh bất khả thi. Tắt bằng SA_SPARROW_CERTIFICATES=0. Một shape chỉ fit nhờ quay nhưng grid hiện tại không chứng nhận được vẫn về search.

Hai study ×40 candidate/control: C0 thắng80/80 cặp trên4 exact-fit cases lặp5 budgets ×2 seed, count1/1/2/3 đối với control0. Standalone P-core0: mean C0 .443s /B2 .841s. CLI integration E-core8: C0 1.564s /disabled1.984s. Chỉ so thời gian trong study, không trộn P-core và E-core. Đây là optimality certificate có điều kiện theo mô hình, không phải chứng nhận của submission checker BTC; các bound là cổ điển, chưa phải định lý mới.

1.000 input BTC đều6–16 loại, nên C0 không được kích hoạt trên bất kỳ input nào trong corpus này. C0 không đóng góp vào lời giải25 bộ của input286 có11 loại.

## 7. Mốc25 bộ /76.31% so với Sparrow

Artifact release cũ cli-release.json: n25, WA2.1323316345m²,util76.3074263%,wall113.8178499s,seed42,input286. Strict B1 lịch sử cùng input/seed/budget cho24 bộ,WA2.4070383692m²,util73.2551292%. Chênh mô tả là+1 bộ (+4.1667% số bộ),+3.0522971 điểm phần trăm utilization,giảm0.2747067346m² waste (~11.4126%). Đó chưa là paired causal gain: wrapper/source thời gian và lịch chạy khác, baseline ở lượt khác. Không so25 với M2=7–8 ở10s để phóng đại gain.

Đối chứng audit mới được báo ở phần2; cùng seed42/123 và cùng CPU. Không tự chọn seed tốt hơn hoặc lấy max nhiều lượt làm đại diện. Thay UI và nhánh C0 không giải thích được gain trên input286 vì native search không đổi và C0 không áp dụng. Area upper bound=32;25 còn cách bound7 bộ, gap21.875% so area bound, không phải gap tới optimum thật đã biết.



Kết quả paired audit mới: cả hai seed đều Nestify25 so B1=24, tức2 tốt /0 bằng /0 kém; mean+1 bộ,+3.052297 điểm phần trăm utilization,giảm0.274706735m² waste. Mean wall Nestify=113.711s; B1=112.389s. Chênh chất lượng quan sát được trên đúng một input,hai seed; chưa chứng minh significance hoặc gain của module augmentation cụ thể. C0 không áp dụng và search module mới vẫn tắt.

## 8. Runtime end-to-end và tính hợp lệ

113.818s của release là clock ngoài command, không chỉ thời gian engine. Report worker runtime113.112s và validation_seconds1.932s nằm bên trong runtime, không cộng thêm1.932 vào113.818. Một scalar runtime trong report được ghi trước lần ghi report cuối/thoát, vì vậy kiểm chứng hard timeout phải dùng external wall như audit mới. Không có breakdown riêng đáng tin cho startup/search/serialize của mọi lượt cũ.

Development-v3/validation-v1 clock từ câu Python đầu, chưa bao quát top-level process launch; giữ diagnostic. Các study strict/ablation/IO/stress/held-out có clock ngoài launch theo manifest. Những lần final-only export của B0 không thể thay bằng log width trung gian:17/30 có finalJSON,13/30 thiếu, tất cả30 controller đúng budget;17 pass strip diagnostic về quantity/overlap/boundary, không phải IU clearance validation.

Audit đối chiếu SHA-256 của1.162 exported IU/stress JSON với verification.json lịch sử: không thiếu/đổi byte;33 tham chiếu input trong manifest khớp hash. Không chạy lại1.162 lần geometry validation trong đợt audit này; dựa vào kết quả validator lịch sử đã hash và revalidate độc lập các đầu ra audit mới. Không coi JSON rỗng valid là n>0 hoặc thành công vận hành. Không có executable official submission checker.

## 9. Tổng quát hóa theo hình học BTC

| Input | Types / pieces | Max vertices | Mean convexity | Min convexity | Max bbox aspect | Set area % |
|---|---|---|---|---|---|---|
| set_000286.json | 11 / 30 | 76 | 0.956 | 0.841 | 15.04 | 3.05 |
| set_000548.json | 11 / 29 | 89 | 0.932 | 0.877 | 3.77 | 8.31 |
| set_000624.json | 7 / 15 | 89 | 0.865 | 0.417 | 10.65 | 2.83 |
| set_000680.json | 15 / 31 | 81 | 0.956 | 0.883 | 10.38 | 5.46 |
| set_000837.json | 11 / 32 | 81 | 0.945 | 0.834 | 9.64 | 4.63 |
| set_000881.json | 14 / 34 | 75 | 0.964 | 0.832 | 23.09 | 2.39 |

Sáu input=0.6% corpus1.000. Corpus có6–16 types,9–40 mảnh,4–96 đỉnh,không circle; mean convexity theo input khoảng.770–.988. Sáu mẫu có7–15 types,15–34 mảnh,mean convexity.865–.964, vẫn thiếu một phần đuôi phân bố. Nhãn mild theo trung bình che khuất riêng shape624 có convexity.417; không suy ra toàn bộ đều gần lồi.

E8 tại120s:624 development+1 bộ cả hai seed;881 validation−1 cả hai seed;680 validation hòa;548/837 held-out hòa.286 development0/−1,strict0/+1 cho thấy độ nhạy scheduling/source wrapper, không phải một gain cố định. Held-out không được dùng để chỉnh tham số hoặc chọn lại module.

Stress synthetic kiểm circle,concavity,thin-offset,repeat,256 đỉnh nhưng chủ yếu5/15s,khác kích thước và không thay thế benchmark BTC120s. Ba strip input khác mục tiêu. Chưa đủ dữ liệu để khẳng định robustness cho mọi nhóm nhiều loại/mảnh,đuôi lõm,mảnh dài hẹp hoặc input ngoài phân bố. Chưa có paired120s đủ6 input cho Nestify release hiện tại.

## 10. Hướng nâng cấp tiếp theo theo bằng chứng — chưa triển khai

1. Mở rộng đối chứng120s trên development/validation phân tầng theo types/pieces,area fraction,concavity,aspect vàvertex count; giữ tập held-out mới không dùng tuning. Dùng cùng core,đảo thứ tự,thêm seed và lặp để tách OS noise. Mục tiêu trước là xác nhận loss ở881/thin-offset,không tối ưu mean từ lặp nhiều stress dễ.
2. Ưu tiên scheduler: no-adaptive tốt hơn full5/6 cặp10s. Profile thời gian/target,number target attempts,stagnation vàvalidation trên cùng incumbent; so fixed-slice với adaptive trước khi chọn. Không tắt/bật default từ chỉ pilot6 cặp.
3. Giải bottleneck carrier/init trên thin-offset trước thêm motif: D0/E7/E8 cùng40 vs44; IO0/IO1 vẫn40 vs43,zero candidate rejection. Thí nghiệm giữ nguyên incumbent/init,thay riêng target slice và phục hồi snapshot; log exact-demand transitions vàbest-feasible time.
4. E4 là ứng viên120s đáng xác nhận (25 vs24 ở2 seed),nhưng phải thử thêm geometry/budget và kiểm timeout ở624 trước; ghi operator cost,accepted/reverted move vàgain per CPU. Không bật vì một mean đẹp.
5. Cache/IPC: tách microbenchmark validator/constructor khỏi chất lượng end-to-end. IO1−IO0 6/72/2 trên80 cặp,không đủ default. Đặt các operator dưới cùng budget/seed,ghi đầy đủ time vàtrajectory để nhận diện timing-induced regression.
6. Nếu tiếp tục C0, ưu tiên chứng nhận/subroutine an toàn cho nhiều loại hoặc exact-clearance fallback kiểm hình học gốc; scope một loại hiện coverage0/1.000 BTC nên mở rộng thêm single-type cases không giải quyết mục tiêu điểm BTC. Cần chứng minh bound mới trước khi gọi optimum.
7. Motif/select/demand/decompose cần telemetry kích hoạt,hành vi vàreward theo complete-set,không chỉ candidate acceptance; select không kích hoạt trong8 ablation nên chưa đủ cơ sở đầu tư bandit phức tạp. Mọi đề xuất phải qua cùng gate validity/deadline/regression và giữ logs âm.

Nguồn chính: research/upgrades/benchmarks/*/rows.jsonl,manifest.json,per-run JSON/report/verification; research/benchmarks/pilot-final/results.json; sa_sparrow/production.py,certificates.py,upgrade_worker.py,ablation_worker.py; engine-baseline/src/main.rs; frozen D0-v3 source; src/main.rs. Các bảng tính lại nằm trong thư mục audit này. Không sử dụng kết quả unit tests để suy ra chất lượng tối ưu hóa.

## Bảo toàn đã kiểm chứng sau audit

205 tệp source/baseline được so trước/sau:0 thay đổi. Toàn bộ211 tệp của snapshot Nestify UI khớp hash; checkout Sparrow pristine không có tracked diff. Frozen B2 15/15,D0-v3 7/7 khớp. Chỉ tạo artifact audit riêng. Xem preservation-after.json,frozen-integrity.json,export-integrity.json,input-integrity.json.
