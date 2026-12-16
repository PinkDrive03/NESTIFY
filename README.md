# Nestify — Maximum Fit - Minimum Waste

Prototype nghiên cứu trước cuộc thi IT Hackathon 2026, phát triển ngày **06/12/2026 (Asia/Saigon)**. Đây chưa phải phiên bản sản phẩm nộp chung kết. Không có repository hay website nào được tự động công khai.

Hệ thống gồm solver Rust dùng Sparrow/jagua-rs thật, validator độc lập Python/Shapely, CLI offline, FastAPI, và React/TypeScript. Không có tiến độ hay kết quả optimization giả lập.

Pilot ban đầu đã chạy 20 tests và 48 lượt benchmark; kết quả lịch sử được giữ nguyên ở thư mục riêng. Trên 3 development dataset × 2 seed × 10 giây, M4 trung bình 19.5 bộ, M1 17.0; no-adaptive 20.33 nên scheduler adaptive hiện chưa chứng minh lợi ích. Lượt CLI mặc định riêng đạt 24 bộ / 73.26% utilization trong 115.07 giây trên set_000286. Đây là kiểm chứng prototype local, chưa phải kết quả submission checker hoặc nghiên cứu đủ để tuyên bố SOTA.

## Giao diện Nestify

Nestify mở vào Landing Page với intro, hero và comic **The Nestify Journey** gồm năm phân cảnh. Nút **Tạo sơ đồ cắt** mở workspace tại `/#studio`. Dashboard và hướng dẫn tương tác bốn bước vẫn có trong Studio. Bốn mục chính là **Tổng quan**, **Tối ưu sơ đồ**, **Bộ dữ liệu**, **So sánh**. Các cấu hình nghiên cứu nằm trong phần mở rộng; màn hình ước tính chi phí đã được bỏ theo yêu cầu tinh gọn.

Nhấn **Tạo sơ đồ cắt**, chọn bộ rập và thời gian, rồi **Chạy tối ưu**. **Dừng** giữ lời giải đã kiểm tra; **Tải JSON** xuất schema BTC. Lịch sử chạy và benchmark được lưu local qua lần khởi động lại. Biểu đồ so sánh lọc cùng dataset, seed và thời gian; CSV chứa toàn bộ kết quả có sẵn.

Giao diện mới đã build thành công, **49 Python tests** đạt, kiểm tra desktop/mobile và các lượt solver thật. Chi tiết, giới hạn kiểm thử upload và nguồn mascot: [research/ui/README.md](research/ui/README.md). Tên kỹ thuật của engine vẫn là SA-Sparrow; thay giao diện không được tính là cải tiến thuật toán.

## Nâng cấp không phá hủy lõi Sparrow

Giữ checkout Sparrow nguyên bản B0, adapter B1, và source/binary SA cũ B2 độc lập. Các motif, QMC, local-region annealing, prepared validation, demand/decomposition và snapshot native có cờ bật/tắt trong đường nghiên cứu DAM-Sparrow; chúng **không được tự động bật** chỉ vì đã triển khai. Xem [báo cáo chấp nhận](MODULE_ACCEPTANCE_REPORT.md), [audit](SPARROW_LIMITATION_AUDIT.md) và [thiết kế nâng cấp](ALGORITHM_UPGRADES.md).

CLI mặc định và worker của Studio dùng nhánh C0 có điều kiện: chỉ kết thúc sớm khi bố trí từ hình học gốc đạt một cận trên có chứng minh và JSON đã qua validator độc lập. Các input khác tiếp tục dùng engine hiện tại. Tắt nhánh này để đối chứng/rollback:

```powershell
$env:SA_SPARROW_CERTIFICATES='0'
python solver.py input.json output.json
Remove-Item Env:SA_SPARROW_CERTIFICATES
```

C0 chỉ xét một loại mảnh; 1.000 input BTC đã audit có 6–16 loại nên nhánh này không áp dụng cho chúng và chưa cung cấp bằng chứng tăng điểm trên tập BTC. C0 không phải thuật toán nesting tổng quát hoặc định lý mới. Benchmark nhỏ hữu hạn không chứng minh vượt state of the art. Toàn bộ mã vẫn là prototype nghiên cứu local.

Kiểm chứng release: **46 tests Python + 4 tests Rust**; bộ nghiên cứu có **1.192 lượt đo** (sáu input BTC khác nhau, không phải 1.000 input được benchmark solver). Ma trận strict cuối 130 lượt không có JSON lỗi, vượt giờ hoặc lỗi worker; các lỗi lịch sử vẫn được báo cáo riêng. CLI offline release đạt **25 bộ / 76,31% / 113,82 giây** trên một development input ở một P core. Đây là smoke, không phải bằng chứng cải thiện chất lượng do thay thuật toán. Xem [tổng hợp](research/upgrades/benchmarks/SUMMARY.md).

## Chạy ngay trên máy hiện tại

Mở PowerShell tại thư mục dự án:

```powershell
# CLI độc lập, không cần backend, frontend hoặc Internet
.venv/Scripts/python.exe solver.py vendor/ITHackathon/train/set_000286.json runs/solution.json --time-limit 30 --seed 42

# Kiểm tra JSON đã xuất bằng validator độc lập
.venv/Scripts/python.exe scripts/validate.py vendor/ITHackathon/train/set_000286.json runs/solution.json

# Web App, sau đó mở http://127.0.0.1:8765
./scripts/start-studio.ps1
```

CLI tự dùng `.venv` của dự án nếu có; không tự tải dependency khi giải. Giao diện bắt buộc vẫn là:

```text
python solver.py input.json output.json
```

Mặc định M4, seed 42, tổng ngân sách CLI 120 giây. `--time-limit` nhận 0.2–120 giây. Các phương pháp: `M0`, `M1`, `M2`, `M3`, `M4`, `no-set`, `no-repair`, `no-adaptive`.

`output.json` chỉ chứa schema BTC: `placements`, `set_id`, `piece_id`, `vertices` hoặc `center`. Metadata nằm riêng trong `output.json.report.json`. Tọa độ float được in 12 chữ số sau dấu thập phân. Lời giải được kiểm tra sau khi làm tròn, trước khi lưu atomically.

## Cài đặt / build lại

Yêu cầu Python 3.13, Rust >= 1.90, Node >= 20.19 và pnpm. Các phiên bản thực tế nằm trong báo cáo môi trường benchmark và lockfiles.

```powershell
./scripts/bootstrap.ps1
```

Script clone đúng commit các nguồn tham chiếu, áp dụng patch timeout đã khai báo, cài dependency, build engine và frontend. Đọc [LICENSES.md](LICENSES.md) trước khi phân phối lại binary/source bên thứ ba.

Máy hiện tại dùng Rust GNU và portable LLVM-MinGW trong `.tools/llvm-mingw`. Script build chuyển intermediate sang đường dẫn ASCII `%USERPROFILE%/.cache/sa-sparrow-target` để tránh lỗi GNU dlltool khi đường dẫn chứa tiếng Việt. Trên máy Windows mới, cần có LLVM-MinGW/dlltool hoạt động trong PATH; bootstrap không tự cài linker. Có thể dùng toolchain MSVC cùng Visual Studio Build Tools phù hợp.

Trên Linux/macOS: tạo `.venv`, cài `requirements.txt`, clone các commit trong `research/dataset-audit.json`, áp dụng patch, chạy `cargo build --release --locked`, rồi `pnpm install --frozen-lockfile` và `pnpm run build` tại `frontend/`. CLI Python và FastAPI dùng cùng source; nền tảng này chưa được kiểm thử thực tế trong phiên hiện tại.

```powershell
# Phát triển frontend: terminal thứ hai; proxy backend cổng 8765
cd frontend
pnpm dev
```

## Kiểm tra và benchmark

```powershell
.venv/Scripts/python.exe -m pytest tests -q
.venv/Scripts/python.exe scripts/audit_dataset.py
.venv/Scripts/python.exe scripts/benchmark.py --count 3 --time-limit 10 --seeds 42,123 --output research/benchmarks/pilot-final
```

Các tệp `research/splits.json` cố định 600 development / 200 validation / 200 held-out bằng seed 20261206. Đợt nâng cấp chỉ dùng held-out để xác nhận sau khi khóa cấu hình/lựa chọn; không tinh chỉnh bằng kết quả held-out. Xem báo cáo nâng cấp để phân biệt với pilot development ban đầu. Thí nghiệm có `comparison_eligible=false` là chẩn đoán, không dùng cho kết luận so sánh.

Worker phân tích web công khai của BTC có thể chạy offline sau khi đã tải asset về:

```text
node scripts/check_btc_web.mjs input.json output.json
```

Đây là **worker web + adapter**, không phải checker nộp bài chính thức. Validator của Studio cũng được ghi rõ là validator nội bộ. Xem [RESEARCH.md](RESEARCH.md) và [BENCHMARK.md](BENCHMARK.md).

## Các màn hình

- **Overview:** chỉ số của lần chạy thật, giới hạn diện tích và thông tin kiểm chứng.
- **Datasets:** import JSON, xem các mảnh gốc, quantity, diện tích, convexity. Catalogue chỉ hiển thị development và file import.
- **Optimization:** Run/Stop/Reset; SSE báo trạng thái thật; SVG theo tỷ lệ, trục y hướng lên, zoom/pan/hover, tô màu theo loại/bộ; export JSON hợp lệ tốt nhất.
- **Benchmark:** chạy tuần tự các baseline/ablation, biểu đồ từ số liệu thực tế và export CSV.
- **Industrial Impact:** dùng kết quả benchmark cùng dataset để ước tính số tấm và chi phí vật liệu theo đơn hàng. Ước tính được gắn nhãn rõ.

## Giới hạn prototype

Hàm mục tiêu là heuristic, không chứng minh tối ưu và không tuyên bố vượt state-of-the-art. Giới hạn trên diện tích không bao gồm khe cắt. Search dùng `f32`, đầu ra dựng lại từ hình học gốc bằng `f64`, rồi validator độc lập quyết định lưu. Circle dùng đa giác ngoại tiếp 96 cạnh trong search và bán kính thật trong kiểm chứng.

Search chủ động để khe 1.06 mm và inset mép khoảng 0.53 mm; điều này bảo thủ hơn đề, có thể bỏ lỡ cách xếp sát biên. Input chuẩn hỗ trợ polygon đơn không lỗ, tối đa 256 đỉnh, circle bán kính nguyên >=1. Các container nhỏ hơn chuẩn được cho phép để kiểm thử, còn dataset thi đã xác minh đều 6000 × 1500 mm.

CLI, web và benchmark có watchdog ngoài tiến trình, giữ checkpoint hợp lệ khi hết giờ; vẫn cần đo trên phần cứng chấm chính thức. Web chạy local một job tại một thời điểm, lưu kết quả ở `runs/`; không có đăng nhập, thanh toán hoặc hạ tầng multi-user production.

## Tài liệu

[ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md), [ALGORITHM.md](ALGORITHM.md), [BENCHMARK.md](BENCHMARK.md), [LICENSES.md](LICENSES.md), [AI_USAGE.md](AI_USAGE.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).

Mọi mã tự phát triển trong prototype phải được khai báo là mã có trước cuộc thi. `scripts/precontest_manifest.py` tạo manifest SHA-256 và archive local; việc này không tự chứng minh hoặc tự cấp phép sử dụng mã ở chung kết.

Bản kê local: [manifest](research/precontest/manifest.json), [snapshot source](research/precontest/source-snapshot.zip). Snapshot source không chứa runtime, binary hoặc clone `vendor/`; project hiện tại đã build sẵn, còn máy mới cần thực hiện setup trước khi chạy offline.
# DAM-Sparrow research augmentation

The stable SA-Sparrow CLI and Studio remain available. A separately built experimental engine preserves an untouched original Sparrow baseline and the pre-upgrade SA version. Read [ALGORITHM_UPGRADES.md](ALGORITHM_UPGRADES.md), [SPARROW_LIMITATION_AUDIT.md](SPARROW_LIMITATION_AUDIT.md), [MODULE_ACCEPTANCE_REPORT.md](MODULE_ACCEPTANCE_REPORT.md) and [REGRESSION_REPORT.md](REGRESSION_REPORT.md) before interpreting a module as an improvement.

```powershell
# After the existing project bootstrap; fetch/build steps need network only once.
./scripts/build-upgrades.ps1
python dam_solver.py input.json output.json --variant D0 --time-limit 120 --seed 42
```

Experimental flags are selected through named benchmark variants E1–E7 / E8-trial. D0 is the all-off carrier control; it differs from the frozen B2 scheduler. No experimental module is automatically enabled in Studio. Solving remains offline. The real-engine benchmark suite, per-run JSON/checksums and acceptance decisions are separate from the original pilot; no synthetic results replace measured runs.



```powershell
# Explicit leave-one-out and pipeline experiments; never selected from held-out scores.
python ablation_solver.py input.json output.json --variant A-no-motif --time-limit 30
python ablation_solver.py input.json output.json --variant IO1 --time-limit 30
```

`dam-sparrow.exe` corresponds to frozen D0-v3; `dam-sparrow-snapshot.exe` is built from the current `engine-upgrades` source with optional snapshot reuse. `build-upgrades.ps1` keeps these names distinct. Use `-RebuildFrozenD0` to compile a copy of the frozen D0 source when its recorded executable is unavailable. Rebuilt executable bytes can differ from the recorded toolchain build; each benchmark records its actual hash.

The original pre-contest snapshot is never overwritten by the upgrade inventory. Generate a separate local source bundle with `python scripts/upgrade_source_manifest.py`; it includes patches and frontend build configuration and remains an internal byte inventory, not independent proof of development time.

Bản kê/bundle nâng cấp hiện tại: [latest.json](research/upgrades/precontest/latest.json). Báo cáo kiểm chứng release: [verification-release.json](research/upgrades/verification-release.json). Các bản chụp cũ được giữ nguyên.


Đợt Landing Page: palette lấy từ ảnh Nesty gốc, năm background xưởng may được tạo bằng ImageGen và lưu local. Chi tiết thiết kế, tài nguyên, kiểm thử và bảo toàn engine tại [research/landing/README.md](research/landing/README.md).
