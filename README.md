# CubeRank Live · IE221

**Xây dựng hệ thống RESTful API quản lý thi đấu Rubik và cập nhật bảng xếp hạng trực tiếp theo thể thức WCA**

Đồ án chủ đề 2, chạy trên máy cá nhân. FastAPI phục vụ nghiệp vụ, SQLite lưu dữ liệu và trang HTML theo dõi bảng xếp hạng trực tiếp. Lớp Python và phương thức tính điểm dùng tiếng Việt không dấu theo bài tập trên lớp. Tên hiển thị và dữ liệu mẫu dùng tiếng Việt có dấu. URL, khóa JSON, tên cột SQL và mã kỹ thuật được giữ ổn định. Tài liệu này hướng dẫn phát triển và thực hành, không tính là báo cáo theo template nộp môn.

[Đối chiếu yêu cầu môn học, minh chứng và điểm cần xác nhận](docs/doi-chieu-ie221.md)

## Chạy trên Windows

Dùng Python 3.13 và PowerShell trong thư mục CubeRank.

```powershell
.\run.ps1
```

Script tạo môi trường riêng và cài các gói đã cố định phiên bản khi thiếu FastAPI hoặc Uvicorn. Nếu đã có môi trường nhưng muốn khớp hoàn toàn, dùng `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Có thể khởi động trực tiếp bằng `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8221`. Dùng Ctrl+C để dừng tiến trình trong terminal chạy server.

- [Bảng xếp hạng](http://127.0.0.1:8221/) và [Swagger](http://127.0.0.1:8221/docs). Swagger mặc định dùng tài nguyên CDN. Trang bảng hạng chạy với tệp tĩnh cục bộ.
- [Danh sách API](docs/api.md), [OpenAPI](docs/openapi.json) và [Postman Collection](docs/CubeRank.postman_collection.json).
- [Thiết kế lớp, ERD và luồng xử lý](docs/thiet-ke.md), [kiểm thử và đối chiếu](docs/kiem-thu.md), [nguồn dữ liệu và mã nguồn tham khảo](data/README.md).
- Khi khởi tạo thành công lần đầu, SQLite nằm ở `runtime/cuberank.db`. Xem tài khoản quản trị máy này ở `runtime/cuberank.admin.txt` (hai dòng, tên rồi mật khẩu). Mật khẩu được sinh ngẫu nhiên mỗi lần tạo CSDL mới. Không đưa thư mục runtime vào Git hay bản nộp công khai. Khi demo trên máy khác, chạy dự án để sinh thông tin mới.
- Các tài khoản WCA mô phỏng không có mật khẩu. Tài khoản mới đăng ký qua API chỉ có vai trò thí sinh. Đăng nhập qua Swagger, sao chép giá trị access_token, bấm Authorize và dán riêng giá trị đó. Phiên hết hạn sau 8 giờ. Trang theo dõi chỉ giữ token trong bộ nhớ của trang.

## Thử trong 2 phút

1. Mở 2 cửa sổ ở cùng URL. Một cửa sổ đăng nhập ban tổ chức, cửa sổ còn lại làm khán giả. Đảm bảo cả hai đang xem đúng mã vòng. Nếu đã chỉnh demo cũ, bấm **Tạo bản demo**, sao chép URL có tham số round sang cửa sổ khán giả.
2. Bản demo có 79 trong 80 lượt. K có 4 lượt. F đã đạt 6,01 giây. Trang hỏi API xem K phải đạt bao nhiêu để vượt F.
3. Bấm **Nhập điểm**, chọn K, nhập **6,81** giây rồi lưu. Khán giả tự thấy K lên hạng 2 nhờ lượt tốt nhất là 4,90 so với 5,71. Dùng **Nhập điểm** lần nữa, chọn K và **Sửa lượt 5**, nhập **6,85** cùng lý do. K trở về hạng 3.
4. Tua về v79, v80, v81. Phiên bản tăng mỗi lần sửa, số lượt vẫn là 80. Nhấn **Mới nhất** để quay lại theo dõi trực tiếp. **Chốt vòng** khóa ghi vĩnh viễn trên bản này.
5. Chọn VN 2025 để xem các vòng gốc. Thứ tự nhập điểm được mô phỏng. Kết quả tính từ thời gian công bố của WCA.
6. Chạy Collection tuần tự để thử giải mới, đăng ký và duyệt, rút đơn, xem phiếu cá nhân khi chưa công bố bảng hạng, nhập 3 lượt 6×6, gửi yêu cầu, phản hồi và khóa vòng. Điền biến adminPassword ở Postman cục bộ, không lưu bí mật vào file trong Git. Mỗi lần chạy tạo dữ liệu mới. Các nghiệp vụ quản lý giải và đăng ký dùng API, màn hình chính tập trung vào bảng hạng và nhập/sửa điểm.

## Đọc code theo bài tập trên lớp

1. Đọc [scoring.py](app/scoring.py) cùng [test_scoring.py](tests/test_scoring.py). So sánh cách TheThuc.xep_hang gọi cham_phieu và tinh_thanh_tich với vòng lặp gọi tinh_tien_dien của từng hộ trong BTTH4.
2. Đọc [schema.sql](app/schema.sql), [db.py](app/db.py) và [seed.py](app/seed.py) để hiểu khóa ngoại, giao dịch và cách tái tạo bảng từ dữ liệu CSV.
3. Đọc [service.py](app/service.py), [live.py](app/live.py) và [catalog.py](app/catalog.py). Theo dõi một lượt nhập từ request đến SQL và từ thông báo SSE trở lại màn hình. [schemas.py](app/schemas.py) kiểm tra dữ liệu, [access.py](app/access.py) phân quyền.
4. Kiểm tra [web/app.js](web/app.js). Mọi giá trị hạng và ngưỡng vượt đối thủ đều được lấy từ Python.
5. Sau khi đổi API, chạy `.\.venv\Scripts\python.exe -m tools.export_api` và kiểm tra lại collection.

## Giới hạn của bản môn học

- Áp dụng các nội dung tính thời gian trong danh mục. Mỗi lượt mới có thời gian cuối dưới 10 phút, hỗ trợ một mức +2, DNF hoặc DNS. Dữ liệu gốc có thể có lượt dài hơn. Chưa có xử lý nhiều khoản phạt cộng dồn, giới hạn thời gian tích lũy, lượt thi bổ sung hay tự chọn người vào vòng sau. BTC chọn danh sách được duyệt cho từng vòng.
- Hai cách hiển thị gồm công khai trực tiếp và chỉ công bố khi chốt. Chưa hạn chế riêng theo nhóm thi. Không dùng bản này để chứng nhận thành tích WCA. Phân tích lượt cuối chỉ cho Ao5. Khả năng vượt một đối thủ không bảo đảm một hạng cụ thể nếu những người khác vẫn còn lượt.
- Mô hình một BTC chung, một máy chạy SQLite cho đồ án. Không đưa máy chủ demo hoặc mật khẩu khởi tạo ra Internet. Không kết nối hệ thống nghiệp vụ WCA và không gửi dữ liệu lên GitHub.
- Các commit mang tên Codex ghi lại phần khởi tạo với trợ giúp AI. Hai thành viên cần tự hiểu, review, kiểm thử và ghi lịch sử đóng góp đúng thực tế. Trong báo cáo nói rõ nguồn và phạm vi tự làm.
