# Nguồn gốc và giấy phép

Không có hành động công khai repository hoặc chuyển quyền sở hữu mã tự phát triển trong phiên này. Tệp này là bản kê kỹ thuật nguồn sử dụng, không thay cho việc đọc giấy phép khi phát hành/thương mại hóa.

| Thành phần | Nguồn / phiên bản | Giấy phép / trạng thái |
|---|---|---|
| Sparrow | JeroenGar/sparrow, commit trong audit, 0.3.0 | MIT, giữ `vendor/sparrow/LICENSE` |
| jagua-rs | JeroenGar/jagua-rs, 2.0.0 | MPL-2.0, giữ LICENSE và nghĩa vụ source theo file |
| PackingSolver | fontanf/packingsolver; Python wheel 0.1.1411 | MIT cho dự án chính; dependencies đi kèm cần giữ notices |
| Dataset BTC | miqua2308/ITHackathon | Không thấy LICENSE riêng trong repo đã clone; dùng dữ liệu được BTC công bố cho nghiên cứu cuộc thi, không tự cấp license mới |
| Worker checker web | Asset công khai của demo BTC, hash trong RESEARCH | Không thấy license phát hành source riêng; tải local để kiểm chứng, không nhận làm mã tự viết |
| Shapely / GEOS | Python requirements; GEOS đi kèm wheel | BSD-3-Clause / LGPL-2.1-or-later; giữ notices của distribution |
| NumPy / Pandas | Python requirements | BSD-3-Clause |
| FastAPI | Python requirements | MIT |
| Starlette / Uvicorn / pytest | Dependency graph thực tế | BSD-3-Clause / BSD-3-Clause / MIT |
| Pydantic / httpx / psutil | Python requirements | MIT / BSD-3-Clause / BSD-3-Clause |
| React / React DOM | package.json, lockfile | MIT |
| TypeScript / Vite / Lucide | package.json, lockfile | Apache-2.0 / MIT / ISC |
| Rust std / crates | Cargo.lock | Mỗi crate có license riêng; nhiều crate MIT/Apache-2.0; lockfile không thay thế notice inventory |
| LLVM-MinGW portable | mstorsjo/llvm-mingw release 20261202 | Toolchain build local; LLVM/Mingw licenses nằm trong distribution; không phải runtime engine source tự phát triển |

## Patch và mã tự phát triển

Mã first-party: `src/`, `sa_sparrow/`, `backend/`, `frontend/src/`, CLI, các script, tests, tài liệu. Toàn bộ là mã prototype được tạo trước cuộc thi, với hỗ trợ AI như khai báo trong AI_USAGE.md. Không nhận phần kế thừa sampling, GLS, collision proxy hay geometry của upstream là đóng góp mới.

Sparrow có đúng một patch một dòng: thêm `!term.kill()` vào điều kiện vòng inner separation. Patch lưu tại `patches/sparrow-deadline.patch`; MIT notice nguồn vẫn nguyên. jagua-rs không bị sửa. Không thay license của các tệp bên thứ ba bằng license chung của dự án.

### Phần nâng cấp DAM-Sparrow

Đoạn trên mô tả engine SA ban đầu. Nâng cấp giữ nguyên bản đó ở B2. `vendor/sparrow-original` là checkout đối chứng sạch tại commit đã ghi; `vendor/sparrow-augmented` là checkout riêng áp dụng `patches/sparrow-augmentation.patch`. Patch MIT bổ sung seam candidate tùy chọn, telemetry và kiểm tra deadline, không xóa native sampling/descent/GLS/exploration/compression. Module `augmentation.rs` đi kèm patch; notices MIT upstream vẫn được giữ. `engine-baseline`, `engine-upgrades`, `dam_solver.py`, prepared validator và harness mới là mã của project với hỗ trợ AI.

Ba write-up Kaggle đã đọc qua nội dung primary được search index cung cấp sau khi trang live chỉ trả JavaScript shell. Không sao chép code excerpt, CSV bố cục, notebook hoặc source của tác giả; không suy diễn license mã từ việc bài viết công khai. Công thức relative rigid transform và các ý tưởng motif, QMC, annealing được dẫn nguồn trong `RESEARCH_REFERENCES.md`; phần tổng quát hóa nhiều loại/demand là prototype tự viết, chưa khẳng định tính mới học thuật. Elkeran chỉ truy cập được abstract/highlights/introduction và metadata, không có toàn văn để tái sử dụng.

Dependency lockfiles riêng cho B0/B1/DAM nằm trong source/provenance. So sánh source jagua published 2.0.0 với checkout local ghi ở `research/upgrades/jagua-published-comparison.json`; chỉ phát hiện khác biệt một file BPP, không nằm trong đường giải SPP của adapter. Không nhập một collision engine SAT thay cho jagua.

`vendor/` chứa clone local bị gitignore để tránh vô tình commit nested repository. Bootstrap khôi phục đúng commit và patch; khi đóng gói solver offline để phân phối cần đưa notices/source theo đúng dependency licenses, binary đúng nền tảng và Python wheels được cấp phép. Prototype chưa có bộ phân phối competition-ready hoặc kiểm toán dependency license hoàn chỉnh cho commercialization.

C0 rational/interval bounds, conditional production wrapper and process/publication helpers are independently written first-party engineering code with AI assistance. They use classical mathematics and standard library APIs; no claim of a new theorem or copied Kaggle implementation is made.


## Nestify và mascot Nesty

Logo bốn ô của Nestify được viết mới bằng SVG trong dự án. Sáu PNG Nesty do người dùng cung cấp được sao chép nguyên byte; tên gốc và SHA-256 nằm tại `research/ui/mascot-assets.json`. Chưa có tài liệu giấy phép công khai riêng cho các ảnh này; quyền sử dụng/phân phối cần được chủ sở hữu xác nhận khi phát hành. Tham chiếu Farmchain chỉ ở mức bố cục/màu sắc; không đưa mã/ảnh/logo Farmchain vào dự án.


## Background Landing Page Nestify

Năm background là ảnh được tạo mới bằng built-in ImageGen theo yêu cầu người dùng; prompts và asset hashes lưu trong research/landing/. Không sử dụng ảnh hoặc logo FarmChain. Các PNG Nesty vẫn là tài nguyên người dùng cung cấp, giữ nguyên byte như manifest đợt UI trước. Background minh họa không phải dữ liệu hay đáp án benchmark.


## Final release distribution

Cloudflared2026.12.0 is bundled unchanged, SHA-256 verified against its GitHub release digest. Apache2.0 notice: .tools/cloudflared-LICENSE; source: https://github.com/cloudflare/cloudflared/tree/2026.12.0 . The local gateway, Vercel relay, release packaging and connection scripts are first-party code developed with AI assistance. Earlier prototype documentation remains historical; README.md and release-evidence/SUMMARY.md describe this release. No FarmChain code/assets or Vercel credentials are shipped.

BTC web analysis worker is preserved byte-for-byte in research/sources/layoutAnalysis.worker.js for reproducibility. Source is the previously recorded public BTC demo worker; no additional redistribution license or official submission-checker certification is inferred.


Be Vietnam Pro (Google Fonts) is self-hosted under the SIL Open Font License1.1; full notice: frontend/public/fonts/OFL.txt, also bundled in dist and Vercel public assets. Source: https://github.com/google/fonts/tree/main/ofl/bevietnampro .
