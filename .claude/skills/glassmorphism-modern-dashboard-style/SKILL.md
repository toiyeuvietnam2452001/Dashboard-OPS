---
name: glassmorphism-modern-dashboard-style
description: "GlassmorphismModern dashboard style: cách thiết kế biểu đồ và dashboard theo phong cách kính mờ hiện đại (glassmorphism, soft gradient, pill/chip), biểu đồ kết hợp cột + đường hai trục (combo chart dual-axis), cột nhóm có đường tham chiếu, số ghi trực tiếp không bị che, xem chi tiết khi trỏ/bấm (details on demand), hiệu ứng xuất hiện lần lượt (staggered animation) và tự chuyển sang dạng thẻ trên điện thoại. Dùng khi người dùng muốn vẽ hoặc thiết kế lại biểu đồ, dashboard, ô KPI theo \"GlassmorphismModern dashboard style\", \"kiểu biểu đồ tab Training\", \"glassmorphism\", hoặc yêu cầu biểu đồ hiện đại, bắt mắt, dễ hiểu, có hiệu ứng đẹp và không che số liệu."
---

# GlassmorphismModern dashboard style

Phong cách biểu đồ đã dùng cho tab Training của OPS Readiness Dashboard (21/12/2026). Người dùng đã duyệt và đặt tên phong cách này. Đây là cách kết hợp nhiều xu hướng, không phải một chuẩn có tên chính thức:

- **Glassmorphism**: khung trong mờ, viền mảnh, vệt sáng nhẹ theo màu chủ đạo.
- **Soft gradient**: cột chuyển màu, đầu cột bo tròn.
- **Pill/chip**: số %, chú giải và nút dạng viên bo tròn.
- **Direct labeling**: số ghi ngay trên cột.
- **Details on demand + focus/context**: trỏ hoặc bấm vào một nhóm thì nhóm đó nổi lên, các nhóm khác mờ đi.
- **Staggered motion**: các thành phần xuất hiện lần lượt.
- **Responsive card layout**: màn hình hẹp tự chuyển sang dạng thẻ.

Mô tả ngắn để giao cho người khác: *"Glassmorphism dashboard, combo chart dual-axis, direct labels, hover highlight, staggered animation, responsive card layout on mobile."*

## Nguyên tắc bắt buộc

1. **Không che bất kỳ số liệu nào trong biểu đồ.** Đây là yêu cầu gốc của người dùng.
   - Không dùng tooltip nổi đè lên vùng vẽ. Khi trỏ, bấm hoặc focus vào một nhóm, cập nhật **vùng đọc số (read-out) nằm ngoài vùng vẽ**: các ô số phía trên đồ thị, hoặc một dải chip. Mặc định vùng này hiện số tổng; bấm một lần để ghim, bấm lại để bỏ ghim.
   - Nhãn số vẽ **sau cùng** và có viền nền cùng màu khung (`paint-order: stroke`, stroke 4px màu panel).
   - Đặt từng nhãn bằng phép kiểm tra va chạm. Không được chạm:
     - chấm dữ liệu (dùng bán kính thật cộng thêm khoảng đệm);
     - đường % (lấy mẫu điểm dọc theo path bằng `getPointAtLength`, cách 2px một điểm);
     - đường tham chiếu nằm ngang;
     - nhãn khác.
   - Thứ tự thử vị trí: trên đầu cột → trong cột, sát đầu cột (chữ trắng; ở chế độ tối dùng chữ tối) → cao dần lên mỗi bước 5px.
   - Nhãn của đường tham chiếu (mức chung) đặt ở **lề phải**, có đường nối, tự đẩy xa nhau khi hai đường gần nhau.
   - Sau khi làm xong, kiểm tra bằng Playwright: hộp bao (bounding box) của mỗi nhãn số không giao với chấm, đường, đường nét đứt hay nhãn khác. Kiểm tra ở 1400px sáng và tối, 1024px, 390px.
2. **Cột quá hẹp để ghi số thì chuyển sang dạng hàng (thẻ).** Điều kiện là bề rộng nhãn số lớn nhất ≤ bề rộng một bước cột − 1.
   - Mỗi nhóm một thẻ: tên nhóm và ô %, rồi một thanh ngang cho từng chuỗi số liệu, **số đặt sau thanh** (lưới `nhãn | thanh | số`).
   - Đường tham chiếu trong dạng thẻ là vạch nét đứt nằm trong rãnh thanh, không bao giờ nằm trên chữ số.
3. **Số liệu lấy nguyên văn từ nguồn.** Không tự điền 0 cho nhóm mà file không có: vẽ ô gạch chéo "No data" kèm ghi chú dưới đồ thị. Đường % bị ngắt tại các nhóm này (`line.defined`).
4. **Dễ hiểu.**
   - Có chú giải dạng chip: trỏ vào chip thì chuỗi đó nổi lên, các chuỗi khác mờ còn khoảng 16%; bấm để giữ.
   - Đặt tên trục rõ ràng.
   - Có số tổng.
   - Thứ tự nhóm theo thứ tự người dùng đưa.
   - Nhóm có số liệu đứng liền nhau, nhóm không có số liệu xếp cuối.
5. **Hiệu ứng chạy một lần, khi biểu đồ cuộn vào màn hình** (IntersectionObserver, ngưỡng 0,2).
   - Máy bật giảm chuyển động (`prefers-reduced-motion`) thì không chạy hiệu ứng.
   - Khi in (`beforeprint`), vẽ lại biểu đồ ở trạng thái cuối.
   - Vẽ lại khi đổi kích thước thì không chạy lại hiệu ứng.
6. **Truy cập bằng bàn phím và trình đọc màn hình**:
   - mỗi nhóm có `tabindex=0`, `role=button` và `aria-label` đủ số liệu;
   - phím mũi tên trái/phải chuyển nhóm, Enter hoặc Space để ghim;
   - nút chuyển thang đo và chip chú giải có `aria-pressed`.

## Loại biểu đồ

- **Combo chart hai trục.** Dùng cho tiến độ khóa học bắt buộc theo nhóm.
  - Trục trái là số lượng (cột nhóm, ví dụ Planned / Earned / Balance).
  - Trục phải từ 0 đến 100% là đường % (ví dụ % COMP).
  - Mỗi nhóm có ô % đặt phía trên, thành một hàng riêng.
  - Miền trục trái là `max × 1,1` rồi làm tròn (`nice`), để nhãn không lấn lên hàng ô %.
- **Grouped column có đường tham chiếu.** Dùng để so sánh 2 chỉ số theo team, ví dụ Theory và OJT.
  - Các team được khoanh theo khối (ví dụ CPP | WHP), dưới khối ghi số tổng của khối.
  - Đường nét đứt thể hiện mức chung.
  - Có nút chuyển thang **"Fitted scale"** (`max × 1,2`) / **"0–100% scale"**; đổi thang thì cột chạy lại hiệu ứng nhanh hơn (0,55 lần thời gian gốc).

## Thông số giao diện

- **Khung vùng vẽ:**
  - bo góc 18px, viền `--gl-line`;
  - nền `radial-gradient(110% 80% at 50% 0%, accent 7%, transparent 62%)` phủ trên nền kính `--gl-bg2`.
- **Cột:**
  - path chỉ bo 2 góc trên (bán kính `min(6, rộng/3)`);
  - gradient dọc: đỉnh = màu chuỗi pha 70–74% với trắng, chân = màu chuỗi;
  - khi trỏ vào nhóm: `brightness(1.07) saturate(1.12)` kèm bóng đổ nhẹ.
- **Đường %:**
  - nét 2,6px, `curveMonotoneX`, đầu nét tròn;
  - bóng sáng `drop-shadow(0 3px 5px màu đường 40%)`;
  - chấm nền trắng viền màu đường, bán kính 5; khi được chọn thì phóng to 1,5 lần và tô đầy.
- **Ô % trên đầu nhóm:** cao 24px, bo 12px, nền màu đường 11%, chữ đậm 750; khi được chọn thì nền đậm, chữ trắng.
- **Lưới:** nét đứt `2 5`; nhãn trục cỡ 11,5px, dùng chữ số đều (`tabular-nums`); nhãn trục phải tô màu đường %.
- **Ô số (read-out):**
  - viền trên dày 3px theo màu chuỗi, số cỡ 22px đậm 700;
  - khi đang chọn một nhóm: viền đổi màu chuỗi, ô nhích lên 1px;
  - số chạy từ giá trị cũ sang giá trị mới trong 280ms.
- **Chip nhóm đang chọn:** mặc định nền accent nhạt; khi đang chọn thì nền accent, chữ trắng.
- **Nhóm khác khi đang chọn một nhóm:** độ mờ 0,3; nhóm được chọn có khung bo 14px, nền accent 8%.
- **Ô không có số liệu:** gạch chéo (pattern xoay 45°), viền nét đứt `4 4`, chữ nghiêng "No data".
- **Màu chuỗi gợi ý:**

  | Chuỗi | Chế độ sáng | Chế độ tối |
  |---|---|---|
  | Tổng | `#64748B` | `#94A3B8` |
  | Đã làm | `#0F766E` | `#34B3A0` |
  | Còn lại | `#EA8A5B` | `#F0A57E` |
  | Đường % | `#1D4ED8` | `#7FA8FF` |

  Chuỗi thứ nhất của biểu đồ so sánh dùng màu accent của tab; chuỗi thứ hai dùng teal `#0F766E` (chế độ tối `#5EC9B8`).
- **Chữ:** cùng một font với cả dashboard; tiêu đề khối 15px; mô tả 12,5px màu muted.

## Thông số hiệu ứng (d3 transition)

- **Cột:** mọc từ chân lên trong 1000ms, `easeCubicOut`. Trễ = thứ tự nhóm × 80ms + thứ tự chuỗi × 90ms.
- **Nhãn số:** đếm từ 0 lên và hiện dần trong 900ms, bắt đầu sau cột 150ms. Gộp hiện dần và đếm số vào **một** transition, vì hai transition cùng tên trên một phần tử sẽ ngắt nhau.
- **Ô %:** phóng từ 0,4 lên 1 trong 600ms (`easeBackOut(1.7)`), trễ 500ms + thứ tự × 80ms; số % đếm lên.
- **Đường %:** vẽ dần bằng `stroke-dashoffset` trong 1300ms (`easeCubicInOut`), trễ 800ms; xong thì xoá `dasharray`.
- **Chấm:** bán kính từ 0 lên 5 trong 500ms (`easeBackOut(2.2)`), trễ 900ms + thứ tự × 120ms.
- **Ô số:** đếm lên trong 1200ms.
- **Đường tham chiếu:** kéo dài từ trái sang trong 1000ms; nhãn ở lề hiện sau 1500ms.
- **Dạng thẻ:** thẻ trượt vào (animation `backwards`, trễ thứ tự × 70ms); thanh lớn dần bằng `scaleX` trong 1000ms `cubic-bezier(.22,1,.36,1)`; số đếm lên.

## Cách làm

1. Đọc số liệu nguyên văn từ nguồn và kiểm tra dòng tổng bằng tổng các nhóm.
2. Dựng phần đầu: dải read-out, các ô số, chip chú giải, khung vùng vẽ, ghi chú cho nhóm không có số liệu.
3. Tính bề rộng khả dụng, rồi chọn dạng cột hoặc dạng thẻ theo nguyên tắc 2.
4. Vẽ theo thứ tự: lưới và trục → khung chọn của từng nhóm → cột → đường cơ sở → đường % và chấm → ô % → tên nhóm → **nhãn số (sau cùng, có kiểm tra va chạm)**.
5. Gắn tương tác: trỏ chuột / bấm / focus / phím mũi tên; rời chuột khỏi vùng vẽ thì trả về số tổng (trừ khi đang ghim).
6. Nếu chưa chạy hiệu ứng: đưa các thành phần về trạng thái đầu (cột cao 0, nhãn mờ và bằng 0, đường ẩn, chấm bán kính 0), đăng ký IntersectionObserver, khi cuộn tới thì chạy hiệu ứng.
7. Kiểm tra bằng Playwright:
   - không lỗi trang, không tràn ngang;
   - không nhãn nào va chạm;
   - đủ các trường hợp sáng, tối, tiếng Việt, 1024px và 390px;
   - chụp một ảnh khi hiệu ứng đang chạy dở và một ảnh khi trỏ vào nhóm.

## Mã tham khảo

- `references/combo-chart.js`: bộ hàm dùng chung `TC` (`anim`, `wait`, `now`, `bar`, `free`, `sample`, `grad`, `count`) và biểu đồ combo hai trục đầy đủ, gồm cả dạng thẻ.
- `references/grouped-chart.js`: biểu đồ cột nhóm có đường tham chiếu, nút chuyển thang đo và dải read-out.
- `references/chart-styles.css`: toàn bộ CSS (gradient, viền nền chữ, ô số, chip, dạng thẻ, chế độ tối, in ấn).

Các file này phụ thuộc các hàm của dashboard (`H.el`, `H.num`, `L`, `cuReduce`, `cbSrc`…) và thư viện d3 v7. Khi dùng ở nơi khác thì thay các hàm này cho phù hợp, giữ nguyên các nguyên tắc ở trên.
