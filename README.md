# CubeRank Live

[![Kiểm thử](https://github.com/ntphat170706/CubeRank/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ntphat170706/CubeRank/actions/workflows/ci.yml)

**IE221 · Kỹ thuật lập trình Python · UIT**

Chủ đề 2 · Xây dựng RESTful API quản lý giải Rubik và cập nhật bảng xếp hạng trực tiếp.

Một thí sinh đã thi bốn lượt. Lượt cuối phải nhanh đến mức nào để vượt người đứng thứ hai? CubeRank tính mốc đó, hiển thị kết quả ngay sau khi ban tổ chức ghi điểm và giải thích cách phân hạng khi hai người có cùng trung bình.

![Bảng hạng trước lượt thi quyết định](docs/desktop.png)

## 1. Phạm vi và công nghệ

| Thành phần | Nội dung |
|---|---|
| Backend | Python 3.13, FastAPI, Pydantic, SQLite 9 bảng |
| API | [26 thao tác trên 25 mẫu URL](docs/api.md), gồm một luồng SSE · [OpenAPI](docs/openapi.json) |
| Thể thức | Trung bình loại hai biên của 5 lượt (Ao5), trung bình 3 lượt (Mo3), tốt nhất 3 lượt (Bo3) |
| Dữ liệu | [Vietnam Championship 2025](data/README.md), 244 mã thí sinh, 15 nội dung, 27 vòng, 1.807 phiếu và 8.366 lượt |
| Trình duyệt | HTML, CSS, JavaScript và EventSource. Có tìm kiếm, xem lại từng phiên bản, nhập và sửa điểm |
| Kiểm thử | [pytest, Chrome, Postman và Newman](docs/kiem-thu.md) |

Ban tổ chức tạo giải, duyệt đăng ký, mở vòng, nhập hoặc sửa điểm, giải quyết tra soát và chốt vòng. Thí sinh đăng ký, rút đơn, xem phiếu cá nhân và yêu cầu kiểm tra điểm. Khách theo dõi các vòng công khai. Phần quản lý giải và đăng ký thao tác qua Swagger hoặc Postman.

## 2. Cài đặt và chạy

Cần Git và Python 3.13. Chạy trong PowerShell trên Windows.

```powershell
git clone https://github.com/ntphat170706/CubeRank.git
cd CubeRank
.\run.ps1
```

Script tạo môi trường ảo và cài thư viện lần đầu. Nếu PowerShell chặn script, có thể chạy trực tiếp các lệnh bên dưới. Trên macOS hoặc Linux thay `.venv\Scripts\python.exe` bằng `.venv/bin/python` và dùng `python3.13` để tạo môi trường.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8221
```

Mở [bảng hạng](http://127.0.0.1:8221/) hoặc [Swagger](http://127.0.0.1:8221/docs). Dùng Ctrl+C để dừng. Lần sau chạy lại `.\run.ps1`. SQLite giữ kết quả ở `runtime/cuberank.db`.

## 3. Tài khoản thực hành

Khi máy chủ chạy lần đầu, tài khoản ban tổ chức được sinh riêng cho máy này. Để tạo thêm một thí sinh mẫu, mở terminal khác trong thư mục CubeRank và chạy

```powershell
.\.venv\Scripts\python.exe -m tools.tao_tai_khoan_mau
```

| Vai trò | Thông tin đăng nhập |
|---|---|
| Ban tổ chức | `runtime/cuberank.admin.txt` |
| Thí sinh | `runtime/cuberank.thisinh.txt` hoặc tự đăng ký qua `POST /api/auth/register` |
| Khách | Mở bảng hạng trực tiếp |

Mỗi tệp chứa tên đăng nhập ở dòng đầu và mật khẩu ở dòng hai. Tài khoản mới dùng cho giải nội bộ. Các thí sinh đã thay mã trong kho dữ liệu và bản phát lại không có mật khẩu. Trên Swagger, gọi `POST /api/auth/login`, sao chép giá trị `access_token` vào **Authorize**. Phiên có hiệu lực 8 giờ. Giữ thư mục runtime trên máy cá nhân.

## 4. Demo trong hai phút

1. Mở hai cửa sổ cùng xem một vòng. Đăng nhập BTC ở cửa sổ thứ nhất. Chọn **Tạo bản demo** nếu muốn bắt đầu lại, rồi sao chép URL của vòng đó sang cửa sổ thứ hai.
2. Ở phiên bản 79, K có 4 lượt. Nhập lượt 5 của K là **6,81** giây. Bảng bên khán giả tự cập nhật.
3. Nhấn tên **Thí sinh K** để xem lượt được tính, phép chia và tiêu chí phụ. K và F cùng đạt 6,01 giây. Lượt tốt nhất của K là 4,90 so với 5,71 của F.
4. Chọn sửa lượt 5 của K thành **6,85** kèm lý do. K xuống hạng 3. Kéo thanh thời gian về v80 để xem lại kết quả cũ, rồi chọn **Mới nhất**.
5. **Chốt vòng** khóa ghi. Tạo bản demo khác để tiếp tục thử nghiệm. Chọn VN 2025 để xem dữ liệu gốc ở chế độ chỉ đọc.

![Giải thích thành tích và tiêu chí phụ](docs/explanation.png)

Với [Postman Collection](docs/CubeRank.postman_collection.json), đặt biến `adminPassword` cục bộ và chạy tuần tự. Kịch bản tạo một giải mới, thử đăng ký, duyệt đơn, quản lý phiếu, tra soát, chốt vòng và đăng xuất. Mỗi lần chạy thủ công tạo bản ghi mới trên server đã chọn.

## 5. Đọc và phát triển mã nguồn

| Thư mục | Trách nhiệm |
|---|---|
| [app/models](app/models) | Phiếu, lượt, thể thức, vòng thi và điều kiện tra soát |
| [app/engine](app/engine) | Xếp hạng, tìm mốc vượt, giải thích kết quả |
| [app/controllers](app/controllers) | HTTP, phân quyền qua dependency, truyền sự kiện SSE |
| [app/services](app/services) | Điều phối ca sử dụng |
| [app/repositories](app/repositories) | Truy vấn SQLite và ghi nhận phiên bản |
| [web](web) | Giao diện theo dõi và ghi điểm |
| [tests](tests) | Ca kiểm thử độc lập, API, CSDL và Chrome |

Xem [sơ đồ lớp, ERD, MVC và trình tự](docs/thiet-ke.md), [đối chiếu IE221](docs/doi-chieu-ie221.md) và [nguồn dữ liệu, phạm vi tham khảo](data/README.md). Nhánh `main` dành cho bản trình diễn. Tạo nhánh tính năng từ `develop`, kiểm tra thay đổi rồi mở pull request về `develop`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check app tests tools
.\.venv\Scripts\python.exe -m tools.export_api
```

[GitHub Actions](.github/workflows/ci.yml) kiểm tra định dạng, chạy pytest và chạy Newman trên CSDL tạm. Kiểm thử Chrome chạy riêng theo [hướng dẫn](docs/kiem-thu.md).

## 6. Khi gặp lỗi

- **Cổng 8221 đang dùng** · Kiểm tra xem ứng dụng đã chạy chưa. Nếu đổi cổng, sửa cả biến `baseUrl` của Postman.
- **Swagger trắng** · Giao diện Swagger dùng tài nguyên CDN. Có thể nhập tệp OpenAPI vào Postman khi mạng hạn chế.
- **Lỗi 409 khi ghi điểm** · Chọn **Mới nhất** và kiểm tra lại phiên bản, số lượt, trạng thái vòng hoặc yêu cầu tra soát đang mở.
- **Không thấy điểm của người khác** · Vòng chỉ công bố khi chốt cho phép thí sinh đăng nhập xem phiếu của mình qua `/api/rounds/{rid}/my-card`.

## 7. Giới hạn

Ứng dụng học tập chạy cục bộ, mô phỏng một phần quy định WCA. Lượt nhập mới có thời gian sau phạt dưới 10 phút, hỗ trợ một mức cộng 2 giây, DNF và DNS. BTC chọn danh sách từng vòng. Phân tích lượt cuối áp dụng cho Ao5. Kho WCA dùng thứ tự nhập mô phỏng. Không kết nối đồng hồ, không đồng bộ giải trực tuyến và không dùng để chứng nhận kết quả chính thức.
