# LogiAI — BA v0.3

BẢN NHÁP — CHƯA NGHIỆM THU. Người soạn: st-po-ba. v0.3 ghi nhận hai quyết định hẹp ngày 20/10/2026; chưa xác nhận toàn bộ BA/SRS, thiết kế, runtime, bảo mật hoặc nghiệm thu nghiệp vụ.

## 1. Mục tiêu và actor

Theo DOCX-L007–L019, LogiAI hỗ trợ tra bằng mã HS hoặc mô tả hàng hóa, xem hai khối kết quả đầu và quản lý phiên lịch sử. Theo quyết định mới, MVP lưu lịch sử trên trình duyệt hiện tại; mô tả thiếu dữ kiện cần thiết phải được hỏi bổ sung trước khi hiện ứng viên HS. Đủ dữ kiện vẫn có thể có nhiều ứng viên và không bảo đảm phân loại chắc chắn.

Actor có chứng cứ: người dùng tra cứu. ĐỀ XUẤT: chuyên gia HS/thuế duyệt quy tắc và bộ mẫu; chủ dự án quyết định phạm vi, chính sách và nghiệm thu. MVP chưa cần tài khoản hoặc đồng bộ thiết bị. Lựa chọn công nghệ lưu trình duyệt, thời hạn giữ, chính sách truy cập/bảo vệ dữ liệu và xóa vật lý vẫn TBD; quyết định lưu tại trình duyệt không tự giải quyết các chính sách này.

## 2. Nguồn và giới hạn bằng chứng

Thứ tự sử dụng: DOCX quyết định yêu cầu; Excel cung cấp kết quả chính; PDF hỗ trợ mô tả, giải thích. Sai khác giữa nguồn phải được ghi nhận, không âm thầm hợp nhất.

v0.1 do st-po-ba soạn từ text và ghi chú nhúng, không trực tiếp đọc file. v0.2 do điều phối viên hiệu chỉnh sau review độc lập của st-lead và kiểm kê nguồn cục bộ; xem EVIDENCE.md và REVIEW_RESOLUTION.md. Ba bản gốc đã được chuyển lên VPS, đối chiếu SHA-256; hash/kích thước và số trang PDF có bằng chứng riêng. Toàn bộ sheet BT2026 đã được kiểm kê cấu trúc, mã và 33 trường thuế; đây chưa phải đối chiếu pháp lý toàn bộ 39 sheet/PDF 2.409 trang. DOCX có 24 đoạn text được đánh ID và chín ảnh đã xem; image2/image7 được xem lại khi xử lý review. Toàn văn PDF đã có; SEN là tài liệu còn thiếu.

v0.3 giữ nguyên bằng chứng v0.2 và ghi nguyên văn quyết định mới tại [user-decisions-20261020.json](user-decisions-20261020.json): “lưu trên trình duyệt trước đã, hỏi bổ sung trước đã”. Phần hỏi trước này thay cho khả năng trả ứng viên thiếu dữ kiện tại DOCX-L009; không sửa văn bản nguồn. Review Lead trước đây không review v0.3.

Workbook là snapshot 2026.04.05. Văn bản và ngày trong đó là dữ liệu nguồn, chưa xác minh hiệu lực hiện hành cho giao dịch cụ thể. Không gọi snapshot này là dữ liệu luôn mới nhất.

## 3. Phạm vi

Trong MVP: tạo phiên mới; lưu, xem lại và xóa phiên lịch sử tại trình duyệt hiện tại; tra mã trực tiếp; tra mô tả với bước hỏi bổ sung khi thiếu dữ kiện cần thiết. Lịch sử đã lưu phải xem lại được sau tải lại trang hoặc mở lại cùng trình duyệt/profile/origin khi dữ liệu trình duyệt còn tồn tại. Không yêu cầu tài khoản, đồng bộ thiết bị hoặc lưu lịch sử phía máy chủ. Khi có kết quả, khối 1 gồm HS, mô tả kế thừa, đơn vị, giải thích và phần trăm khớp theo quyết định được duyệt; khối 2 gồm đủ 33 trường thuế logic và căn cứ liên quan.

ĐỀ XUẤT: trình bày căn cứ trong hai khối hiện tại; vị trí cần duyệt. Khối thứ ba được hoãn theo DOCX-L010. Upload chứng từ, tài khoản, quản trị và thanh toán chưa được xác nhận cho MVP; chỉ bổ sung khi chủ dự án chốt phạm vi. Giao diện mẫu không tự tạo thêm phạm vi.

## 4. Hai luồng nghiệp vụ

Luồng mã: người dùng mở/tạo phiên, nhập HS; hệ thống tìm đúng mã và trả thông tin tương ứng, không bắt buộc phần trăm khớp. HS không tồn tại trong dữ liệu đang nạp phải phân biệt với lỗi xử lý. Cách xử lý đầu vào rỗng, mã nhóm 4/6 số và định dạng dấu chấm là ĐỀ XUẤT tại SRS, chờ chốt.

Luồng mô tả: nhận mô tả, đối chiếu thuộc tính và điều kiện; nếu thiếu dữ kiện cần thiết, trả NEEDS_INFORMATION cùng câu hỏi cụ thể, giữ candidates rỗng và chưa hiện mã HS hoặc hai khối kết quả gắn với ứng viên. Nhận câu trả lời và đánh giá lại; nếu vẫn thiếu thì tiếp tục hỏi. Khi đủ dữ kiện cần thiết mới trả ứng viên cùng hai khối kết quả, có thể nhiều ứng viên. Tách khớp, thiếu và mâu thuẫn; đủ dữ kiện không đồng nghĩa đúng chắc chắn. Tiêu chí đủ dữ kiện, cách xử lý mâu thuẫn, số lượng, phân trang/topK và xếp hạng vẫn chờ duyệt. Luồng tra mã trực tiếp không qua bước hỏi mô tả này.

Ví dụ mới: 180 g/m² thỏa điều kiện trọng lượng; 65% xơ staple polyester chưa chứng minh tổng xơ staple tổng hợp dưới 85%. Cần biết 35% còn lại và kiểu dệt trước khi kết luận 5514.23.00.

## 5. Quy tắc và phụ thuộc

Giữ HS dạng chuỗi, số 0 đầu, mô tả cha và đơn vị raw kg/m/m2. Không tự diễn giải dấu /. Thuế trống khác 0; VAT 8/10 không được chọn một số. Mọi căn cứ phụ lục cần dòng/phạm vi áp dụng.

DOCX-L021 ghi 56142300, khác DOCX-L013 và BT2026!F8565 ghi 55142300: chờ xác nhận, giữ nguyên dấu vết. Không dùng ảnh UI sai 100% polyester, 120 g/m² và 90% làm chuẩn.

Phụ thuộc trước nghiệm thu: quyết định về điểm khớp; chi tiết chính sách lịch sử còn mở; tiêu chí đủ dữ kiện và mâu thuẫn; phạm vi dữ liệu đầy đủ/SEN; mapping căn cứ; kiểm chứng điều kiện thuế. OPEN_QUESTIONS.md ghi các quyết định còn mở. BACKLOG.md là kế hoạch tuần tự, chưa phải bằng chứng hoàn thành.

## 6. Phát hiện từ kiểm kê dữ liệu

BT2026 có 12.000 dòng mang chuỗi mã đúng 8 chữ số; số này không phải số mã duy nhất hoặc số mã đã được xác nhận pháp lý. Có 78 mã 8 chữ số lặp, đều bắt đầu 98, với 207 dòng thuộc các nhóm lặp. Khóa dòng nguồn phải phân biệt file/phiên bản, sheet và dòng, không dùng riêng HS để ghi đè. Bốn ô F19499/F19501/F19502/F19512 có 7 chữ số và NBSP: giữ raw, đưa vào danh sách cần điều tra, chưa tự sửa/pad thành mã 8 chữ số. Đây là phát hiện nội bộ đã có nguồn, không yêu cầu chủ dự án gửi lại tài liệu.

Các việc chuẩn bị nguồn, truy tiếp chú giải và thiết kế fixture có thể tiếp tục khi câu hỏi nghiệp vụ còn mở; phê duyệt áp dụng và code từng luồng phụ thuộc quyết định tương ứng.
