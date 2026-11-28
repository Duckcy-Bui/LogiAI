# Bằng chứng và vị trí nguồn — BA/SRS v0.3

Ngày lập: 20/10/2026. v0.3 kế thừa nguyên bộ evidence/ của v0.2 và ghi nhận quyết định mới; không phải xác nhận pháp lý, review độc lập v0.3 hoặc nghiệm thu implementation. Không SSH, gọi model ngoài hoặc sửa nguồn trong revision này.

## Phân biệt nguồn, quan sát và đề xuất

- DOCX gốc là yêu cầu sản phẩm chính; quyết định trực tiếp mới của chủ dự án thay phần cho phép hiện ứng viên khi thiếu dữ kiện tại DOCX-L009. Văn bản nguồn và 24 dòng trích bên dưới được giữ nguyên. Những lựa chọn API, lưu snapshot, định danh dòng, cách ly mã bất thường, quyền và ngưỡng chất lượng là ĐỀ XUẤT cần duyệt ở phần liên quan.
- [source-manifest.json](evidence/source-manifest.json) ghi hash/bytes ba bản gốc. [source-locations.json](evidence/source-locations.json) kiểm tra lại bản cục bộ, đối chiếu 24 dòng DOCX, hash ảnh nhúng, tiêu đề ngày và số trang PDF. Bản trên VPS đã được kiểm tra cùng hash khi tải lên; đây là bằng chứng vận hành riêng, không phải điều mà model tự đọc được từ ba tên file.
- Model PO/BA v0.1 và Lead review v0.1 chạy ở chế độ prompt-only, không được công cụ đọc file. Vì vậy việc model nêu metadata trong bản nháp không tự chứng minh metadata; bản v0.2 dẫn tới artifact kiểm tra thực tế.
- Đã đọc toàn bộ text 24 đoạn của DOCX, kiểm tra chín ảnh ở bước phân tích nguồn; điều phối viên xem lại trực tiếp image2/image7 khi xử lý review. Agent tạo source-locations.json chỉ hash ảnh và không tuyên bố mình xem ảnh.
- Workbook có 39 sheet; [bt2026-inventory.json](evidence/bt2026-inventory.json) stream toàn sheet BT2026, kiểm kê mã/ô thuế, không đối chiếu hết ý nghĩa pháp lý các sheet. Mapping mẫu 33 trường tại [ba-source-evidence.json](evidence/ba-source-evidence.json).
- PDF gốc có 2.409 trang. Hai trích xuất [1205–1207](evidence/pdf-5513-5514-context.txt) và [1207–1209](evidence/pdf-sample-1207-1209.txt) dùng pdftotext -layout, số trang vật lý từ 1; footer năm trang riêng biệt này khớp số trang vật lý. Chưa đọc/diễn giải toàn bộ PDF hoặc truy hết chú giải liên quan. Toàn văn PDF đã được người dùng cung cấp; SEN chưa có.

## Quyết định trực tiếp và phạm vi xác nhận v0.3

[user-decisions-20261020.json](user-decisions-20261020.json) ghi nguyên văn: “lưu trên trình duyệt trước đã, hỏi bổ sung trước đã”, ngày 2026-10-20. Chỉ chốt nơi lưu lịch sử MVP là browser hiện tại (chưa cần tài khoản/đồng bộ) và hỏi dữ kiện cần thiết trước khi hiện ứng viên HS cho luồng mô tả; tra mã trực tiếp giữ nguyên. Không chốt thời hạn giữ, quyền/mã hóa, IndexedDB/localStorage, lưu nháp/lỗi, số lượng/phân trang/topK/xếp hạng, điểm, mã 4/6 số, mâu thuẫn hoặc toàn bộ SRS.

[v02-baseline-pins.json](v02-baseline-pins.json) chụp SHA-256 của 20 file v0.2 trước copy; artifact-validation.json đối chiếu lại để xác nhận bản cũ và 11 file evidence/ không đổi. Kiểm tra mới chỉ xét tính nhất quán tài liệu, quyết định, mapping raw, links và hash; không phải test chạy 38 AC, kiểm chứng pháp lý mới hoặc đọc lại toàn bộ nguồn. Review Lead v0.1 không review v0.3.

## Chứng cứ ảnh và ngày nguồn

[image2.png](evidence/image2.png) và [image7.png](evidence/image7.png) thực hiển thị đầu vào 100% polyester, 120g/m2, kết quả 5514.23.00 và 90%, kèm giải thích sai điều kiện. Đây là ảnh được nhúng trong DOCX, không phải fixture giả lập hoặc kết quả kiểm tra website hiện tại. DOCX-L011 yêu cầu thay bằng 65% xơ staple polyester, 180g/m2; mô tả mới vẫn cần thông tin 35% còn lại và kiểu dệt.

BT2026!M3/P3/S3 có raw “Ngày hiệu lực”, nên ngày tương ứng được gắn source_declared_effective_date. CC1–CC8 rỗng (CC3:CC4 merge anchor rỗng), nên CC8565 giữ dateKind=unknown. Không xác nhận hiệu lực hiện hành từ riêng nhãn/giá trị ngày. Bằng chứng ô gốc và vùng merge nằm trong source-locations.json.

## Đối chiếu ID DOCX với nguyên văn

DOCX-Lnnn là số dòng từ 1 của requirements-extracted.txt, không phải số trang Word hoặc số paragraph XML. Mỗi dòng dưới đây có thêm vị trí paragraph gốc và exact-text-match trong source-locations.json; bản raw giữ khoảng trắng cuối trong JSON.

| ID | Nguyên văn đoạn |
|---|---|
| DOCX-L001 | Chú giải HS code 202: Chu giai HS 2022 Toan tap (HQKV8).pdf |
| DOCX-L002 | Chú giải SEN: (gửi file sau) |
| DOCX-L003 | → Đây là 2 bộ cơ sở dữ liệu để giải thích mã HS code cùng 1 số thông tin khi trả kết quả  |
| DOCX-L004 | Biểu thuế xuất nhập khẩu 2026: BIEU THUE XNK 2026.04.05.xlsx |
| DOCX-L005 | → Đây là cơ sở dữ liệu để đưa ra kết quả chính |
| DOCX-L006 | Giao diện tra cứu: |
| DOCX-L007 | Tính năng 1: Lưu lịch sử tra cứu và tạo phiên tra cứu mới, xóa phiên tra cứu cũ |
| DOCX-L008 | Tính năng 2: Nhập mô tả hàng hóa hoặc nhập mã HS code để tra cứu thông tin |
| DOCX-L009 | Note: Nhập mô tả hàng hóa thì sẽ hiện ra HS code kèm thông tin liên quan còn nhập mã HS code thì ra thông tin của mã HS code đấy luôn. Tức là đối với 1 mã HS code sẽ có mô tả hàng hóa của loại hàng đấy, nhưng khi làm ngược lại nhập mô tả thì chưa chắc người dùng đã nhập đầy đủ, chính xác mô tả loại hàng đấy của mã HS code đấy nên khi nhập càng ít mô tả hàng thì sẽ đề xuất ra các khả năng mã HS code có thể đúng kèm theo thông tin của các mã HS đấy. Còn khi nhập mã HS code thì chỉ cần đưa ra thông tin của mã HS đấy thôi |
| DOCX-L010 | Nhập mô tả hàng sẽ ra 3 trường thông tin, tạm thời làm 2 trường thông tin đầu trước đã |
| DOCX-L011 | Thay đổi mô tả hàng thành: Vải dệt thoi, thành phần 65% xơ staple polyester đã nhuộm, định lượng 180g/m2  (mô tả trên web cũ đang bị sai)  |
| DOCX-L012 | Trường thông tin 1: |
| DOCX-L013 | Mã HS code: 5514.23.00 kèm theo % trùng khớp giữa mô tả hàng mà người dùng nhập so với mô tả chuẩn của mã HS code đã đề xuất |
| DOCX-L014 | Nội dung mô tả hàng của mã HS code 5514.23.00: “Vải dệt thoi bằng xơ….” trong chú giải HS → cái chữ màu xanh là mô tả chung của nhóm 5514 + đặc điểm của nhóm 5514.23 thì sẽ ra mô tả hàng của HS code này, nói tóm lại trong các file có thông tin gì của mã HS code này thì sẽ tổng hợp hết vào đây, cái này giống như khái niệm của mã HS |
| DOCX-L015 | Đơn vị tính: kg/m/m2. Trong biểu thuế có |
| DOCX-L016 | Giải thích tại sao mã này lại phù hợp, tại sao web lại đề xuất mã này dựa theo mô tả hàng hóa của người dùng nhập (cái phần chữ khung màu vàng ấy) |
| DOCX-L017 | Trường thông tin 2:  |
| DOCX-L018 | Trường thông tin này chỉ liên quan đến biểu thuế thôi BIEU THUE XNK 2026.04.05.xlsx  |
| DOCX-L019 | Các mức thuế đối với mã HS code đấy |
| DOCX-L020 | Đây là giao diện kết quả của web |
| DOCX-L021 | Đây là dữ liệu của biểu thuế, tương ứng với mã HS 56142300, các cột màu nâu và cam là các mức thuế %, lấy hết mức thuế từ cột 1 đến cột 33 trong biểu thuế (Thuế BV MT)  nhé, trước chỉ làm đến cột 21 thôi.  |
| DOCX-L022 | Căn cứ pháp lý |
| DOCX-L023 | Đây là giao diện kết quả của web |
| DOCX-L024 | Trong file biểu thuế, từ trang tính PL1 đến hết, có câu “Kèm theo nghị định số 174/….”, thì căn cứ pháp lý sẽ là Nghị định 174/… - Danh mục hàng hóa, dịch vụ… (tên của cái trang tính đấy) - Chương 55 (vì 2 số đầu của mã HS code 55142300 là số 55 tức là thuộc chương 55) |

## Giới hạn kết luận

Điều kiện nhóm 5514, ca biên và thuế raw được dùng để thiết kế yêu cầu/fixture; chưa thay thế ý kiến chuyên gia cho giao dịch cụ thể. Các AC trong SRS chưa được chạy trên implementation web. Hash kiểm chứng bản dữ liệu được dùng, không chứng minh nội dung pháp lý là đúng hoặc còn hiệu lực.
