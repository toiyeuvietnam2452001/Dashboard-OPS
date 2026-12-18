# OPS Readiness Dashboard: hướng dẫn cho phiên làm việc mới

Tài liệu bàn giao giữa các phiên Claude. Đọc hết trước khi làm. Người dùng là phòng Vận hành Khai thác (OPS) PQPOC, viết tiếng Việt và xưng "anh"; Claude trả lời tiếng Việt.

- Dashboard: https://ops-pqpoc.vercel.app
- Repo: `toiyeuvietnam2452001/Dashboard-OPS`, nhánh `main`. Repo **public**: không đổi visibility, không đưa thông tin cá nhân (tên, email) vào repo.
- Notion: trang **OPS Dashboard Data** (`405522d7e51f809a879ece6c52b97ad4`), mỗi hạng mục là một bảng; ID trong `tools/notion-sources.json`.
- **Nhật ký làm việc** (Notion, trang con của OPS Dashboard Data): `438522d7e51f810d8cd8f5464d99ab0c`. **Đầu mỗi phiên: đọc trang này cùng CLAUDE.md** để nắm việc đã làm và việc đang chờ.

## 1. Quy tắc làm việc của người dùng (bắt buộc)

1. **Không tự suy diễn rồi kết luận.** Số liệu và trạng thái lấy nguyên văn từ nguồn. Gặp chỗ chưa rõ hoặc nguồn mâu thuẫn thì **hỏi lại**; hiển thị cả hai số kèm ghi chú, không tự chọn.
2. **Chính xác tuyệt đối** khi nhập số từ ảnh, Excel hoặc PDF. Nhập xong phải đọc lại để đối chiếu: so Notion, rồi so `data.json` sau khi đồng bộ.
3. **Mọi chữ trên dashboard viết bằng văn viết, chuyên nghiệp**, không dùng văn nói. Người dùng từng dừng một lần viết lại hàng loạt: muốn viết lại nội dung của người khác thì **đề xuất trước, chờ duyệt**.
4. **Không bao giờ yêu cầu dán token/secret vào chat.**
5. **Xoá dữ liệu Notion phải được xác nhận rõ ràng.**
6. Không gắn nhãn sai: "OOSS Contractors" **không phải** Outsource. Outsource là một phần của Offshore, nhưng Offshore không nhất thiết là Outsource. Không tự thêm nhãn như "PQ staff".
7. **Không đánh số hạng mục và mục con trên giao diện** (đã bỏ "1. Manpower", "2.1", "6.1"…). Chỉ giữ cột STT/No. trong bảng và số bước/giai đoạn để đối chiếu với file gốc.
8. Bên IT lưu ý: AI là dịch vụ bên thứ ba nên cần chủ dữ liệu đồng ý. Tôn trọng điều này khi đề xuất tích hợp mới.
9. **Cập nhật nhật ký liên tục (người dùng yêu cầu 16/12/2026).** Sau mỗi yêu cầu đã xử lý xong (kể cả câu hỏi có quyết định, hoặc việc không làm được), thêm mục vào trang Nhật ký làm việc trên Notion, ngay trong lượt đó, không đợi cuối phiên:
   - Ghi dưới tiêu đề ngày (`## dd/mm/yyyy`, tạo mới nếu chưa có), theo mẫu: **tên việc**, dòng "Yêu cầu", dòng "Kết quả" (số liệu, quyết định người dùng chốt, nơi đã sửa).
   - Cập nhật mục "Việc đang chờ người dùng trả lời" ở cuối trang: thêm câu hỏi mới, xoá câu đã được trả lời.
   - Dùng `notion-update-page` lệnh `update_content`/`insert_content`, không ghi đè cả trang. Không ghi thông tin cá nhân (tên, email).
   - Quyết định đã chốt vẫn phải ghi vào CLAUDE.md như trước; nhật ký là bản theo thời gian, CLAUDE.md là bản tổng hợp kỹ thuật.

## 2. Kiến trúc và luồng dữ liệu

```
Claude nhập số vào Notion ──> api/data.js trên Vercel đọc Notion trực tiếp (NOTION_TOKEN, đệm 60 s)
Claude sửa code tools/page.html ──> build ra index.html ──> push GitHub ──> Vercel tự deploy
GitHub Action sync-notion.yml (15 phút/lần, có thể chạy tay) ──> data.json (dự phòng) + history/<ngày>[/<giờphút>].json
```

- `tools/page.html`: **nguồn duy nhất** của giao diện (CSS, HTML, JS). Không sửa thẳng `index.html`.
- Build: `python3 tools/build.py tools tools/data .`, ghi ra `index.html`. Sau khi sửa `page.html` luôn build lại và commit cả hai file.
- `tools/data/<id>.json`: dữ liệu dự phòng nhúng vào trang, phải khớp Notion.
- `tools/i18n-vi.json`: `ui` = chữ cố định trong HTML (khoá là câu tiếng Anh nguyên văn, đã trim); `data` = nhãn lấy từ Notion. Chữ sinh từ JS dùng `L('EN', 'VI')`, nhãn dữ liệu dùng `D(text)`.
- `lib/notion.js`: đọc Notion, gồm bảng `SORTS` (thứ tự dòng theo bảng) và `cell()` (date chỉ lấy ngày bắt đầu).
- Các script là IIFE riêng. `window.dash` cung cấp `dash.data(id)` (trả `{status, data}`), `dash.calc(...)`, `dash.onData`, `H.*` (định dạng ngày/số), `L`, `D`.

**Thêm một bảng Notion mới phải sửa 5 chỗ:**
1. `tools/notion-sources.json`: `database` (id không gạch) và `data_source` (uuid). File thụt lề 1 khoảng trắng.
2. `lib/notion.js`, bảng `SORTS`.
3. `tools/build.py`, danh sách `IDS`.
4. `tools/data/<id>.json`: dữ liệu dự phòng.
5. Tab Thay đổi trong `page.html`: danh sách bảng (tên EN/VI, tab), `KEYS` và `rowLabel`.

**Kiểm tra sau khi sửa:**
- Chạy thử: copy `index.html` và `data.json` vào một thư mục, chạy `python3 -m http.server`, chụp bằng Playwright (sáng, tối, 390px, `?lang=vi`). Chặn `**/api/**` để dùng `data.json`. Kiểm tra trang không tràn ngang (`scrollWidth - innerWidth = 0`) và không có lỗi trang.
- Đồng bộ Notion bằng tay: `gh api -X POST repos/toiyeuvietnam2452001/Dashboard-OPS/actions/workflows/sync-notion.yml/dispatches -f ref=main`. Đợi run xong, `git pull`, rồi so `data.json` với `tools/data/*.json`. (gh GraphQL bị chặn, chỉ dùng `gh api` REST.)
- Trạng thái deploy: `gh api repos/<repo>/commits/<sha>/statuses --jq '.[0].state'`.
- Commit kết thúc bằng 2 dòng attribution do hệ thống cung cấp. Trước khi push chạy `git pull --rebase`, vì Action đẩy commit "Sync report data from Notion" thường xuyên.

## 3. Giao diện hiện tại (đến 26/11/2026)

Tab, mỗi tab có màu riêng qua `[data-page]`: Overview, Manpower, Training, Applications, Certificates & licenses, Procedures, Logistics & services, Contracts, Coordination, ORR checklist, Preservation & commissioning. Tab Changes chỉ hiện khi chủ sở hữu đăng nhập.

**Thiết kế chung:**
- Mọi trang theo phong cách kính (glass) giống Overview: section có lớp `.gl`, nền chuyển màu nhiều vệt sáng theo màu tab; thẻ và ô KPI trong mờ.
- Thẻ con bên trong (17/12/2026, người dùng yêu cầu mọi thẻ glassy): nhóm bề mặt trung tính (ô EDMS, dòng thời gian, ô tổng hợp Commissioning/ORR, báo cáo VR, bảng…) nhận nền kính `--gl-bg2` + `backdrop-filter`; nhóm có màu ý nghĩa (cảnh báo, ghi chú) giữ màu nền, chỉ thêm hiệu ứng kính. Không ghi đè màu viền trái/trạng thái. Thêm thẻ mới thì thêm lớp vào danh sách `.gl :is(...)` tương ứng.
- Thẻ có dải tiêu đề `.ops-bcard` + `h2.ops-banner`; đầu trang là hàng ô KPI `.ops-tiles`, dựng bằng `kpiTile()`.
- Chuyển tab: ô màu trượt `.ops-tab-ind`; trang trượt vào theo hướng di chuyển, các khối hiện lần lượt.
- Hiện dần khi cuộn (17/12/2026, người dùng yêu cầu, mọi tab kể cả Overview): các khối chính nằm dưới màn hình đầu tiên ẩn mờ, khi cuộn tới thì hiện dần từ mờ sang rõ, nhích lên nhẹ (`rvSetup` gọi trong `showPage` và lúc mở trang; lớp `.rv`/`.rv-in`/`.rv-done`). Khối trong lưới (`RV_GRID`) hiện lần lượt; khối cao hơn màn hình thì hiện từng phần con thay vì cả khối. Tắt khi người xem chọn giảm chuyển động; khi in hoặc đổi tab thì hiện hết. Thêm kiểu lưới mới thì thêm vào `RV_GRID`.
- Số chạy (count-up): Overview dùng `ovCountUp`; các trang khác dùng `pageCountUp`, chạy khi khối cuộn vào màn hình, thanh và vòng tròn lớn dần, ngày tháng giữ nguyên, khi in thì hiện ngay giá trị cuối.
- Logo và favicon nhúng base64 trong `build.py`.
- **Chữ thống nhất (18/12/2026, người dùng yêu cầu)**: mọi tab dùng một font IBM Plex Sans (kể cả số lớn `.ops-big`, tiêu đề trang, ô mã tài liệu, chữ trong SVG; không còn serif/monospace). Mỗi vai trò một cỡ: dải tiêu đề thẻ và tiêu đề khối 18px; nhãn nhóm viết hoa 13px; tiêu đề thẻ con h3 15px; tiêu đề mục h4/summary 14px; nội dung p/li/td/th 12,5px. Khối CSS "Typography" ở cuối `<style>` của page.html áp đặt các cỡ này; thêm thành phần mới thì theo đúng thang này. Màu riêng từng tab giữ nguyên.

**Nội dung từng tab (tóm tắt):**
- **Overview**: 2 khối lớn (ORR, Manpower), thẻ 10 hạng mục có RAG, mục Cần chú ý, mục Mốc tiến độ.
  - Khối cuối "Natural gas fields of the world" (17/12/2026, đổi tên từ "Major gas fields of the world" theo yêu cầu người dùng, `#card-gasmap`, bảng `gas_fields`): quả địa cầu canvas (d3 `geoOrthographic`), ranh giới quốc gia từ `assets/world-110m.json` (world-atlas 2.0.2, Natural Earth, giải mã TopoJSON ngay trong trang, không thêm thư viện). Kéo xoay có quán tính, tự xoay chậm khi không thao tác (tắt khi người xem chọn giảm chuyển động), nút phóng to/thu nhỏ/về ban đầu, phím mũi tên và +/−. Ô tổng hợp đếm theo `section`; lọc theo nhóm; danh sách bấm để bay tới mỏ và mở thẻ thông tin (trữ lượng, toạ độ, vị trí ước lượng). Chấm đặc = có toạ độ công bố, vòng = `approx`. Chỉ vẽ lại khi khối đang hiện trên màn hình.
- **Manpower** (`manpower`, `manpower_groups`, `staffing`):
  - Nguồn chính: Excel "Mob Plan and Actual OPS 11Nov2026", sheet Ramp Up Chart_02.
  - Ô Outsource (Offshore) **tạm lấy từ file Presentation** (9/38), dùng bảng `staffing`.
  - Biểu đồ ramp-up dùng hàm riêng `mpChart` (không dùng `lineChart`): vùng thiếu hụt tô màu, chú thích tháng thực tế gần nhất, nút 24 tháng / Toàn kỳ. Tháng chưa có thực tế để trống, không kéo số cũ sang.
- **Training**: ma trận HSE, Đào tạo bắt buộc (6 vòng tròn), lịch đào tạo vendor (dòng thời gian), CBTA theo CPP/WHP, danh mục module, bảng CBTA theo team, dòng cập nhật CBTA (workstreams, item CBTA).
- **Applications** (`workstreams` area Applications, `cmms`, `edms_*`):
  - Thẻ cho PDMS, AIMS, OSCC, HRIS, EAM/SAP, CMMS (OA), OMS, EDMS Portal.
  - Dạng thu gọn (18/12/2026, người dùng yêu cầu): mỗi hệ thống là một dòng `details.ops-ap` (mũi tên, biểu tượng, tên, trạng thái một dòng, cột phải là số chính: tiến độ giai đoạn theo `APP_PROGRESS`, % thực tế TB của CMMS, % tổng EDMS, hoặc nhãn "Status update"/"No information"). Mặc định thu gọn, nút "Expand all" (`apOpen`, `apSyncBtn`), khi in thì mở hết. Thẻ "EDMS Portal implementation" và "AIMS implementation schedule" (`.ops-fold`) mặc định chỉ hiện dải tiêu đề, bấm dải để mở; liên kết "Project schedule ↓"/"Schedule and weekly activities ↓" tự mở thẻ (`apOpenFold`).
  - Khối "Triển khai EDMS Portal": tiến độ giai đoạn, việc chờ PQPOC phê duyệt, hoạt động trong tuần, lịch dự án kèm dòng thời gian.
- **Certificates & licenses** (`permits`, 54 giấy phép, 8 team): ô KPI, lọc theo team, tìm kiếm. Tên team bỏ tiền tố số khi hiển thị.
  - Giao diện trực quan (16/12/2026): ô KPI (tổng, đã ghi ngày cấp, hạn gia hạn gần nhất, ngày hết hạn gần nhất); thẻ "Register status by team" (thanh 100% và thanh từng team, bấm để lọc); thẻ "Issuing authority" (biểu đồ tròn); thẻ "Validity and renewal timeline" (thanh hiệu lực ngày cấp → hết hạn, hình thoi = hạn gia hạn, vạch = ngày số liệu); danh mục dạng danh sách hoặc bảng (nút List/Table).
  - Danh mục dạng danh sách (17/12/2026, người dùng thấy dạng thẻ quá dày): mỗi team là một khối kính `details.ops-pm-tm` thu gọn được (tên team, số giấy phép, thanh tình trạng, số theo nhóm hồ sơ, hạn gần nhất); mặc định thu gọn, nút "Expand all"; khi lọc team hoặc tìm kiếm thì tự mở. Mỗi giấy phép là một dòng `.ops-pm-r`: STT, tên + mô tả (tối đa 2 dòng) + số hiệu/gia hạn/ghi chú, giàn, cơ quan cấp, cột hiệu lực (nhãn trạng thái, thanh hiệu lực, ngày hết hạn, còn bao lâu). Trạng thái mở của từng team lưu trong `pmOpen`. Khi in thì mở hết.
  - Thẻ "Construction certificates" (17/12/2026, hàm `drawConstruction`, bảng `construction_certs` và `construction_cert_notes`): ô tổng hợp; ma trận công trình × phạm vi (thẩm định thiết kế LR / lắp đặt chân đế VR / lắp đặt topside VR), bấm ô để mở tài liệu; dòng thời gian (thoi = ngày phát hành LR, thanh = thời gian kiểm tra VR); khối điều kiện LR (2.1 và 4 điểm lưu ý 3.1–3.4); bảng 4 tài liệu LR; thẻ 3 báo cáo VR (kết quả, vị trí chân giàn, mã thợ hàn chưa có xác nhận IACS, tồn tại/khuyến nghị, ghi chú). Trạng thái chỉ theo tài liệu: LR = đã thẩm định; VR = đạt yêu cầu, hoặc còn ngoại lệ khi có `pending_ids`. `coverage` dạng `GIÀN|design/jacket/topside;…`; `positions` dạng `Jacket|Easting|Northing|adjacent|diagonal;…`; `outstanding` mỗi dòng một ý.
  - Thẻ "Pressure vessel operation licences" (17/12/2026, hàm `drawPressureVessels`, bảng `pressure_vessels`, sheet Pre.Ves.Cert của Offshore Platform Permit Register): ô tổng hợp; ma trận thiết bị × trường (số đăng ký, tag, số GCN, ngày cấp, hết hạn, kiểm tra ngoài, kiểm tra trong): đã ghi / giữ chỗ (giá trị chứa "XXX", nhận bằng `PV_PH`) / chưa ghi; ô ngày tô màu theo ngày ghi (đã qua, trong 180 ngày, sau đó); danh sách mốc sắp tới (tự hiện khi có ngày). Giá trị giữ chỗ lưu nguyên văn trên Notion để team thay bằng số thật.
  - Nhóm hồ sơ (`pmRec`) chỉ dựa vào ngày đã ghi, không suy diễn: có ngày hết hạn / chỉ có ngày cấp / ghi "not issued yet" / chưa ghi ngày. Cột `status` trên Notion hiện trống; khi có giá trị, thẻ hiển thị nguyên văn.
- **Procedures** (`procedures`): HSE và General operation.
  - Thiết kế lại 17/12/2026, tách 2 phần Offshore và Onshore (người dùng yêu cầu chuyên nghiệp, trực quan, dễ hiểu). Đầu tab là 2 thẻ chọn lớn `#pc-site .ops-pc-sw` (vòng % trung bình, số quy trình, đã xong, chưa xong, thanh tỷ lệ); bấm hoặc phím mũi tên để chuyển (`pcSwitch`). Mỗi phần nằm trong `.ops-pc-sec` (`#pc-sec-off`, `#pc-sec-on`) có tiêu đề và câu nguồn.
  - **Offshore** (file Procedure_Preparation_1.xlsx, sheet "Procedures Offshore"): ô KPI (tổng, HSE, General operation, Lab); thẻ HSE và General operation dạng danh sách `.ops-pcl` (STT, tên, mã tài liệu, Document Hierarchy, Level, phụ trách, ghi chú, Start → Due, % hoàn thành), thanh tỷ lệ Issued/In progress/Not started, tìm kiếm và lọc; thẻ "Lab sampling and testing procedures" (22 phép thử nguyên văn, chỉ 4 dòng có trạng thái).
  - Dữ liệu Offshore: Notion là nguồn trạng thái. Người dùng chốt **không cập nhật Notion** (17/12/2026, nhắc 2 lần). Trước khi dừng, Notion đã có 4 cột mới `site`, `code`, `hierarchy`, `start_date`, điền cho HSE-01…40 và phần lớn GEN (GEN-01, 03, 04, 08 chưa); GEN-31 trên Notion đã thành Yes/100/"Issued". Phần thiếu lấy từ hằng `PROC_FILE` (`rows`: mã, hierarchy, ngày bắt đầu; `lab`: danh mục Lab). `procFix()` (gắn `window`) ghép: Notion ưu tiên, thiếu thì lấy file; `site` trống = Offshore; `PROC_OVR` (GEN-31) chỉ áp dụng khi Notion thấp hơn. `proc_summary`, RAG, Cần chú ý dùng `procFix`.
  - **Onshore** (file Book1.xlsx người dùng gửi 17/12/2026: ORR Checklist lọc theo cột CK = "OPS Procedure", nhóm theo team OPS, không gồm mục offshore; Actual = % thực tế cao nhất trong các tháng): 120 mục, 8 team (Manager OPS 2, Production OPS 11, Production Eng 20, Asset Integrity 41, E&I 21, M&R 14, Marine 10, DEV 1). Người dùng chốt: "Actual" tương ứng "Completion", "Estimated Start/Finish" tương ứng "Start Date/Expected Date" của Offshore. Dữ liệu nhúng trong hằng `PROC_ON` (không đưa lên Notion): `[item, activity, team, responsible, start, finish, actual %, 1 = tên cá nhân]`. Đã đối chiếu khớp bảng "Summary by OPS Team" trong file (tổng 120, 82 đạt 100%, trung bình 82,18%). Giao diện: ô KPI (trung bình, đạt 100%, đang làm, quá ngày dự kiến hoàn thành so với ngày số liệu), thẻ "Progress by OPS team" (thanh trung bình, bấm để lọc), thẻ "Onshore procedure register": mỗi team một khối `details.ops-pc-g` (mặc định thu gọn, tự mở khi lọc/tìm, `pcOpen`, mở hết khi in), dòng mục gồm số mục ORR, tên (giữ xuống dòng), phụ trách, dự kiến bắt đầu → xong, % thực tế.
  - 17/12/2026 (người dùng yêu cầu): bỏ GEN-24 "Lab sampling and Testing" khỏi danh mục Offshore (`PROC_HIDE` trong `procFix`, dòng vẫn còn trên Notion; Offshore còn 70, General operation 30; thẻ Lab vẫn giữ); bỏ các dòng "Source…" ở đầu phần Offshore/Onshore; thêm dải "Overall" `#pc-all` (`pcAll`) ở đầu tab: % trung bình chung, tổng số quy trình, hoàn thành, đang làm, chưa bắt đầu, thanh tỷ lệ, số Offshore/Onshore (mỗi quy trình một giá trị, Offshore tính "complete" theo Issued, Onshore theo 100%); bỏ hẳn mục DEV (Item 499, 0%) khỏi Onshore: lọc ngay ở hằng `PROC_ON` (dữ liệu gốc vẫn giữ trong mảng), nên danh mục, số tổng, Overview, RAG đều không tính; Onshore còn 119 mục, 7 team, trung bình 82,87%.
  - Thẻ "Progress by OPS team" (17/12/2026, người dùng yêu cầu) là mục chung, nằm giữa dải Overall và 2 thẻ chọn Offshore/Onshore (`pcTeamsDraw`): dòng đầu là Offshore (cả danh mục Offshore, đã ban hành = 100%), sau đó 7 team Onshore. Bấm Offshore thì mở phần Offshore; bấm team thì mở Onshore và lọc theo team.
  - Tên cá nhân trong cột Responsible của file Onshore (mục 231, 261, 262, 266, 270, 349, 350, 352, 356) **không đưa lên** (repo public), hiển thị "Named individual (not published)".
  - Overview: ô Procedures hiện "x% Offshore · y% Onshore". RAG (người dùng chốt 17/12/2026 tính cả Onshore): % hoàn thành trung bình của toàn bộ quy trình Offshore + Onshore, mỗi quy trình một giá trị (`metrics().procedures`; có thêm `procOff`, `procOn`), ngưỡng xanh ≥ 95%, vàng ≥ 85%. Ngày 17/12/2026: Offshore 89,3%, Onshore 82,2%, chung 84,8% → đỏ; sau khi bỏ GEN-24: Offshore 89,6%, chung 84,93% → vẫn đỏ; sau khi bỏ DEV: 189 quy trình, chung 85,38% → vàng (trước đó chỉ Offshore là vàng). Mục Cần chú ý thêm quy trình Onshore chưa xong mà quá ngày dự kiến hoàn thành (hiện 0).
  - Cột L của file Offshore có "X" ở HSE-01, 03, 04, chưa rõ nghĩa. Ghi chú Offshore trong file khác chữ dashboard (chính tả): giữ chữ dashboard. Tên phép thử Lab và tên mục Onshore giữ nguyên văn (kể cả lỗi chính tả).
- **Logistics & services**: thẻ dịch vụ, tiến độ đấu thầu (`tender_schedule`).
- **Contracts** (`contract_packages`, `pr_pipeline`, `packages_no_pr`): thanh bước theo trạng thái, danh sách gói, biểu đồ ROS.
  - Khối "Contract packages by current status" (17/12/2026, người dùng yêu cầu hiện đại, đơn giản, giữ đủ thông tin): khối kính `.ops-cp-stepbox`, mỗi trạng thái một cột theo thứ tự bước 1–9: số gói, thanh cao theo số gói (so với bước nhiều gói nhất), dải màu nối các bước, số bước, tên trạng thái. Bấm cột để lọc bảng; dòng đầu khối ghi tổng số gói hoặc trạng thái đang lọc, nút "Show all steps" bỏ lọc. Trên điện thoại chuyển thành danh sách dọc (bước, tên, thanh ngang, số).
  - Toàn tab Contracts (17/12/2026, người dùng yêu cầu hiện đại, đơn giản, giữ đủ thông tin, làm nổi bật đầu mục chính): bảng gói thầu đổi thành danh sách `#cp-list.ops-cpl`. Chế độ "File order": mỗi trạng thái là một khối kính `details.ops-cpl-g` thu gọn được (viền màu trạng thái, "Step N", tên trạng thái chữ lớn, số gói, khoảng ngày ROS, tên các gói khi thu gọn); mặc định thu gọn (người dùng chốt giữ thu gọn, 17/12/2026), nút "Expand all", tự mở khi lọc/tìm; trạng thái mở lưu trong `cpOpen`; khi in thì mở hết. Mỗi gói là một dòng `.ops-cpl-r`: tên gói (đậm) + PIC, ROS yêu cầu + còn bao lâu, Remarks/Status nguyên văn. Chế độ "By ROS date": danh sách phẳng, mỗi dòng có thêm nhãn trạng thái và "Step N of 9". Thẻ PR: 3 ô tổng hợp Late/Near-late/On time (cũng là chú giải), ô khối bo tròn. Thẻ Packages without PR: tiêu đề nhóm kiểu `h3.ops-ed-h`. Biểu đồ ROS: khối bo tròn, đường nền nét đứt.
- **Coordination**: Coordination procedure, Production profile.
  - Thẻ Production profile (17/12/2026, người dùng yêu cầu thiết kế lại theo phong cách glassy, không đổi dữ liệu): biểu đồ ảnh `assets/production-profile.png` (báo cáo 21/10/2026) được vẽ lại bằng SVG (`gpDraw`, hằng `GP`): cột tổng nhu cầu khí bán (phía sau) và cột khí Ô Môn I (phía trước), đường SSF 73 MMscfd, đường khả năng cấp khí 75%, khối gạch chéo "SWPOC?" (báo cáo ghi dấu hỏi, không có số), trục phải 0–120% giữ như bản gốc. Chú giải là nút bật/tắt từng chuỗi; di chuột hoặc phím mũi tên xem từng ngày; 4 ô tổng hợp. Số theo ngày **đọc từ ảnh** (đo pixel, đã chồng lên ảnh gốc để đối chiếu, sai số khoảng ±1 MMscfd), hiển thị kèm "≈"; ngày không có cột ghi "No bar". Có liên kết "View the original chart". Người dùng chốt ngày 17/12/2026 **giữ số đọc từ ảnh như hiện tại** (không chờ file Excel). Nếu sau này người dùng tự gửi file Excel gốc: thay mảng `GP` bằng số gốc (cân nhắc chuyển thành bảng Notion) và bỏ "≈" cùng câu chú thích.
- **ORR checklist** (`orr_curve`, `orr_teams`, `orr_team_plan`, `orr_departments`, `orr_risks`, `orr_elements`, `orr_groups`).
- **Preservation & commissioning** (`precom_plan`, `startup_sequence`, workstreams area Commissioning).
  - Thẻ "Preservation failures" (`preservation_failures`, hàm `drawPresFailures`, 16/12/2026): vòng tròn tổng đã đóng/đã raise, thanh theo giàn (độ dài = số đã raise, phần xanh = đã đóng). Hiển thị trip mới nhất; có từ 2 trip trở lên thì liệt kê thêm từng trip.

## 4. Dữ liệu đã nhập và quyết định đã chốt

- **ORR**: từ 5 ảnh chụp ORR Checklist (của OPS và các phòng ban). Toàn checklist có 698 hạng mục, đạt 65,6%; OPS teams tháng 10/2026 đạt 71,3%, kế hoạch 66,7%.
- **Manpower**: Excel 11Nov2026 là nguồn chính (người dùng chốt). Đã đối chiếu với Excel 14Sep2026 và file Presentation.
  - File nằm trên Google Drive, thư mục OPS Dashboard > 2. Manpower. Đối chiếu ngày 15/12/2026: khớp dashboard, chưa có thực tế tháng 11–12/2026.
  - Ngày 16/12/2026 người dùng gửi bản mới (cùng tên file), đã nhập: CPP Plan 42 từ tháng 10/2026 (Offshore Plan 88, Grand Total Plan 123); Onshore thực tế tháng 11 và 12 là 33; CPP thực tế tháng 11 là 41. Offshore, Total, WHP, OOSS, Services thực tế tháng 11–12 trong file để trống nên giữ trống. Bản mới có thêm sheet "Claude Log" (không đổi số liệu).
  - Ngày 16/12/2026 người dùng gửi ảnh chụp sheet Ramp Up Chart_02 (bản trên máy người dùng, mới hơn bản trên Drive), đã nhập thực tế tháng 11 và 12/2026: CPP 41/41, WHP 8/8, OOSS 16/16, Services 0/0, Offshore 47/47 (gõ tay, tổng các nhóm là 65), Grand Total 98/98. Toàn bộ năm 2026 trên dashboard đã đối chiếu khớp với ảnh.
  - Ngày 17/12/2026 người dùng gửi bản mới (cùng tên file, không còn sheet "Claude Log"). So với dashboard chỉ khác nhóm CPP: thực tế 12/2026 là 42 (Grand Total thực tế 99; Offshore thực tế vẫn gõ tay 47, tổng các nhóm là 66); CPP Plan 43 từ 01/2027 đến 06/2027 và 44 từ 07/2027 (Offshore Plan 99/99/119/131/131/131 rồi 132; Grand Total Plan 134/134/154/166/166/166 rồi 168). Services Contract 04/2027 vẫn 22. Đã nhập đủ trên Notion và tools/data.
  - Offshore thực tế tháng 10–12/2026: người dùng chốt ngày 17/12/2026 **giữ số gõ tay 47** (không dùng tổng các nhóm 62/65/66). Grand Total thực tế vẫn lấy nguyên số trong file (94/98/99). Ghi chú trên dashboard nêu cả hai số vẫn giữ.
  - Drive: bản mới id `1R-w96PnhbRyZHwuYQr_HzWEGotIenbfM`; bản cũ `1JzyY3FJfXsy0xoxJpgS8c8bN0Vrm2NuS` kết nối không xoá được, người dùng tự xoá.
  - Tháng 04/2027, Services Contract (Plan): file ra 58 do ô AU320/AU321 sheet Staffing Actual_Plan chép nhầm công thức OOSS. Người dùng chốt **giữ 22** (Offshore Plan 130, Grand Total Plan 165). Không cập nhật theo file ở ô này. Bản 16/12/2026 của file đã ghi 22.
- **Contracts**: từ 3 ảnh chụp (Overview 30 gói). PR = Purchase Requisition. Các bước: 1 CSP Preparation, 2 CSP Approval, 3 Bidding, 4 Evaluation, 5 TCEAR Approval, 6 Contract Signing. TCEAR thường hiểu là Technical & Commercial Evaluation and Award Recommendation, **chưa được xác nhận**; dashboard giữ nguyên chữ "TCEAR".
- **Applications**:
  - OSCC: "ITB issued 06 Nov 26".
  - HRIS: "Functional configuration completed. NGS is finalising the reporting module."
  - PDMS (16/12/2026, người dùng báo): "TER approved. Awaiting commercial bid opening."
  - Các trạng thái EAM/SAP, OMS đã được viết lại bằng tiếng Anh văn viết.
- **EAM/SAP, OMS tiến độ giai đoạn** (người dùng báo 17/12/2026): EAM/SAP 100% (Phase 2), OMS 85% (Phase 1; người dùng ghi "Phrase 2" cho EAM, hiểu là Phase 2). Lưu trong hằng `APP_PROGRESS` của page.html (không đưa lên Notion, theo ý người dùng không cập nhật Notion); dòng Applications hiện giai đoạn, % và thanh ở cột phải. Cập nhật lần sau: sửa `APP_PROGRESS`.
- **AIMS** (`aims_schedule`, 16/12/2026): file "Project Schedule.xlsx" (MS Project export, sheet Task_Table và Assignment_Table), 49 dòng, `task_id` giữ thứ tự, `outline` = Outline Level. Thẻ "AIMS implementation schedule" ở tab Applications và ô KPI go-live. % Work Complete trong file = 0 cho mọi việc; dashboard ghi rõ, không tự suy ra tiến độ. Trạng thái thẻ AIMS (người dùng chốt "ghi theo lịch dự án", 16/12/2026): "Project schedule: kick-off meeting (KOM) 26 Nov 2026. Go-live with trial run planned for 27 Jul – 2 Aug 2027; handover planned for 5 Jan – 3 Feb 2028." Thẻ có liên kết "Project schedule ↓". File cập nhật sau: xoá/sửa dòng theo `task_id`, hỏi trước khi xoá.
- **EDMS Portal**: báo cáo tuần EDMS-WR-TT-PQPOC-008, kỳ 09–14/11/2026, nhà thầu True Technology, Contract Addendum No. 01 to Contract No. 3100000176.
  - Biểu đồ "Overall progress by weekly report" (`edTrend`, 16/12/2026; thiết kế lại 17/12/2026 theo mẫu "Task throughput" người dùng gửi, chỉ lấy cách trình bày, không thêm dữ liệu): khối kính `#edms-tp` gồm tiêu đề + mô tả, 4 ô tổng hợp (tiến độ tổng mới nhất và chênh lệch so với báo cáo trước; báo cáo mới nhất và kỳ; thay đổi từ báo cáo đầu; số báo cáo), biểu đồ vùng (lưới ngang nét đứt, không kẻ trục, tô chuyển màu), di chuột/tab vào điểm hiện thẻ báo cáo (số, kỳ, tiến độ, chênh lệch), chú giải dưới biểu đồ. Mọi số đọc từ `edms_reports`, xếp theo `period_to`. Cần ít nhất 2 báo cáo mới hiện.
  - Giao diện (16/12/2026, người dùng yêu cầu ít chữ, trực quan): `edPhaseViz` = thanh 100% chia theo trọng số giai đoạn + vòng tròn từng giai đoạn; `edGantt` = ô tổng hợp + biểu đồ Gantt theo tháng (thanh kế hoạch, hình thoi ngày hoàn thành, nét đứt chậm đến ngày báo cáo, nhãn +N ngày, nút "i" mở ghi chú). Bảng EDMS cũ đã bỏ; CSS `.ops-ed-sched` vẫn dùng cho AIMS. Nhãn "N overdue" trên thẻ giai đoạn là nút (17/12/2026, người dùng yêu cầu): bấm thì cuộn xuống các việc quá hạn của giai đoạn đó trong biểu đồ Gantt và nháy sáng các dòng (`edJumpLate`, dòng việc mang `data-ph` = số La Mã giai đoạn).
  - Tiến độ tổng 67,90%; go-live theo kế hoạch 11/12/2026.
  - Solution Design và Test Plan đang chờ PQPOC phê duyệt.
  - Có 3 bảng Notion: `edms_reports` (mỗi báo cáo một dòng), `edms_schedule` (Appendix 1, trường `seq` giữ thứ tự dòng), `edms_activities` (Section I và II).
  - Báo cáo mới nhất đã nhập: EDMS-WR-TT-PQPOC-012 (kỳ 07–11/12/2026), tiến độ tổng 81,40%; 6.2 và 6.5 (Production Deployment) đã xong; go-live 11/12/2026 chưa thực hiện, phụ thuộc kết quả kiểm thử lại 21–25/12/2026. Đã có 008, 009, 010, 011, 012. Báo cáo 011 (kỳ 30/11–04/12/2026, tổng 76,00%, giai đoạn VI 32,86%, 6.5 Production Deployment 80%) được người dùng gửi và nhập ngày 16/12/2026, sau khi trước đó chốt không cần nhập.
  - `edms_activities`: `date` = ngày bắt đầu (hoặc hạn nếu báo cáo ghi "by …"), cột `end` = ngày kết thúc khi báo cáo ghi khoảng ngày; chữ ngày gốc ghi ở `note` dạng "Schedule: …" (dashboard hiển thị nguyên văn phần sau "Schedule:"). Giao diện: hàm `edLookahead` vẽ ô tổng hợp (hoàn thành, đang làm, kế hoạch, hạn gần nhất) và dòng thời gian theo tuần (thanh = khoảng ngày, hình thoi = hạn).
  - **Báo cáo tuần sau:** thêm dòng mới vào cả 3 bảng với `report` = số tài liệu mới. Dashboard tự hiển thị báo cáo có `period_to` mới nhất.
- **Coordination** (workstreams 8.1, 8.2; người dùng gửi 17/12/2026, nhập nguyên văn): 8.1 "Drafts of both procedures have been completed at the working level. The official letters are currently under internal approval for formal submission to the relevant parties for management review and feedback."; 8.2 "No further updates since the last version circulated on 28-Oct-26." Bản tiếng Việt trong `i18n-vi.json` (data) là bản dịch của Claude.
- **CBTA**: dòng cập nhật ghi "Wellhead 98,5%, CPP 84,5%, completion expected by end of December 2026"; bảng CBTA tính ra WHP 92,5%, CPP 80,6%. Hiện hiển thị cả hai, chờ người dùng chọn số chính thức.
- **Tender schedule** (`tender_schedule`): gói "Supply vessel, FCB, security boat" (trước ghi "Gói tàu", văn bản PQPOC.2026.18601) và gói MGO (change to contract, ảnh "Contractor Selection Plan Approval"). `planned_date` giữ theo văn bản gốc; cột `revised_date` ghi ngày điều chỉnh do người dùng báo (bước 5 vessel: 11/01/2027) và dashboard tính trạng thái theo ngày này. Các bước 6–10 của gói vessel chưa có ngày điều chỉnh.
- **Mandatory HSE (offshore)**: tổng 700/1.385 khóa.
- **Construction certs** (người dùng gửi 17/12/2026): 4 Design Appraisal Document của Lloyd's Register (LR-DAD-PQ-AQWA/CVWA/KLWA/KLWB-0002, 30/09/2025, jacket and piles) và file scan NBR-OD1 gồm 3 báo cáo kiểm tra của VR: 01421/25VT (jacket CPP, 20/11/2025–02/01/2026, 25 chứng chỉ thợ hàn MEI-BB-… chưa có xác nhận của bên thứ ba thuộc IACS); "1418/25VT; 1416/25VT" (jacket AQWA & KLWA, 19/8–22/9/2025); 01416/25, 01417/25, 01424/25 (jacket CVWA, KLWB và topside CVWA, KLWA, KLWB, 23/9–31/10/2025). Câu tiếng Anh của báo cáo VR là bản dịch của Claude; bản tiếng Việt trên dashboard theo câu gốc. Điều kiện 2.1 và điểm 3.1–3.4 của LR giống nhau ở cả 4 tài liệu, chỉ khác số Performance Standard. **Chưa rõ**: số báo cáo viết tay "1418/25VT" (có thể đọc 1418/28VT) và số 1416 xuất hiện ở hai báo cáo. Các tài liệu này không phải giấy chứng nhận phân cấp giàn (Platform Classification Certificate) trong danh mục `permits`.
- **Permit register** (file Offshore_Platform_Permit_Register.xlsx, người dùng gửi 17/12/2026): sheet Master khớp hoàn toàn 54 dòng trên dashboard (chỉ đổi "hook,...." thành "hook,…" ở dòng 27 theo file). Sheet Pre.Ves.Cert: 10 bình áp lực ở CPP; Register No. "72-AL-XXXX.27", Tag No. "aaa-XXXX", Cert. No. "XXXX.XX" (chỉ dòng 1) là giá trị giữ chỗ; chưa có ngày nào; "Production Hydrocyclone" xuất hiện 2 lần (STT 5 và 6), hai dòng giống hệt nhau: người dùng xác nhận trùng (17/12/2026), đã xoá dòng 6 trên Notion (trong Trash) và đánh lại STT, còn 9 thiết bị; cột Ref. Document Number gộp ô G3:G8 ghi "can be 1 scan file for each VR issue" (nay là STT 1–5).
- **Gas fields** (`gas_fields`, file "Bản đồ các mỏ khí lớn trên thế giới.md" người dùng gửi 17/12/2026): 49 điểm (32 mỏ khổng lồ & vùng khí lớn, 9 phát hiện 2025–2026, 8 mỏ/cụm mỏ Việt Nam), dữ liệu đến 17/12/2026. Cột `location_vi`/`reserves_vi` giữ nguyên văn file; `location`/`reserves` là bản dịch tiếng Anh (dấu thập phân đổi sang dấu chấm). **Cột "Mỏ" (tên mỏ) trong file trống ở cả 49 dòng**: cột `name` để trống, chờ người dùng gửi tên; không tự điền. Ranh giới quốc gia dùng bản 110m (file ghi 50m). Ngày 17/12/2026 người dùng duyệt bổ sung trữ lượng cho 7 dòng theo nguồn công khai (mỏ do Claude đoán theo vị trí, người dùng đã duyệt): 1.30 Marcellus 141,2 Tcf, 1.31 Haynesville/Bossier 34,0 Tcf, 1.32 Permian 95,0 Tcf (EIA, trữ lượng xác minh cuối 2024); 2.5 (có thể là Konta-1) ~600 Bcf tại chỗ; 2.6 Jangkrik NE Upside-1 ~700 Bcf tại chỗ, có thể ~1,5 Tcf (Eni); 3.1 Lô B ~107 tỷ m³ thu hồi; 3.2 Cá Voi Xanh ~150 tỷ m³ khí hydrocarbon (~248 tỷ m³ khí thô). Nguồn ghi trong dòng chú thích dưới quả địa cầu. Chưa có số: 1.27–1.29, 2.8, 2.9, 3.3–3.8.
- **Preservation** (mục 2.3 báo cáo OPS, ảnh người dùng gửi 16/12/2026): trip 11/2026; failures đã raise 178, đã đóng 29; AQWA 16/52, CVWA 6/55, KLWA 7/71 (đã đóng/đã raise, kiểm tra tổng khớp). Người dùng duyệt câu tiếng Anh cho workstreams 10.1 (gồm cả câu "Next: …") và bảng `preservation_failures` (cột platform, trip dạng YYYY-MM, seq, raised, closed; mỗi trip một dòng cho mỗi giàn). Trip sau: thêm dòng mới, không sửa dòng cũ. Không đưa tên người phụ trách lên dashboard.

## 5. Việc đang chờ người dùng trả lời (không tự quyết)

- Đưa 4 việc EDMS đã qua hạn kế hoạch vào mục "Cần chú ý" trên Overview?
- Số CBTA chính thức: cập nhật 98,5/84,5 hay tính theo module?
- Manpower: Onshore 32 hay 33? Outsource 9 hay 16? Số "thực tế" của các tháng tương lai?
- ORR: bảng tổng nào là chính thức (hai bảng đang lệch nhau)? Các dòng Offshore và Production OPS chưa có số? Phạm vi bộ lọc ORR Checklist; nội dung đầy đủ dòng 631?
- Q'TY của gói ITB là 2 hay 3? Ý nghĩa các màu trong Excel? Tên "EnI" hay "Enl"?
- Dịch vụ y tế (Medical services) trong Logistics: có dùng gói Offshore Medical Services không?
- Viết lại sang văn viết các trạng thái còn văn nói ở Logistics (Helicopter, Vessel inspection, MGO, Crew change, Catering) và Coordination: **đề xuất trước, chờ duyệt**.
- Giữ hay hoàn tác các bản viết lại của HRIS, EAM/SAP, OMS?
- AIMS: lưu file tiến độ lên Drive thư mục nào?
- Construction certs: số báo cáo viết tay "1418/25VT; 1416/25VT" (AQWA & KLWA) đọc đúng chưa, vì số 1416 cũng có ở báo cáo CVWA/KLWB (01416/25)?
- Gas fields: gửi lại tên mỏ cho 49 dòng (cột "Mỏ" trong file .md bị trống).
- Ngưỡng RAG và ghi chú các mốc (MC, RFSU còn TBC).
- Procedures Onshore: có danh mục Lab riêng không?
- Procedures: cột L ghi "X" (HSE-01, 03, 04) nghĩa là gì? Có đưa tên người trong cột Responsible/Remark lên dashboard không (repo public)? 
- Bị chặn: tự đồng bộ SharePoint và Power BI.

## 6. Sản phẩm ngoài dashboard đã làm

Các file sau nằm trong scratchpad của phiên cũ và **có thể đã mất**; cần lại thì tạo lại:
- Mẫu Excel quy trình: `General_Operation_Procedures_Template.xlsx` và `Procedures_Preservation_Operation_Template.xlsx`, có thêm lựa chọn ở cột "Level of Document".
- Email gửi các leader nhờ tích cột "Operation Procedure" (danh sách thả xuống) trong file ORR Checklist của phòng. File Excel đó nằm trên máy người dùng, không có đường dẫn chung.
