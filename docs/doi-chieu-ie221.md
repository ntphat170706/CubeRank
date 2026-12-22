# Rà soát CubeRank Live theo tài liệu IE221

Ngày kiểm tra 22/12/2026. Tài liệu dùng để soát trước khi nộp, không thay thế báo cáo theo mẫu. Chưa có nội dung đề tài được giảng viên duyệt hoặc thông báo nộp riêng của lớp trong các tài liệu đã xem.

## Căn cứ trong thư mục môn

- [Hướng dẫn làm đồ án](../../Tai_lieu/Huớg%20dẫn%20cách%20làm%20đồ%20án%20môn.docx), mục I, II, III.1–4.
- [Đề cương 2023–2024](../../Tai_lieu/IE221_HK2_2023-2024.pdf), trang 5–6, mục A4. Đồ án chiếm 50%. Phân bổ A1 và A3 giữa mục 5 và 6 không thống nhất, cả hai cùng ghi A4 là 50%.
- [Mẫu báo cáo](../../Tai_lieu/Template_IE221_New.docx), các phần Giới thiệu, Kết luận, Tài liệu tham khảo, Phụ lục và lưu ý nộp bài.
- [Gói tài liệu](../../Tai_lieu/drive-download-20260908T063302Z-1-001.zip), Do_an/Slide.pptx, bài 01 trang PDF 25, bài 08 trang PDF 5–6, bài 09 MVC và mã mẫu MVC. Đối chiếu thêm ảnh giảng trên lớp về lớp Phuong và bài BTTH4.
- [Ảnh thư mục nộp mẫu](../../nội%20dung%20cần%20phải%20nạp%20cho%20đồ%20án%20cuối%20kì.png). Đây là ví dụ tên tệp, có điểm khác với mẫu Word.

## Sản phẩm và minh chứng

| Nội dung | Kết quả kiểm tra | Nơi đối chiếu |
|---|---|---|
| I, chủ đề 2 | Python và Web API. Frontend tùy chọn. Không yêu cầu dùng Django hay SQL Server cụ thể | [Khởi động](../app/main.py) |
| III.1, CSDL | 9 bảng, trong giới hạn 5–10. Không có trường tiền tệ. Tên thí sinh, giải, vòng và nội dung tra soát mẫu có dấu | [SQL](../app/schema.sql), [nguồn dữ liệu](../data/README.md) |
| III.2, tối thiểu hai đối tượng | Thí sinh đã đăng ký và khách. Ban tổ chức có quyền quản lý giải, duyệt đăng ký và điểm. Không mô tả BTC là quản trị viên hệ thống có đủ chức năng quản lý tài khoản và cấu hình | [Phân quyền](../app/access.py), [đăng ký](../app/catalog.py) |
| III.3, API | 25 cặp phương thức và đường dẫn trên 24 mẫu URL, gồm 24 thao tác HTTP thông thường và 1 luồng SSE. Đăng nhập, đăng ký tài khoản, GET, POST, PUT, DELETE. Với đăng ký dự thi, tạo đơn, xem, duyệt và rút đơn minh họa đủ bốn phương thức | [Danh mục](api.md), [đặc tả](openapi.json) |
| III.3, Postman | Đã chạy Collection bằng Newman, gồm script và biến. Chưa thao tác trong ứng dụng Postman. Nên có ảnh kết quả Collection Runner khi làm phụ lục hình | [Collection](CubeRank.postman_collection.json), [kết quả](ket-qua-newman.txt) |
| III.4, phương pháp | Có lớp trừu tượng, đa hình, dữ liệu bất biến, sơ đồ lớp và MVC điều chỉnh cho API. Một số route CRUD gọi SQL trực tiếp. Không tuyên bố tách hoàn toàn các tầng | [Thiết kế](thiet-ke.md), [tính điểm](../app/scoring.py) |
| A4, chất lượng sản phẩm | Có module, package, kiểm thử, lịch sử Git cục bộ của Codex. Cần đối chiếu danh sách chức năng được duyệt và lịch sử đóng góp thật của nhóm | [Kiểm thử](kiem-thu.md) |

**Quy ước tên.** Mục III.1 nói về dữ liệu dùng tiếng Việt có dấu. Các tài liệu đã xem không ghi yêu cầu tiếng Việt cho định danh mã nguồn. Lớp và phương thức tính điểm dùng tiếng Việt không dấu như bài trên lớp. Các trường trao đổi JSON, tên bảng, URL và mã máy như live, DNF, DNS, 333 được giữ ổn định. Tên hiển thị “Thí sinh VN001” thay thế danh tính, không gán họ tên giả cho kết quả người thật. Không ép tên riêng người dùng phải chứa ký tự có dấu.

## Soát bản nộp theo thang 10 của A4

| Điểm | Việc phải kiểm tra ở bản nộp |
|---|---|
| 1 bố cục | Dùng đúng mẫu, tiêu đề in hoa tối đa 3 dòng, ghi nhóm và thành viên, không ghi GVHD. Phần từ Giới thiệu đến Kết luận dài 5–10 trang, không tính bìa, TLTK và phụ lục. Không tự thêm mục lục, lời cảm ơn, tóm tắt. Kiểm tra footer, Heading, BT, G1 và TLTK |
| 2 nội dung | Giới thiệu khoảng 10 dòng trong hai đoạn. Nêu bài toán, cách làm, kết quả, nguồn, phần kế thừa và phần thực hiện có hỗ trợ AI. Dẫn trước hình, có chú thích và giải thích sau hình. Nêu CSDL, sơ đồ chức năng và chức năng hài lòng nhất, lớp, MVC và kiểm thử. Ảnh màn hình và code để ở phụ lục. Kết luận khoảng 10 dòng nêu kết quả và hạn chế, không ghi hướng phát triển |
| 1 slide | Slide mẫu không ghi GVHD. Gợi ý 1 slide giới thiệu, tối đa 10 slide phần nội dung, 1–2 slide kết quả. Nên có so sánh v79, v80, v81. Mốc 8 phút thuyết trình và 8 phút demo nằm trong slide mẫu, cần ưu tiên lịch thực tế của lớp |
| 1 trình bày | Nắm được mã nguồn và giải thích được kết quả. Hệ tập trung dùng một laptop, mở sẵn Word, slide, mã nguồn nền sáng và ứng dụng đang chạy |
| 5 sản phẩm | Đối chiếu chức năng đã được duyệt. Minh họa hai vai trò, thao tác sai quyền, một ca tính điểm bằng tay và sửa điểm. Giữ lịch sử thật của hai thành viên, không tính commit của công cụ là đóng góp cá nhân |

**Các cảnh báo ghi trong mẫu Word.** Sai template bị trừ 2 điểm, sai style TLTK bị trừ 1 điểm, vi phạm điều không nên làm bị trừ 0,5 điểm mỗi lần, sao chép nguyên xi trên Internet nhận 0 điểm. Ghi GVHD và thiếu minh bạch đều bị cảnh báo trừ điểm. Mẫu không chỉ rõ mức cho từng trường hợp này. Tài liệu web ghi tên bài, liên kết và ngày truy cập.

**Phụ lục.** Ghi công việc thực tế của từng thành viên. Phụ lục tóm tắt kết quả là bắt buộc, cần nêu chủ đề, giải pháp, tài khoản thử của hai vai trò, số chức năng, API, mục hài lòng nhất kèm trang và loại kiểm thử. Dùng tài khoản dành riêng cho bản chấm, kiểm tra đăng nhập được sau khi chuyển máy. Máy mới tự sinh mật khẩu quản trị khác. Không đưa mật khẩu cá nhân, token hay CSDL đang sử dụng lên Git. Các số 20 chức năng và 30 API là ví dụ trong mẫu, không thấy quy định số lượng tối thiểu. Phân biệt nhóm chức năng, thao tác API và số ca kiểm thử.

**Tệp cần nộp.** Báo cáo DOCX và PDF, slide PPTX và PDF, mã nguồn kèm dữ liệu tái tạo, đặt tiền tố NhomXX theo số nhóm thật. Hệ trực tuyến bắt buộc video tối đa 15 phút thấy mặt các thành viên. Hệ tập trung không bắt buộc. Không nén chung tất cả sản phẩm và không thay toàn bộ bằng một liên kết Drive. Mẫu Word ghi không nén từng sản phẩm nhưng ảnh ví dụ lại có Nhom01_Code.rar. Xác nhận riêng cách đóng gói code trên kênh nộp hiện hành. Mẫu nhắc cả 50 MB và 60 MB. CSV của dự án dưới cả hai ngưỡng. Loại .venv, runtime, cache và bí mật ra khỏi bản mã nguồn chia sẻ.

## Câu hỏi dễ gặp

- **Tại sao có 79/80 lượt?** Đó là bản sao của một vòng chung kết, chừa lượt cuối để demo. Tập kết quả gốc có 8.366 lượt. Thứ tự nhập là mô phỏng.
- **Tại sao không đọc hạng từ CSV?** Khi nạp dữ liệu, thuật toán tự xếp theo lượt thi. Hạng và điểm gốc chỉ là đáp án kiểm tra. Phép kiểm tra này dùng bản trích cố định, không xác nhận mọi quy tắc WCA hay mọi ô trên website.
- **Đa hình nằm ở đâu?** TheThuc.cham_phieu gọi tinh_thanh_tich của lớp cụ thể. TrungBinhLoaiBien5 bỏ hai biên, TrungBinh3 cần ba lượt hợp lệ, TotNhat3 lấy lượt hợp lệ tốt nhất.
- **Cập nhật trực tiếp có nghĩa gì?** Khi ghi thành công, SSE phát thông báo phiên bản và trang tải lại bảng. Thiếu lượt vẫn hiện tiến độ, chỉ có thứ hạng khi đủ điều kiện. Hệ thống chưa kết nối đồng hồ thi hoặc đồng bộ với WCA.
- **Dữ liệu ẩn được bảo vệ thế nào?** Trước khi chốt vòng ở chế độ after, khách không xem được bảng hạng, phép so sánh, mốc vượt hoặc kênh SSE. Thí sinh đăng nhập có thể xem phiếu của chính mình và gửi yêu cầu kiểm tra.
