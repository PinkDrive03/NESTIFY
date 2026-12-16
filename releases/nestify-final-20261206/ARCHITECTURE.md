# Kiến trúc SA-Sparrow

## Luồng dữ liệu

```mermaid
flowchart LR
  CLI[solver.py / CLI offline] --> G[Conditional certified boundary gate]
  G --> R[Existing Python runner]
  G -->|proved bound + validated JSON| B
  UI[React + TypeScript / SVG] --> API[FastAPI / REST + SSE]
  API --> G
  R --> E[Rust SA-Sparrow]
  E --> S[Sparrow search + separator]
  S --> J[jagua-rs collision engine]
  E --> C[Candidate JSON từ đỉnh gốc f64]
  C --> V[Validator độc lập Shapely / analytic circles]
  V --> B[Best feasible + atomic checkpoint]
  B --> CLI
  B --> UI
```

Solver không import FastAPI và không cần Node/browser. Binary Rust không có thành phần truy cập mạng. Các script cài đặt/nghiên cứu được tách khỏi đường chạy solver offline.

## Module và trách nhiệm

| Thành phần | Tệp | Trách nhiệm |
|---|---|---|
| Input / preprocessing | `sa_sparrow/model.py` | Schema gốc, polygon đơn CCW, đặc trưng, diện tích, upper bound |
| Rust search adapter | `src/main.rs` | SPP fixed rectangle, set-aware insertion, warm start, repair, scheduler, f64 export |
| Search kế thừa | `vendor/sparrow` | Sampling, continuous coordinate descent, overlap loss, GLS separation, strip exploration/compression |
| Hình học kế thừa | `vendor/jagua-rs` | Collision detection, offset, geometry surrogates, index hazards |
| Validator độc lập | `sa_sparrow/validator.py` | Rigid fit, giữ thứ tự đỉnh, clearance, container, quantity/bộ |
| Điều phối | `sa_sparrow/runner.py` | Deadline, subprocess, gộp candidate, validation, checkpoint và event thật |
| CLI watchdog | `solver.py` | Ngân sách toàn tiến trình, ngắt cả worker/engine khi cần |
| M3 adapter | `sa_sparrow/packingsolver_adapter.py` | Feasibility target n, quantity n×q, cấm mirror, xuất đỉnh gốc |
| Dịch vụ | `backend/app.py` | Một job tối ưu/benchmark, REST/SSE, import/export, static React |
| Giao diện | `frontend/src/` | Nestify: 4 tab, onboarding Nesty, SVG y-up, điều khiển job và dữ liệu thật |

## Quy tắc xuất lời giải

Trạng thái Rust có thể chồng lấn khi separation hoặc repair. Trạng thái đó chỉ phát scalar progress với `intermediate_valid=false`, không trở thành export. Một candidate chỉ được runner nhận sau khi tất cả bộ hoàn chỉnh, vertex count/order, phép quay không lật, biên và khoảng cách đều qua validator độc lập.

Đỉnh gốc không bị thay thế bằng hình học đã simplify/offset của engine. `Pose` chứa góc/vị trí; f64 áp dụng rigid transformation lên từng đỉnh ban đầu đúng thứ tự. Circle xuất tâm. Runner in 12 decimal, parse lại chính chuỗi này, kiểm tra rồi mới lưu.

Các candidate cũ đang chờ được gộp để tránh validator tiêu hết thời gian vào n nhỏ đã lỗi thời. Nếu một candidate bị từ chối, best đã được chấp nhận vẫn giữ nguyên. Không có candidate nào tốt hơn thì output rỗng vẫn hợp lệ nếu input hợp lệ.

## Time và cancellation

Rust có deadline, kiểm tra giữa các lần đặt/move và terminator cho separation. Patch một dòng trong `patches/` bổ sung deadline vào vòng separation bên trong của Sparrow. Một vòng move của thư viện vẫn là đơn vị không thể ngắt giữa chừng; supervisor Python có thể kill engine.

Runner để dự phòng khoảng 8% (0.15–6 giây) cho validation/serialization. CLI có parent nhẹ không import scientific stack, đếm cả startup worker và dùng process-tree watchdog để giữ checkpoint cuối. Vì hệ điều hành có thể trì hoãn scheduling/I/O, giới hạn thực tế phải được thử lại trên máy chấm; báo cáo phân biệt runtime call và CLI wall time.

Web và benchmark còn có supervisor ngoài tiến trình Python worker: tính cả thời gian nạp scientific dependencies, nhận event thật, ngắt cả worker/engine và đọc checkpoint atomic khi hết deadline hoặc Stop. Web dùng một queue và tối đa một job đang chạy. Job và event history có giới hạn lưu RAM; snapshot lớn chỉ giữ một bản hiện tại. Không cung cấp deployment production hoặc multi-user.

## API

| Endpoint | Chức năng |
|---|---|
| `GET /api/health` | Engine availability, methods, checker label |
| `GET /api/datasets` | Catalogue development/imported |
| `GET /api/datasets/{id}` | Input gốc + summary |
| `POST /api/datasets` | Kiểm tra rồi lưu JSON import |
| `POST /api/jobs` | Chạy optimizer thật |
| `GET /api/jobs/{id}` | Status + metrics + event tail |
| `GET /api/jobs/{id}/events` | SSE scalar progress / best accepted / job-end |
| `POST /api/jobs/{id}/stop` | Dừng và giữ best |
| `GET /api/jobs/{id}/solution` | JSON BTC, float 12 decimal |
| `POST /api/benchmarks` | Chạy tuần tự các phương pháp |
| `GET /api/benchmark-results` | Chỉ các phép đo đủ điều kiện so sánh và job web |
| `GET /api/benchmark.csv` | CSV thực nghiệm |
| `POST /api/validate` | Validator nội bộ độc lập |

UI không có simulator giả làm engine. Mọi số liệu chưa đo hiển thị dấu trống. Khi search chưa hợp lệ, canvas vẫn là best feasible đã kiểm tra; thông báo diễn giải rõ trạng thái tìm kiếm.
# DAM-Sparrow augmentation path

The original Studio path is preserved below. The experimental path uses a separate Rust crate and executable, an independent pristine Sparrow checkout for B0/B1, and a frozen B2 source/binary snapshot. Its optional candidate hook preserves the original random/focused sampling and continuous descent. Native GLS, exploration and compression remain in the upstream modules.

```mermaid
flowchart LR
    I[Original JSON / f64 geometry] --> P[Parent deadline and process monitor]
    P --> W[Isolated Python worker]
    W --> R[Rust carrier + native Sparrow / jagua]
    M[Optional soft candidate portfolio] --> R
    R --> J[Candidate decimal JSON]
    J --> V[Parse + independent f64 validation]
    V -->|accepted| A[Immutable feasible archive generations]
    V -->|ACK / reject| R
    A --> O[Original-schema solution JSON]
    P -->|deadline or worker failure| A
```

The archive pairs exact serialized coordinates with their validation metrics/checksum and preserves a previous complete generation. It lives outside the OneDrive workspace during solving to avoid sync locks. Search progress may describe infeasible states; only independently validated outputs enter the archive. Module acceptance, source/version provenance and measured regressions are documented separately. No changes to login/admin features or the five existing Studio tabs are part of this engine upgrade.



## Accepted conditional route

`sa_sparrow/production.py` is a small wrapper shared by the stable CLI and isolated web worker. With C0 enabled, it attempts a proof only for a single input type, using the original input geometry. Successful proof + serialized-geometry validation publishes a complete solution through the same best/done event API. Failure, inapplicability or an optional-module exception retains native search with the remaining time budget. `SA_SPARROW_CERTIFICATES=0` directly delegates to the existing runner. No experimental motif/operator portfolio is implicitly selected.

The native `runner.py` and its scientific validator remain distinct from this proof. Its existing continuous search is not discretized. C0 uses exact rational arithmetic for polygon area bounds and integer interval counts for forced-line circles; final geometric validation still uses f64. Certificate timing combines proof, construction, serialization and validation, so its separately uninstrumented validation-only time is null rather than fabricated.

`persistence.py` supplies unique sibling staging files and bounded retry for transient Windows replacement locks. Tests inject transient locks, persistent locks and an ordinary IO failure. Previous complete files survive failure. New wrapper/worker final publication uses this helper; the frozen B2 files are unchanged.

Shared runner checkpoint publication also uses the bounded atomic helper in the release, and native cleanup now terminates adapter descendants. The exact pre-fix study Python is preserved separately; these operational changes do not alter native sample/GLS parameters or the original-f64 validator.


## Nestify — lớp giao diện 06/12/2026

Dashboard là trang mặc định. React dùng REST cho catalogue/lịch sử và SSE cho tiến độ solver thật; Nesty là hướng dẫn theo kịch bản, không phải dịch vụ LLM. Chỉ snapshot đã qua validator được vẽ thành best solution và xuất JSON. Request generation/token ngăn phản hồi từ dataset/job cũ ghi đè trạng thái mới. Các SVG nặng được memoize để đồng hồ tiến độ không dựng lại toàn bộ hình học.

`GET /api/runs` trả 20 lượt tối ưu gần nhất từ report/solution local. `GET /api/runs/{id}` đọc metadata và placements; `GET /api/runs/{id}/solution` giữ nguyên byte JSON thập phân đã lưu. ID phải gồm 32 ký tự hex. Kết quả benchmark đã hoàn tất được đọc từ `runs/*/benchmark.json`, tránh trùng với job còn trong RAM. Các baseline và đường chạy CLI không thay đổi trong đợt UI.


## Landing Page và điều hướng #studio

`frontend/src/Landing.tsx` là lớp giới thiệu độc lập, không gọi solver hoặc API. `NestifyRoot` trong main.tsx mở Landing tại URL gốc và App hiện có tại #studio. Sau lần mở App đầu tiên, component được giữ mounted và chỉ ẩn khi về Landing để không hủy SSE hoặc mất incumbent; Back/Forward được đồng bộ qua hashchange/popstate. CTA chuyển trực tiếp tới workspace. Intro giữ focus/scroll trong4.4s, hỗ trợ Skip/Escape; reduced-motion bỏ intro. IntersectionObserver điều khiển reveal một lần cho từng comic; scroll listener dùng requestAnimationFrame để cập nhật chương đang đọc. Giao diện và ảnh đều phục vụ từ filesystem local; không thay đổi engine, REST/SSE hoặc schema JSON.
