# LogiAI — BA v0.2

BẢN NHÁP — CHƯA NGHIỆM THU. Người soạn: st-po-ba. Bàn giao để rà soát trước code; chưa xác nhận thiết kế, runtime, bảo mật hoặc nghiệm thu nghiệp vụ.

## 1. Mục tiêu và actor

Theo DOCX-L007–L019, LogiAI hỗ trợ tra bằng mã HS hoặc mô tả hàng hóa, xem hai khối kết quả đầu và quản lý phiên lịch sử. Mô tả thiếu dữ kiện có thể dẫn đến nhiều ứng viên; kết quả phải giải thích được bằng chứng và điều kiện còn thiếu.

Actor có chứng cứ: người dùng tra cứu. ĐỀ XUẤT: chuyên gia HS/thuế duyệt quy tắc và bộ mẫu; chủ dự án quyết định phạm vi, chính sách và nghiệm thu. Chưa có căn cứ xác nhận đăng nhập. Định danh người dùng, quyền đối với phiên, lưu giữ và cơ chế xóa: TBD.

## 2. Nguồn và giới hạn bằng chứng

Thứ tự sử dụng: DOCX quyết định yêu cầu; Excel cung cấp kết quả chính; PDF hỗ trợ mô tả, giải thích. Sai khác giữa nguồn phải được ghi nhận, không âm thầm hợp nhất.

v0.1 do st-po-ba soạn từ text và ghi chú nhúng, không trực tiếp đọc file. v0.2 do điều phối viên hiệu chỉnh sau review độc lập của st-lead và kiểm kê nguồn cục bộ; xem EVIDENCE.md và REVIEW_RESOLUTION.md. Ba bản gốc đã được chuyển lên VPS, đối chiếu SHA-256; hash/kích thước và số trang PDF có bằng chứng riêng. Toàn bộ sheet BT2026 đã được kiểm kê cấu trúc, mã và 33 trường thuế; đây chưa phải đối chiếu pháp lý toàn bộ 39 sheet/PDF 2.409 trang. DOCX có 24 đoạn text được đánh ID và chín ảnh đã xem; image2/image7 được xem lại khi xử lý review. Toàn văn PDF đã có; SEN là tài liệu còn thiếu.

Workbook là snapshot 2026.04.05. Văn bản và ngày trong đó là dữ liệu nguồn, chưa xác minh hiệu lực hiện hành cho giao dịch cụ thể. Không gọi snapshot này là dữ liệu luôn mới nhất.

## 3. Phạm vi

Trong MVP: tạo phiên mới; xem lại, xóa phiên lịch sử; tra mã trực tiếp; tra mô tả; khối 1 gồm HS, mô tả kế thừa, đơn vị, giải thích và phần trăm khớp theo quyết định được duyệt; khối 2 gồm đủ 33 trường thuế logic và căn cứ liên quan.

ĐỀ XUẤT: trình bày căn cứ trong hai khối hiện tại; vị trí cần duyệt. Khối thứ ba được hoãn theo DOCX-L010. Upload chứng từ, tài khoản, quản trị và thanh toán chưa được xác nhận cho MVP; chỉ bổ sung khi chủ dự án chốt phạm vi. Giao diện mẫu không tự tạo thêm phạm vi.

## 4. Hai luồng nghiệp vụ

Luồng mã: người dùng mở/tạo phiên, nhập HS; hệ thống tìm đúng mã và trả thông tin tương ứng, không bắt buộc phần trăm khớp. HS không tồn tại trong dữ liệu đang nạp phải phân biệt với lỗi xử lý. Cách xử lý đầu vào rỗng, mã nhóm 4/6 số và định dạng dấu chấm là ĐỀ XUẤT tại SRS, chờ chốt.

Luồng mô tả: nhận mô tả, đối chiếu thuộc tính và điều kiện, trả ứng viên cùng hai khối kết quả. Tách thuộc tính khớp, thiếu, mâu thuẫn. Khi thiếu dữ kiện, không biến ứng viên thành kết luận chắc chắn. Số ứng viên và hành vi hỏi bổ sung: TBD.

Ví dụ mới: 180 g/m² thỏa điều kiện trọng lượng; 65% xơ staple polyester chưa chứng minh tổng xơ staple tổng hợp dưới 85%. Cần biết 35% còn lại và kiểu dệt trước khi kết luận 5514.23.00.

## 5. Quy tắc và phụ thuộc

Giữ HS dạng chuỗi, số 0 đầu, mô tả cha và đơn vị raw kg/m/m2. Không tự diễn giải dấu /. Thuế trống khác 0; VAT 8/10 không được chọn một số. Mọi căn cứ phụ lục cần dòng/phạm vi áp dụng.

DOCX-L021 ghi 56142300, khác DOCX-L013 và BT2026!F8565 ghi 55142300: chờ xác nhận, giữ nguyên dấu vết. Không dùng ảnh UI sai 100% polyester, 120 g/m² và 90% làm chuẩn.

Phụ thuộc trước nghiệm thu: quyết định về điểm khớp; chính sách lịch sử; phạm vi dữ liệu đầy đủ/SEN; mapping căn cứ; kiểm chứng điều kiện thuế. OPEN_QUESTIONS.md ghi các quyết định còn mở. BACKLOG.md là kế hoạch tuần tự, chưa phải bằng chứng hoàn thành.

## 6. Phát hiện từ kiểm kê dữ liệu

BT2026 có 12.000 dòng mang chuỗi mã đúng 8 chữ số; số này không phải số mã duy nhất hoặc số mã đã được xác nhận pháp lý. Có 78 mã 8 chữ số lặp, đều bắt đầu 98, với 207 dòng thuộc các nhóm lặp. Khóa dòng nguồn phải phân biệt file/phiên bản, sheet và dòng, không dùng riêng HS để ghi đè. Bốn ô F19499/F19501/F19502/F19512 có 7 chữ số và NBSP: giữ raw, đưa vào danh sách cần điều tra, chưa tự sửa/pad thành mã 8 chữ số. Đây là phát hiện nội bộ đã có nguồn, không yêu cầu chủ dự án gửi lại tài liệu.

Các việc chuẩn bị nguồn, truy tiếp chú giải và thiết kế fixture có thể tiếp tục khi câu hỏi nghiệp vụ còn mở; phê duyệt áp dụng và code từng luồng phụ thuộc quyết định tương ứng.
