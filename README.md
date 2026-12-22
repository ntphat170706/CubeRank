# CubeRank Live

[![Kiểm thử](https://github.com/ntphat170706/CubeRank/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ntphat170706/CubeRank/actions/workflows/ci.yml)

Đồ án IE221 - Kỹ thuật lập trình Python, UIT.

CubeRank Live là RESTful API quản lý thi đấu Rubik. Ban tổ chức duyệt đăng ký, nhập điểm và xử lý tra soát. Thí sinh xem phiếu của mình. Khán giả theo dõi bảng xếp hạng trực tiếp và có thể xem lại từng lần sửa điểm.

![Bảng xếp hạng khi K còn một lượt thi](docs/desktop.png)

## Chạy trên Windows

Cần Git và Python 3.13. Mở PowerShell và chạy

```powershell
git clone https://github.com/ntphat170706/CubeRank.git
cd CubeRank
.\run.ps1
```

Mở [bảng xếp hạng](http://127.0.0.1:8221/) để xem và nhập điểm. Dùng [Swagger UI](http://127.0.0.1:8221/docs) để tạo giải, đăng ký dự thi và thử các API khác.

Lần chạy đầu tạo tài khoản ban tổ chức trong `runtime/cuberank.admin.txt`. Dòng đầu là tên đăng nhập, dòng tiếp theo là mật khẩu. Thí sinh có thể đăng ký qua `POST /api/auth/register`. Khách xem bảng công khai không cần đăng nhập.

## Thử lượt thi cuối

Chạy `.\run.ps1 -Demo` để mở [bản minh họa](http://127.0.0.1:8222/) với hai tài khoản mẫu in trong PowerShell. Dữ liệu ở cổng 8222 được tạo lại mỗi lần chạy và tách riêng với giải ở cổng 8221.

1. Mở bảng hạng ở hai cửa sổ. Đăng nhập ban tổ chức ở cửa sổ thứ nhất và giữ cửa sổ thứ hai cho khán giả.
2. Nhập lượt thứ năm của K là **6,81 giây**. K và F cùng đạt trung bình 6,01 giây. Nhấn vào tên K để xem vì sao K đứng trên F.
3. Sửa lượt vừa nhập thành **6,85 giây** và ghi lý do. Quan sát bảng bên khán giả rồi xem lại phiên bản 80 để đối chiếu.

## Tài liệu

- [Thiết kế](docs/thiet-ke.md) gồm các lớp Python tính điểm, luồng cập nhật qua SSE và 9 bảng SQLite.
- [Danh sách API](docs/api.md) và [Postman Collection](docs/CubeRank.postman_collection.json) dùng để thử các chức năng của FastAPI.
- [Dữ liệu](data/README.md) gồm 8.366 lượt từ Vietnam Championship 2025. Thứ tự nhập điểm được mô phỏng.
- [Kiểm thử](docs/kiem-thu.md) hướng dẫn chạy pytest, Newman và kiểm tra trên Chrome.

Phạm vi áp dụng [quy định WCA](https://www.worldcubeassociation.org/regulations/#9f) gồm Average of 5, Mean of 3 và Best of 3. Chương trình chạy độc lập với hệ thống của WCA.
