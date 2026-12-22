# Kiểm thử CubeRank Live

Đã chạy ngày 22 và 23/12/2026 trên Windows, Python 3.13 và Google Chrome. Các kiểm thử tự tạo SQLite tạm, không dùng mật khẩu quản trị hay thay đổi giải đang chạy ở cổng 8221.

## Kết quả

| Phần | Ca kiểm thử | Kết quả |
|---|---|---|
| [Lớp tính điểm](../tests/test_scoring.py) | 20 trường hợp tính Ao5, Mo3, Bo3, DNF, DNS, làm tròn, phạt, hạng bằng nhau, thiếu và thừa lượt, mốc vượt | 20/20 |
| [API và SQLite](../tests/test_api.py) | Kho dữ liệu, phiên đăng nhập, vòng đời giải, phát lại, ghi đồng thời, rollback, mở lại ứng dụng, dừng sớm, chuyển nhãn và lỗi tiếng Việt | 12/12 |
| [Thuật toán và vòng thi](../tests/test_engine.py) | Chọn lượt trùng, phạt, đồng hạng, duyệt tuần tự 59.999 giá trị cho từng tình huống trong 6 bộ dữ liệu, từ chối mở vòng sai | 18/18 |
| [Cài đặt](../tests/test_setup.py) | Đăng nhập hai vai trò, kiểm tra bản minh họa tách riêng, ranh giới SQL và đặc tả API | 4/4 |
| [Dữ liệu Postman](../tests/test_collection.py) | Phát tuần tự 34 HTTP request từ JSON vào TestClient, thay biến và kiểm tra mã phản hồi | 1/1 |
| [Newman 6.2.1](ket-qua-newman.txt) | Chạy 34 request HTTP trên máy chủ tạm, gồm cả JavaScript trước và sau request | 43/43 phép kiểm tra |
| [Hai cửa sổ Chrome](../tests/browser_check.py) | Đăng nhập, ghi và sửa điểm, khán giả tự cập nhật, giải thích điểm, ngắt và kết nối lại, tua lại, đổi vòng, kiểm tra chiều rộng màn hình 390 px | Đạt |
| Chất lượng mã Python | Ruff kiểm tra 35 tệp Python. pip check kiểm tra phụ thuộc | Đạt |

Tổng cộng 55 ca pytest. Có một cảnh báo từ Starlette về việc dùng httpx với TestClient. Khi cập nhật bộ thư viện cần kiểm tra lại tương thích với httpx2. Kịch bản Chrome và Newman chạy riêng. Ảnh khi [còn một lượt](desktop.png) và [sau khi kết nối lại](mobile.png) do kịch bản chụp. Kiểm tra di động dùng khung nhìn Chrome trên máy tính.

## Tái lập từ thư mục CubeRank

Khởi tạo môi trường bằng run.ps1 theo [README](../README.md). Chạy các lệnh sau trong cửa sổ PowerShell khác.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check app tests tools
.\.venv\Scripts\ruff.exe format --check app tests tools
.\.venv\Scripts\python.exe -m pip check
```

Kiểm thử trình duyệt cần Chrome và một thư viện tùy chọn đã cài trên máy phát triển.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright==1.66.1
.\.venv\Scripts\python.exe -m tests.browser_check
```

Chạy `python -m tools.check_postman` từ môi trường dự án với Newman trong PATH hoặc bản cài tạm trên máy phát triển. Máy chủ dùng cổng ngẫu nhiên trên 127.0.0.1 và CSDL riêng. Bản ghi kết quả không chứa mật khẩu hoặc token.

Muốn chạy bằng Postman, nhập [Collection](CubeRank.postman_collection.json), đặt adminPassword cục bộ, mở máy chủ và Run collection theo thứ tự mặc định. Khác với pytest, thao tác này chạy cả JavaScript trong Postman và tạo dữ liệu thật trong CSDL của máy chủ. Đã chạy lại bằng Postman CLI trên bản dữ liệu tạm. Cả 43 phép kiểm tra trên 34 yêu cầu đều đạt. Với bản minh họa, đặt `baseUrl` thành `http://127.0.0.1:8222/api` và dùng mật khẩu ban tổ chức in trên cửa sổ chạy thử.

## Các tình huống dùng để bảo vệ

| Mã | Dữ liệu và hành động | Kết quả mong đợi đã kiểm tra |
|---|---|---|
| KT01 | Tạo CSDL mới từ CSV và đọc bảng hạng của 27 vòng | 244 mã, 1.807 phiếu, 8.366 lượt. Khớp thứ hạng, lượt tốt nhất và điểm dùng để xếp hạng trên từng phiếu. SQLite integrity_check trả ok, foreign_key_check rỗng |
| KT02 | Nhập 5,03 – 6,20 – 4,90 – 7,14 rồi thử 6,81 và 6,82 | Mốc tối đa là 6,81. Ao5 tương ứng là 6,01 và 6,02. Trường hợp đầu vượt F nhờ best |
| KT03 | Thêm lượt 5 của K bằng 6,81, sửa thành 6,85 kèm lý do | v79 chưa xếp, v80 hạng 2, v81 hạng 3. Compare có hai phiếu thay đổi, history có lý do |
| KT04 | Hai yêu cầu ghi cùng phiên bản 79 | Một phản hồi 201 và một phản hồi 409. Không ghi đè lẫn nhau |
| KT05 | Đăng ký trùng, tự cấp quyền, thí sinh nhập điểm, truy cập sau đăng xuất | Lần lượt trả 409, 422, 403, 401 |
| KT06 | Vòng chỉ công bố sau chốt, khán giả gọi rankings, stream, compare khi còn thi | Cả ba trả 403. Sau khi chốt, đọc được điểm Mo3 bằng 701 phần trăm giây |
| KT07 | Chốt khi còn yêu cầu kiểm tra điểm, sau đó phản hồi và chốt lại | Trả 409 rồi 200. Sau khi chốt, sửa điểm trả 409 |
| KT08 | Cập nhật phiên bản rồi cố ý ghi trạng thái không hợp lệ trong cùng giao dịch | Toàn bộ giao dịch được hoàn tác |
| KT09 | Lưu lượt, đóng ứng dụng và khởi tạo lại cùng CSDL | JSON bảng hạng v80 giữ nguyên, không nhập trùng kho kết quả |
| KT10 | Phát lại phiếu bị dừng sớm ngay trước và sau lượt cuối được ghi nhận | Trạng thái chuyển từ pending sang cutoff, tránh tiết lộ kết quả trước thời điểm phát lại |
| KT11 | Kiểm tra phiếu K ở phiên bản 79, 80, 81 và phiên bản ngoài phạm vi | Giải thích khớp với bảng hạng ở từng phiên bản, phiên bản sai trả 404 |
| KT12 | Gửi đồng thời thao tác sửa và chốt từ v80 | Một yêu cầu thành công, một yêu cầu bị từ chối với 409. CSDL ở trạng thái chốt v80 hoặc đang thi v81 |

## Cách chứng minh kết quả bằng tay

Với K ở v80, bỏ lượt nhanh nhất 4,90 và chậm nhất 7,14. Tổng ba lượt còn lại là 5,03 + 6,20 + 6,81 = 18,04. Chia ba và làm tròn ra 6,01. F cũng có 6,01 nhưng lượt nhanh nhất là 5,71 nên K xếp trên. Đổi 6,81 thành 6,82 làm tổng thành 18,05, chia ba được 6,0166… làm tròn thành 6,02. Đây là phép kiểm tra ở hai phía biên của tìm kiếm nhị phân.

Dữ liệu đối chiếu là [bản trích cố định](../data/README.md). Kiểm thử phát hiện sai khác giữa thuật toán và các cột đáp án trong CSV. Nó không xác thực lại từng ô với website WCA mỗi lần chạy. Chưa đo tải hàng trăm kết nối hoặc độ trễ khi dùng qua Internet.
