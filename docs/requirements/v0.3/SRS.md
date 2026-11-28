# LogiAI — SRS v0.3

BẢN NHÁP — CHƯA NGHIỆM THU. Hai quyết định hẹp ngày 20/10/2026 được ghi tại [user-decisions-20261020.json](user-decisions-20261020.json): lưu lịch sử tại trình duyệt và hỏi dữ kiện cần thiết trước khi hiện ứng viên mô tả. Các API, cấu trúc kỹ thuật và chi tiết ngoài quyết định vẫn là ĐỀ XUẤT; TBD phải được giải quyết trước nghiệm thu phần liên quan. Không suy thành chấp thuận toàn bộ SRS.

## 1. Phiên bản và phạm vi nguồn

Bản gốc được kiểm tra hash/kích thước và đối chiếu bản trên VPS; nguồn bằng chứng, phạm vi đọc và giới hạn ở EVIDENCE.md. v0.1 chỉ nhận manifest qua prompt; v0.2 bổ sung kiểm chứng cục bộ; v0.3 kế thừa nguyên bằng chứng đó và cập nhật quyết định người dùng, không tuyên bố đọc lại toàn bộ nguồn:

| File | Bytes | SHA-256 |
|---|---:|---|
| Mô tả web Start up.docx | 3668292 | d7bddb8456349f78bc87f8ef57aa7f65d28241deeac3b03812e614151e7e41ee |
| BIEU THUE XNK 2026.04.05.xlsx | 32271537 | 2b55f20eed3f913ed4952a339f19629edbc50aab5efab4913f0012edeed0418f |
| Chu giai HS 2022 Toan tap (HQKV8).pdf | 24128370 | 3bd486891891a0095bee18bfe12257cffc8007e56cf6aa836e2e95a0047192b5 |

DOCX: toàn bộ 24 đoạn text đánh ID DOCX-L001–L024 tại EVIDENCE.md; ngày/phiên bản nội tại TBD. Excel: snapshot theo tên 2026.04.05, 39 sheet; đã stream toàn BT2026 để kiểm kê cấu trúc, mã và 33 trường thuế, chưa đối chiếu ngữ nghĩa/pháp lý mọi sheet. PDF: pdfinfo xác nhận 2.409 trang; trích bằng pdftotext -f 1205 -l 1207 và -f 1207 -l 1209 (trang vật lý từ 1), footer các trang trích trùng số trang vật lý. Đã đọc thêm 5513; chưa truy hết dẫn chiếu sang Chú giải 2/Phần XI và nhóm khác. SEN: chưa có. Không suy diễn độ bao phủ ngoài phần đã kiểm tra.

## 2. Yêu cầu chức năng

| ID | Yêu cầu |
|---|---|
| FR-01 | Tạo phiên tra cứu mới; ĐỀ XUẤT phiên mới bắt đầu rỗng và có định danh riêng. |
| FR-02 | Lưu, liệt kê và xem lại lịch sử tại trình duyệt hiện tại; lịch sử đã lưu còn xem lại được sau reload/mở lại cùng browser/profile/origin khi dữ liệu trình duyệt còn tồn tại. MVP không yêu cầu tài khoản, đồng bộ thiết bị hoặc lưu lịch sử phía máy chủ. ĐỀ XUẤT lưu đầu vào, kết quả và phiên bản nguồn; chi tiết bản lưu theo Q-12. |
| FR-03 | Xóa phiên lịch sử được chọn trên trình duyệt hiện tại. Phạm vi truy cập, xác nhận xóa, thời hạn giữ và xóa vật lý TBD; không thêm tài khoản hoặc backend history mặc định. |
| FR-04 | Tra mã HS trực tiếp, trả thông tin đúng mã trong dữ liệu nạp; không bắt buộc điểm khớp. |
| FR-05 | Tra mô tả: thiếu dữ kiện cần thiết thì hỏi bổ sung cụ thể trước khi hiện ứng viên HS; NEEDS_INFORMATION có questions thực tế, candidates rỗng và chưa hiện kết quả theo ứng viên. Sau câu trả lời phải đánh giá lại; đủ dữ kiện mới trả ứng viên, có thể nhiều mã. Tách khớp/thiếu/mâu thuẫn; tiêu chí đủ dữ kiện, mâu thuẫn, số lượng và xếp hạng còn TBD. Tra mã FR-04 vẫn trực tiếp. |
| FR-06 | Khối 1 hiển thị HS, mô tả tổng hợp có kế thừa, đơn vị, giải thích và phần trăm khớp cho tra mô tả sau khi được duyệt. |
| FR-07 | Khối 2 cung cấp đủ 33 trường thuế logic, kể cả trường trống, cùng giá trị gốc, điều kiện và căn cứ đã biết. |
| FR-08 | Căn cứ pháp lý liên kết đúng thuế hoặc phạm vi phụ lục; thiếu bằng chứng áp dụng phải thể hiện chưa xác minh. |
| FR-09 | Bảo toàn provenance của kết quả. ĐỀ XUẤT mỗi dữ kiện dẫn tới nguồn, vị trí, phiên bản và phép chuẩn hóa tương ứng. |
| FR-10 | Phân biệt thiếu dữ kiện mô tả bằng NEEDS_INFORMATION và câu hỏi theo FR-05. ĐỀ XUẤT phân biệt thêm thành công, rỗng, không tìm thấy, mâu thuẫn và lỗi xử lý; không tạo dữ liệu để lấp chỗ thiếu. |

## 3. Quy tắc nghiệp vụ

| ID | Quy tắc |
|---|---|
| BR-01 | DOCX là yêu cầu; Excel là kết quả chính; PDF hỗ trợ. SEN thiếu và phạm vi trích xuất phải được công khai. |
| BR-02 | HS là chuỗi; giữ số 0 đầu. Không pad mã nhóm 4/6 số thành mã hàng 8 số. Chuẩn hóa dấu chấm là ĐỀ XUẤT. |
| BR-03 | Mô tả phải kế thừa nhóm/phân nhóm; dòng loại khác không đứng riêng. Giữ raw kg/m/m2, chưa diễn giải dấu /. |
| BR-04 | Nhóm 5514 yêu cầu tổng xơ staple tổng hợp <85%, pha chủ yếu/duy nhất với bông và định lượng >170 g/m². |
| BR-05 | Ví dụ 65% polyester, 180 g/m² mới xác nhận điều kiện trọng lượng; 35% còn lại và kiểu dệt chưa biết. Không tự coi 35% là bông. |
| BR-06 | 5514.23 thuộc nhánh đã nhuộm, kiểu dệt khác; không bao quát vân điểm hoặc vân chéo 3/4 sợi. Giữ tham chiếu 5513 và loại trừ liên quan. |
| BR-07 | Điểm tương đồng không phải xác suất phân loại đúng. Công thức, thang, ngưỡng, bộ mẫu và người duyệt chưa chốt; 90% trên UI cũ không có giá trị chuẩn. |
| BR-08 | Đủ 33 trường theo bảng mapping, không phải 33 cột liền nhau. Không suy trường thuế từ mọi nhãn số tại hàng 5. |
| BR-09 | Trống khác 0; VAT raw 8/10 giữ nguyên. Thuế tuyệt đối/có điều kiện không chuyển thành phần trăm đơn. |
| BR-10 | Giữ văn bản, ngày và điều kiện từng thuế. RCEPT A–F dùng chung CB/CC; nhãn nguồn RCEPT được giữ khi đề xuất nhãn RCEP. |
| BR-11 | Chương 55 không đủ chứng minh áp dụng mọi phụ lục. Snapshot không chứng minh luật hiện hành cho giao dịch cụ thể. |
| BR-12 | Ghi sai khác 56142300 tại DOCX-L021 với 55142300 tại DOCX-L013/Excel; chưa tự sửa nguồn hoặc tự đổi mã người dùng. |
| BR-13 | ĐỀ XUẤT khóa dòng nguồn gồm phiên bản/hash file, sheet và row; HS không là khóa duy nhất. Mã lặp phải giữ các dòng và ngữ cảnh, không tự gộp/chọn một mức thuế. |
| BR-14 | ĐỀ XUẤT mã raw có số chữ số/ký tự bất thường được giữ riêng, normalized=null và NEEDS_SOURCE_REVIEW; không pad/chèn chữ số hoặc suy mã chuẩn từ ảnh dạng hiển thị. |
| BR-15 | Quyết định 20/10/2026 thay phần DOCX-L009 cho phép hiện ứng viên thiếu dữ kiện: phải hỏi dữ kiện cần thiết trước, chưa lộ HS ứng viên khi NEEDS_INFORMATION. Đủ dữ kiện chỉ cho phép xét/trả ứng viên, không ép một mã, không biến thành chắc chắn hoặc duyệt điểm khớp. Luồng mã trực tiếp không chịu gate này. |

## 4. Yêu cầu phi chức năng

| ID | Yêu cầu |
|---|---|
| NFR-01 | ĐỀ XUẤT dữ liệu và giải thích có thể kiểm tra ngược tới raw; vị trí chưa được cung cấp để null, không bịa citation. |
| NFR-02 | ĐỀ XUẤT thiết kế truy cập và bảo vệ lịch sử phù hợp phạm vi lưu tại trình duyệt đã chốt; chính sách truy cập, mã hóa, thời hạn giữ và xử lý xóa/lỗi còn TBD. Không tự chọn IndexedDB/localStorage hoặc thêm tài khoản/server history. Phải qua gate Security trước production. |
| NFR-03 | ĐỀ XUẤT đo độ trễ, tải đồng thời, chất lượng gợi ý và chi phí. SLA, concurrency, accuracy, chi phí mục tiêu đều TBD. |
| NFR-04 | ĐỀ XUẤT bộ fixture có phiên bản, gồm ca dương, âm, biên và thiếu dữ kiện; kết quả kiểm thử phải có bằng chứng thực thi. |
| NFR-05 | ĐỀ XUẤT nhập dữ liệu kiểm tra mapping, số trường, raw và phiên bản; cập nhật snapshot có kiểm soát, không ghi đè lịch sử âm thầm. |

## 5. Mapping 33 trường thuế

Tất cả ô dưới thuộc BT2026, dòng 8565. Nhãn có dấu ↵ biểu diễn xuống dòng nguồn; bản nhập phải giữ source_header raw. ∅ nghĩa raw rỗng, normalized=null; không có nghĩa thuế 0 hoặc được miễn. Mã trường ĐỀ XUẤT: tax_01 đến tax_33 theo STT.

| STT | Nhãn nguồn | Cột | Ô | Raw |
|---:|---|---|---|---|
| 1 | NK↵TT | K | K8565 | 18 |
| 2 | NK↵ưu↵đãi | N | N8565 | 12 |
| 3 | VAT | Q | Q8565 | 8/10 |
| 4 | ACFTA | T | T8565 | 5 |
| 5 | ATIGA | W | W8565 | 0 |
| 6 | AJCEP | Z | Z8565 | 5 |
| 7 | VJEPA | AC | AC8565 | 5 |
| 8 | AKFTA | AF | AF8565 | 0 |
| 9 | AANZFTA | AI | AI8565 | 0 |
| 10 | AIFTA | AL | AL8565 | 5 |
| 11 | VKFTA | AO | AO8565 | 0 |
| 12 | VCFTA | AR | AR8565 | 0 |
| 13 | VN-EAEU | AU | AU8565 | 0 |
| 14 | CPTPP | AX | AX8565 | 0 |
| 15 | AHKFTA | BA | BA8565 | 12 |
| 16 | VNCU | BD | BD8565 | ∅ |
| 17 | EVFTA | BG | BG8565 | 0 |
| 18 | UKVFTA | BJ | BJ8565 | 0 |
| 19 | VN-LAO | BM | BM8565 | 0 |
| 20 | VN-CAM | BP | BP8565 | ∅ |
| 21 | VIFTA | BS | BS8565 | 8.4 |
| 22 | RCEPT-A | BV | BV8565 | 12 |
| 23 | RCEPT-B | BW | BW8565 | 12 |
| 24 | RCEPT-C | BX | BX8565 | 12 |
| 25 | RCEPT-D | BY | BY8565 | 12 |
| 26 | RCEPT-E | BZ | BZ8565 | 12 |
| 27 | RCEPT-F | CA | CA8565 | 12 |
| 28 | TT↵ĐB | CG | CG8565 | ∅ |
| 29 | XK | CJ | CJ8565 | ∅ |
| 30 | XK↵CP↵TPP | CM | CM8565 | ∅ |
| 31 | XK↵EV | CP | CP8565 | ∅ |
| 32 | XK↵UKV | CS | CS8565 | ∅ |
| 33 | Thuế BV↵MT | CV | CV8565 | ∅ |

Các liên kết văn bản/ngày đã có chứng cứ:

| Trường | Ô văn bản: raw | Ô ngày: raw |
|---|---|---|
| 1 | L8565: 15/2023/QĐ-TTg | M8565: 15/07/2023 |
| 2 | O8565: 26/2023/NĐ-CP | P8565: 15/07/2023 |
| 3 | R8565: 181/2025/NĐ-CP | S8565: 01/07/2025 |
| 22–27 | CB8565: 129/2022/NĐ-CP | CC8565: 30/12/2022 |

BT2026!M3/P3/S3 ghi raw “Ngày hiệu lực”: M8565/P8565/S8565 có dateKind=source_declared_effective_date, chỉ là ý nghĩa nguồn khai báo, chưa xác minh hiệu lực pháp lý hiện hành. CC1–CC8 không có nhãn ngày (CC3:CC4 là vùng merge với anchor rỗng): CC8565 giữ sourceDateRaw=30/12/2022 và dateKind=unknown, effectiveDateRaw=null. Cột căn cứ/ngày các trường khác: TBD, không suy từ vị trí kế bên. Phân biệt ngày snapshot, ban hành và hiệu lực. PL1!H4 nêu ngày 30/06/2025 của NĐ174/2025, chưa đủ để tự gán ngày hiệu lực hoặc xác nhận áp dụng cho 55142300.

## 6. API và data contract — ĐỀ XUẤT

Revision tài liệu v0.3 không đổi namespace API `/v0.1`. Các URI/schema dưới đây là đề xuất để review, không phải implementation hoặc toàn bộ contract đã được duyệt. Chưa chọn stack, DB hoặc cơ chế lưu browser.

- Lịch sử tạo/liệt kê/xem/xóa do client quản lý tại trình duyệt theo FR-01–FR-03. Không yêu cầu server persistence cho MVP. Bộ URI `/v0.1/sessions` và `/v0.1/sessions/{id}/lookups` của v0.2 không còn là kiến trúc mặc định; chỉ là phương án hoãn nếu sau này chủ dự án mở phạm vi server history/tài khoản/đồng bộ. Không triển khai mặc định chúng để đáp ứng hai quyết định này.
- ĐỀ XUẤT `POST /v0.1/lookups`: request gồm mode=code|description, inputRaw dạng chuỗi; client mang theo facts/câu trả lời bổ sung và context cần thiết cho lần đánh giá tiếp theo. Mỗi request đủ context của chính nó; server không phải giữ phiên hỏi đáp hoặc lịch sử. Định dạng facts/context, giới hạn kích thước và xác thực đầu vào cần review riêng. Không nhận HS dạng số; dấu chấm/khoảng trắng và cấp 4/6 số chờ Q-05.
- ĐỀ XUẤT response gồm lookupId, status, sourceVersion, candidates, questions, issues; sessionId nếu dùng chỉ gắn phiên lịch sử cục bộ, không suy có DB/session server. Dữ liệu cần cho vòng hỏi tiếp được client gửi lại; stateless không thay kiểm tra tính hợp lệ phía xử lý.
- Thiếu dữ kiện cần thiết trong mode=description: status=NEEDS_INFORMATION, questions chứa câu hỏi cụ thể về thuộc tính thiếu, candidates=[]; không đưa mã hoặc hai khối kết quả ứng viên ra UI hay trường response khác để bỏ qua gate. Ví dụ AC-11 phải hỏi “35% thành phần còn lại là xơ gì, tỷ lệ từng loại?” và “Vải có kiểu dệt nào?”; không dùng câu chung “Vui lòng nhập thêm” thay câu hỏi cần thiết.
- Client gửi câu trả lời cùng context; nếu còn thiếu thì tiếp tục NEEDS_INFORMATION. Khi đạt tiêu chí đủ dữ kiện được duyệt, mới xét/trả candidates; vẫn có thể nhiều mã và không khẳng định chắc chắn. Tiêu chí này, cách xử lý mâu thuẫn, số lượng, xếp hạng và topK/phân trang vẫn theo Q-02. Không tự coi mâu thuẫn là đủ dữ kiện để tiếp tục.
- mode=code xử lý trực tiếp thông tin đúng mã như FR-04, không yêu cầu các câu hỏi thuộc tính dành cho mode=description. Mỗi ứng viên khi được phép trả có sourceRecordId, sourceRecords, hsRaw, hsNormalized, descriptionRawParts, descriptionComposed, unitRaw, matched, missing, conflicting, explanation, similarity, taxes, legalReferences, provenance.
- sourceRecords[].reviewStatus có VALIDATED_LEXICAL hoặc NEEDS_SOURCE_REVIEW; đây là trạng thái kiểm tra cấu trúc dòng nguồn, không phải kết luận pháp lý hay response.status. Dòng NEEDS_SOURCE_REVIEW giữ raw và provenance, không dùng như ứng viên HS đã chuẩn hóa; response nêu vấn đề nguồn trong issues, không coi dữ liệu lỗi là mã chắc chắn.
- similarity gồm value, scale, methodVersion, approvalStatus; khi chưa duyệt để value=null, trạng thái AWAITING_APPROVAL. Đây là phương án bản thử nghiệm; chưa đáp ứng nghiệm thu phần trăm tại FR-06.
- Mỗi tax gồm fieldId, sourceLabelRaw, displayLabel, rawValue, normalizedValue, rateType, availability, conditions, legalRaw, sourceDateRaw, dateKind, effectiveDateRaw, provenance. rateType có percent|absolute|conditional|unknown; chỉ chuẩn hóa khi đủ chứng cứ. Rỗng không suy thành không áp dụng. sourceDateRaw luôn giữ giá trị gốc; dateKind mặc định unknown, chỉ điền effectiveDateRaw nếu nhãn nguồn xác định rõ; trường này không xác nhận hiệu lực hiện hành.
- Provenance gồm file, sha256, sheet, row, cell, physicalPage1Based, printedPageLabel, version, sourceDateRaw, dateKind; không dùng một trường page mơ hồ. Hai loại số trang chỉ đồng nhất khi đã đối chiếu. sourceRecordId là định danh dòng nguồn, không dùng riêng HS; hợp nhất các dòng thành ứng viên cần quy tắc được duyệt. Mỗi giá trị giữ raw/normalized và phép chuyển đổi. Điều kiện áp dụng liên kết riêng với bằng chứng; thành phần chưa có để null kèm lý do.

ĐỀ XUẤT trạng thái ngoài nhánh hỏi đã chốt: OK khi xử lý thành công; CONFLICT khi mâu thuẫn; EMPTY_INPUT khi rỗng; NOT_FOUND khi không có trong dữ liệu nạp; ERROR khi xử lý thất bại. Mã HTTP và việc lưu nháp/lần tra lỗi/kết quả thiếu tại trình duyệt TBD (Q-12). Lỗi không được trả như kết quả rỗng thành công. NEEDS_INFORMATION là thiếu dữ kiện, không phải kết luận không tìm thấy mã hoặc lỗi hệ thống.

## 7. Tiêu chí chấp nhận dự kiến

Tất cả AC dưới đây CHƯA CHẠY. Hành vi lưu tại trình duyệt và hỏi trước có quyết định hẹp của người dùng; contract kỹ thuật/chi tiết ngoài quyết định vẫn là ĐỀ XUẤT cần duyệt.

- AC-01: Tạo phiên mới không ghi đè phiên cũ; phiên mới chưa có lần tra.
- AC-02: Xem lại đúng đầu vào/kết quả đã lưu; ĐỀ XUẤT giữ phiên bản nguồn cũ, tra lại tạo kết quả mới có dấu vết.
- AC-03: Xóa đúng phiên được chọn, không ảnh hưởng phiên khác; quyền và cách xóa vật lý phải phù hợp quyết định Q-04.
- AC-04: Tra trực tiếp 55142300 trả dòng F8565 và dữ liệu liên quan; không yêu cầu phần trăm khớp.
- AC-05: ĐỀ XUẤT 5514.23.00 chuẩn hóa thành chuỗi 55142300 nhưng giữ nguyên đầu vào; không thay đổi chữ số.
- AC-06: Fixture HS dạng chuỗi có số 0 đầu giữ nguyên qua API, lưu lịch sử và hiển thị; fixture không mặc nhiên là mã pháp lý hợp lệ.
- AC-07: Đầu vào nhóm 4/6 số không được pad thành mã hàng; cách trả cấp nhóm cần quyết định Q-05.
- AC-08: Đầu vào rỗng trả EMPTY_INPUT theo đề xuất; không sinh ứng viên hoặc điểm khớp.
- AC-09: Mã không có trong tập dữ liệu nạp trả NOT_FOUND; không kết luận mã không tồn tại trên toàn danh mục HS.
- AC-10: Mô tả 55142300 kế thừa G8557, G8562, G8565; không chỉ hiện loại khác. I8565 giữ raw kg/m/m2.
- AC-11: Mẫu 65% polyester đã nhuộm, 180 g/m² ghi trọng lượng khớp trong phân tích; vì thiếu thành phần 35% và kiểu dệt, trả NEEDS_INFORMATION với câu hỏi thực tế về hai dữ kiện này. candidates=[]; chưa hiện 5514.23.00 hoặc mã ứng viên/thuế gắn mã khác. Không coi 35% còn lại là bông.
- AC-12: Đúng 170 g/m² không thỏa >170 của 5514, dù các thuộc tính khác phù hợp.
- AC-13: Tổng xơ staple tổng hợp đúng 85% không thỏa <85%; không nhầm với riêng tỷ lệ polyester.
- AC-14: Mẫu UI cũ tại DOCX image2.png/image7.png (đã xem trực tiếp; không chỉ từ ghi chú) 100% polyester, 120 g/m² không được kết luận 5514.23.00; không tái sử dụng 90% hoặc giải thích sai.
- AC-15: Fixture giả lập 65% staple polyester, 35% bông, đã nhuộm, 180 g/m², kiểu dệt khác phù hợp các điều kiện đã trích. Nếu đáp ứng bộ tiêu chí đủ dữ kiện được duyệt, cho phép trả ứng viên; vẫn giữ tham chiếu/giới hạn chú giải, không suy là phân loại chắc chắn hoặc bắt buộc một mã.
- AC-16: Fixture vân điểm hoặc vân chéo 3/4 sợi không được xếp vào 5514.23; đối chiếu nhánh 5514.21/5514.22 tại PDF p1207.
- AC-17: Mô tả đồng thời 100% polyester và 35% bông phải thể hiện mâu thuẫn; không tự chọn bỏ một tỷ lệ để kết luận. Có được tiếp tục trả ứng viên khi mâu thuẫn chưa giải quyết hay không vẫn TBD tại Q-02; không đánh dấu ca này đạt hoặc tự đặt nhánh tiếp tục.
- AC-18: Mô tả thiếu dữ kiện cần thiết phải trả NEEDS_INFORMATION, questions không rỗng và hỏi đúng dữ kiện đang thiếu; candidates=[] và UI chưa hiện mã/khối kết quả ứng viên. Sau khi đủ dữ kiện có thể trả nhiều ứng viên, không tự ấn định số lượng, topK/phân trang hoặc xếp hạng trước phần Q-02 còn mở.
- AC-19: Chưa duyệt thang điểm thì không tạo số phần trăm; sau duyệt phải dẫn methodVersion, không gọi điểm là xác suất đúng.
- AC-20: Sai khác DOCX-L021 được ghi nhận; truy vấn 56142300 không tự chuyển sang 55142300 hoặc bị kết luận không tồn tại chỉ từ trích xuất.
- AC-21: Kết quả có đúng 33 khóa tax_01–tax_33 theo mapping tới CV; RCEPT có sáu trường; nhãn số lạc ở hàng 5 không sinh trường thuế.
- AC-22: BD8565/BP8565 trống có normalized=null; W8565 raw 0 được phân biệt với trống; không suy miễn thuế từ ô trống.
- AC-23: Q8565 giữ raw 8/10 và điều kiện chưa rõ; không tự chọn 8 hoặc 10.
- AC-24: Thuế có raw phức hợp phải giữ nguyên, không chuyển thành phần trăm đơn: K901="60 (NHN: 120)", Q22="*/8/10", T58="0 (-PH)", AX123="2,7; M: 5,4", CM1732="2,7/0; M: 4/0", CV3246="MT". Các chuỗi này là fixture nguồn thực, chưa diễn giải loại thuế/điều kiện/miễn thuế. Fixture giả lập thuế tuyệt đối phải gắn nhãn riêng.
- AC-25: Thuế K, N, Q liên kết lần lượt L/M, O/P, R/S cùng raw đã nêu; không gán NĐ26/2023 cho mọi thuế.
- AC-26: Sáu trường BV–CA dùng chung CB8565/CC8565; chuẩn hóa nhãn RCEP nếu được duyệt vẫn giữ RCEPT nguồn.
- AC-27: PL1!H3/H4 chỉ chứng minh tên danh mục và văn bản kèm theo; chưa có dòng/phạm vi hàng hóa thì không xác nhận áp dụng chỉ vì Chương 55.
- AC-28: Có thể kiểm tra file/sheet/row/cell/physicalPage1Based/printedPageLabel/version/sourceDateRaw/dateKind tương ứng; raw và normalized không lẫn; dữ kiện chưa biết và SEN thiếu được đánh dấu. CC8565 không được tự nhận là ngày hiệu lực chỉ vì có raw ngày; M/P/S có nhãn hiệu lực nhưng vẫn không chứng minh hiệu lực hiện hành.
- AC-29: Lỗi xử lý trả ERROR theo đề xuất, tách NOT_FOUND; thiếu dữ liệu nguồn không được bù bằng thuế/căn cứ tự tạo.
- AC-30: Kết quả nêu snapshot 2026.04.05 và trạng thái chưa xác minh pháp lý hiện hành; lịch sử không âm thầm đổi khi nguồn cập nhật.
- AC-31: Giữ dẫn chiếu chú giải 5513 và nội dung loại trừ nhóm 30.05 đúng nguyên văn tại nguồn. Toàn văn PDF đã được cung cấp; đã đọc thêm phần 5513 ở trang vật lý 1205–1207, còn dẫn chiếu chuyển tiếp chưa đối chiếu hết phải ghi chưa kiểm tra, không ghi thành tài liệu người dùng chưa cung cấp.
- AC-32: Chưa duyệt chỉ tiêu vận hành hoặc chính sách quyền thì ghi TBD/gate còn mở; không công bố SLA, accuracy hay production-ready.
- AC-33: Với các dòng cùng F="98050000" tại 19076–19084, giữ đủ chín sourceRecordId khác nhau; không upsert theo riêng HS, không chọn/gộp thuế trước quy tắc đã duyệt.
- AC-34: F19499/F19501/F19502 raw="9849170\u00a0" và F19512 raw="9849190\u00a0" giữ đúng 7 chữ số + NBSP, normalized=null và NEEDS_SOURCE_REVIEW; không coi raw length=8 là tám chữ số hoặc tự chèn số.
- AC-35: Trong cùng browser/profile/origin, một phiên lịch sử đã lưu vẫn xem lại được sau reload và sau đóng/mở lại bình thường khi dữ liệu trình duyệt còn tồn tại; không chỉ giữ trong bộ nhớ của tab. Không tự đặt thời hạn giữ hoặc cách xử lý nháp/lỗi.
- AC-36: Tạo/xem/xóa lịch sử MVP tại trình duyệt không yêu cầu tài khoản, đồng bộ thiết bị hoặc API lưu lịch sử server. Việc tra cứu có thể gọi API xử lý stateless theo đề xuất; điều đó không tạo nghĩa vụ lưu lịch sử phía máy chủ. Không hứa khôi phục lịch sử trên browser/profile/thiết bị khác hoặc sau xóa dữ liệu trình duyệt.
- AC-37: Với mô tả cần hai dữ kiện như AC-11, câu trả lời mới chỉ bổ sung một dữ kiện thì tiếp tục NEEDS_INFORMATION và hỏi phần còn thiếu, candidates=[]; chỉ khi đáp ứng tiêu chí đủ dữ kiện được duyệt mới xét/trả ứng viên. Không buộc một HS hoặc coi sufficiency là certainty.
- AC-38: Cùng thời điểm luồng mô tả đang cần bổ sung, nhập mã chính xác 55142300 vào mode=code vẫn tra trực tiếp như AC-04, không bị hỏi thành phần/kiểu dệt hoặc áp điều kiện đủ dữ kiện của mô tả. Không quyết định thay Q-05 về mã 4/6 số hoặc định dạng chưa chốt.

## 8. Kiểm kê đầu vào và giới hạn

Bằng chứng máy đọc: bt2026-inventory.json. Có 19.901 dòng XML; 15.115 dòng F chỉ chứa chữ số, gồm 1.081 dòng 4 số, 2.034 dòng 6 số và 12.000 dòng 8 số, tất cả lưu shared-string. 1.199 dòng ở mọi cấp giữ số 0 đầu. Có 78 mã 8 số lặp, tất cả prefix 98; 207 dòng thuộc nhóm lặp, 129 dòng vượt lần xuất hiện đầu. Đây là số dòng/chuỗi raw, không phải xác nhận phân loại HS hay hiệu lực pháp lý.

Riêng 12.000 dòng 8 số × 33 trường = 396.000 ô: 104.905 trống, 186.375 biểu diễn số 0, 52.905 số thập phân đơn khác 0 và 51.815 raw không phải số thập phân đơn theo quy tắc lexical của báo cáo. Không suy nhóm cuối đều là thuế điều kiện; dữ liệu dấu phẩy thập phân, ký hiệu và công thức cần bộ giải nghĩa riêng. Chưa diễn giải đầy đủ các phụ lục hoặc toàn bộ chú giải.
