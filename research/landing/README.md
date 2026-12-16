# Nestify Landing Page — 06/12/2026

Tham chiếu công khai: https://farmchain-pi.vercel.app/ và hai screenshot người dùng cung cấp. Đã quan sát thực tế chuỗi intro (ảnh nền toàn màn hình, brand blur-to-sharp, tagline nối tiếp, progress line, chuyển hero) và comic (các cảnh nối dọc, sticky horizontal navigation, mascot/speech bubbles). Giao diện được viết độc lập theo trình tự và bố cục quan sát được, không tuyên bố pixel-perfect hoặc sao chép source của trang mẫu.

## Kết quả

- Landing tại `/`, Studio tại `/#studio`; một CTA hero “Tạo sơ đồ cắt”. Không đăng nhập/đăng ký/CTA phụ.
- Giữ slogan đúng tiếng Anh **Maximum Fit - Minimum Waste**.
- Palette cobalt/violet/cyan/yellow lấy từ Nesty; mẫu pixel trong mascot-color-samples.json. Đồng bộ UI Studio qua CSS và palette hiển thị, không thay dữ liệu placements.
- Nesty gốc: wave/guide/insights/work/success/start; sáu PNG nguyên byte. Idle animation nhẹ liên tục, ngoại trừ reduced-motion.
- Comic: 01 Bài toán,02 Dữ liệu,03 Tối ưu,04 Kết quả,05 Sẵn sàng sản xuất; mỗi cảnh nền và pose riêng, hai speech bubbles stagger. Hình minh họa có nhãn, không phải benchmark/result giả.
- Intro4.4s có Skip/Escape và focus management; hero/scene reveal; smooth anchor navigation, theo dõi chương đọc; responsive và reduced-motion.
- Footer dùng đúng email/điện thoại/địa chỉ được cung cấp. Không tạo thành viên, đối tác hay thành tích giả.

## Tài nguyên được tạo

Built-in ImageGen, không dùng CLI/API key. Prompts đầy đủ: image-prompts.json. Final assets: `frontend/public/landing/workshop.jpg`, `data.jpg`, `optimize.jpg`, `result.jpg`, `production.jpg`. Background JPEG tổng khoảng1.85MB; bản gốc PNG giữ ở nơi công cụ tạo (asset-paths.json). Chỉ chuyển định dạng/nén web, không vẽ lại Nesty. Scene result là minh họa ý tưởng before/after, không thể dùng đánh giá feasibility hoặc chất lượng solver.

## Kiểm chứng

TypeScript/Vite production build đạt. API tests5 pass, một deprecation warning từ Starlette/httpx. Browser Chrome: desktop và viewport390×844; không overflow ngang, hero CTA duy nhất, Escape bỏ intro, năm anchor/active navigation, hội thoại và pose đúng, footer đúng, trở về trang đầu. Back/Forward trong một lượt M4 thật vẫn giữ App/SSE; xong có thể về Landing bằng nút trong sidebar.

Smoke thực tế qua CTA: set_000624.json,seed42,budget15s;24 bộ,67.9877% utilization,13.58s report runtime; tải JSON qua endpoint hiện có và validator độc lập xác nhận valid. Dữ liệu ở integration.json và smoke-solution.json. Không console error trong smoke. Không coi đây là nghiên cứu cải thiện chất lượng hoặc dùng unit tests thay benchmark.

Protected code hashes và sáu PNG Nesty được kiểm tra theo preservation-before/after.json. Không sửa backend,sa_sparrow,src Rust,engine-baseline,engine-upgrades,baseline,binary hay benchmark lịch sử. Snapshot frontend-before.zip giữ giao diện trước lần chỉnh này. Không publish hoặc ghi đè snapshot nghiên cứu trước đó.
