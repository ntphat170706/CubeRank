# Thiết kế CubeRank Live

## Ca sử dụng chính

Khách xem bảng công khai và phát lại. Thí sinh đăng ký tài khoản, nộp hoặc rút đăng ký trước khi bắt đầu, theo dõi kết quả và gửi yêu cầu kiểm tra phiếu của mình trong vòng đang mở. BTC tạo giải, chọn nội dung, tạo vòng, duyệt đăng ký, mở vòng với danh sách đã duyệt, nhập hoặc sửa lượt, trả lời yêu cầu và chốt vòng.

Mỗi vòng đi từ draft đến live rồi final. Không chỉnh sửa kho WCA. Có thể tạo nhiều bản demo, mỗi bản có giải và vòng độc lập. Hệ thống luôn gắn thể thức với mã nội dung trong EVENTS.

## Sơ đồ chức năng

Sơ đồ nhóm theo công việc của người dùng. Một chức năng có thể cần nhiều API. Danh sách dưới đây gồm 6 nhóm chức năng và 26 thao tác trên 25 mẫu URL, trong đó có một kênh SSE.

```mermaid
flowchart TB
    A[CubeRank Live] --> B[Tài khoản]
    A --> C[Giải đấu]
    A --> D[Đăng ký dự thi]
    A --> E[Ghi nhận điểm]
    A --> F[Theo dõi kết quả]
    A --> G[Tra soát]
    B --> B1[Đăng ký, đăng nhập, đăng xuất]
    C --> C1[Danh mục, tạo giải, thêm nội dung và vòng, mở vòng, tạo bản mẫu]
    D --> D1[Nộp, xem, duyệt và rút đơn]
    E --> E1[Ghi, sửa, xem lịch sử và chốt vòng]
    F --> F1[Bảng hạng, giải thích, so sánh, mốc vượt và cập nhật trực tiếp]
    G --> G1[Phiếu cá nhân, gửi yêu cầu, xem và trả lời]
```

Tài khoản xác định quyền trong từng yêu cầu. Ban tổ chức tạo giải và chọn cách công bố cho mỗi vòng. Thí sinh nộp đơn, ban tổ chức duyệt và chọn danh sách mở vòng. Người nhập điểm phải gửi phiên bản đang xem. Khán giả theo dõi vòng công khai và so sánh các lần thay đổi. Thí sinh có thể xem phiếu của riêng mình qua GET /api/rounds/{rid}/my-card, ngay cả khi bảng xếp hạng chưa được công bố. API lấy người dùng từ phiên đăng nhập và chỉ trả mã phiếu, tên, thời gian cùng mức phạt.

Chức năng nên chọn để minh họa là tìm mốc vượt đối thủ. Nó dùng lại cả quy tắc tính điểm và tiêu chí phụ khi bằng điểm, có thể kiểm chứng bằng hai kết quả liền kề 6,81 và 6,82 giây.

## Sơ đồ lớp nghiệp vụ tính hạng

```mermaid
classDiagram
direction TB
class LuotThi {
    +int thoi_gian_goc
    +int muc_phat
    +int thoi_gian_sau_phat
    +__post_init__()
}
class PhieuThi {
    +int ma_phieu
    +str ten_thi_sinh
    +tuple cac_luot
    +bool dung_som
    +xac_dinh_luot(so_luot, sua_luot) int
}
class KetQua {
    +PhieuThi phieu
    +int nhanh_nhat
    +int thanh_tich
    +str trang_thai
    +int thu_hang
    +tuple luot_duoc_tinh
}
class TheThuc {
    <<abstract>>
    +int so_luot
    +tinh_thanh_tich(hop_le) tuple*
    +cham_phieu(phieu) KetQua
}
class VongThi {
    +str trang_thai
    +int phien_ban
    +bool cong_khai
    +bool luu_tru
    +tu_ban_ghi(row) VongThi$
    +duoc_xem(la_btc) bool
    +kiem_tra_mo(ds, da_duyet)
    +kiem_tra_ghi(phien_ban)
    +kiem_tra_chot(ds_phieu, so_luot, con_tra_soat)
}
class YeuCauTraSoat {
    +int ma_chu_phieu
    +str trang_thai_vong
    +kiem_tra_gui(ma_nguoi_gui)
}
class BoXepHang {
    +TheThuc the_thuc
    +khoa_xep_hang(ket_qua) tuple$
    +xep_hang(ds_phieu) list
}
class TrungBinhLoaiBien5 {
    +int so_luot = 5
    +tinh_thanh_tich(hop_le) tuple
}
class PhanTichLuotCuoi {
    +TrungBinhLoaiBien5 the_thuc
    +tim_moc_vuot(phieu, doi_thu) dict
}
class TrungBinh3 {
    +int so_luot = 3
    +tinh_thanh_tich(hop_le) tuple
}
class TotNhat3 {
    +int so_luot = 3
    +tinh_thanh_tich(hop_le) tuple
}
PhieuThi "1" *-- "0..5" LuotThi : cac_luot
KetQua --> "1" PhieuThi : phieu
TheThuc <|-- TrungBinhLoaiBien5
TheThuc <|-- TrungBinh3
TheThuc <|-- TotNhat3
TheThuc ..> PhieuThi : cham_phieu
TheThuc ..> KetQua : cham_phieu
BoXepHang --> TheThuc : the_thuc
BoXepHang ..> KetQua : xep_hang
PhanTichLuotCuoi --> TrungBinhLoaiBien5 : the_thuc
PhanTichLuotCuoi ..> BoXepHang : khoa_xep_hang
VongThi ..> PhieuThi : kiem_tra_chot
```

LuotThi, PhieuThi và KetQua bất biến. Các trường nhanh_nhat, thanh_tich, thu_hang có thể chưa có giá trị. TheThuc gom các bước dùng chung gồm kiểm tra số lượt, lọc kết quả hợp lệ, tính lượt tốt nhất và giữ số thứ tự lượt được tính. tinh_thanh_tich là phương thức trừu tượng. Ví dụ, TrungBinh3 cần đủ ba lượt hợp lệ, TrungBinhLoaiBien5 cho phép một DNF. BoXepHang gọi cùng giao diện chấm phiếu cho cả ba thể thức. PhanTichLuotCuoi dùng lại khóa so sánh của BoXepHang. API giải thích đọc chính các lượt được chọn trong KetQua và có thể xem lại theo phiên bản.

### Các lớp nhận dữ liệu ở tầng API

```mermaid
classDiagram
class DuLieuDauVao {
    +model_config
}
class DangNhap {
    +str username
    +str password
}
class DangKyTaiKhoan {
    +str name
}
class TaoGiaiDau {
    +str name
}
class ThemNoiDungThi {
    +str code
}
class TaoVongThi {
    +str name
    +str visibility
}
class DuyetDangKy {
    +bool approved
}
class DanhSachDuThi {
    +list registration_ids
}
class PhienBan {
    +int version
}
class GhiLuotThi {
    +str status
    +int raw_cs
    +int penalty_cs
    +kiem_tra_luot_thi()
}
class SuaLuotThi {
    +str reason
}
class NoiDungTraSoat {
    +str message
}
DuLieuDauVao <|-- DangNhap
DangNhap <|-- DangKyTaiKhoan
DuLieuDauVao <|-- TaoGiaiDau
DuLieuDauVao <|-- ThemNoiDungThi
DuLieuDauVao <|-- TaoVongThi
DuLieuDauVao <|-- DuyetDangKy
DuLieuDauVao <|-- DanhSachDuThi
DuLieuDauVao <|-- PhienBan
PhienBan <|-- GhiLuotThi
GhiLuotThi <|-- SuaLuotThi
DuLieuDauVao <|-- NoiDungTraSoat
```

Các lớp Pydantic có nhiệm vụ kiểm tra kiểu, miền giá trị và quan hệ giữa các trường. DangKyTaiKhoan ở đây là mẫu đăng ký tài khoản. Bảng registrations lưu đăng ký dự thi của một tài khoản cho một nội dung.

## ERD của 9 bảng SQLite

```mermaid
erDiagram
    accounts ||--o{ sessions : login
    accounts ||--o{ registrations : submits
    competitions ||--o{ events : includes
    events ||--o{ rounds : organizes
    events ||--o{ registrations : receives
    registrations ||--o{ cards : qualifies
    rounds ||--o{ cards : scores
    rounds ||--o{ revisions : versions
    cards ||--o{ revisions : saves
    cards ||--o{ appeals : receives
    accounts o|--o{ revisions : records
    accounts o|--o{ appeals : reviews
    accounts {
        int id PK
        text username UK
        text name
        text password_hash
        text role
    }
    sessions {
        text digest PK
        int user_id FK
        int expires
    }
    competitions {
        int id PK
        text name
        text source
    }
    events {
        int id PK
        int competition_id FK
        text code
    }
    rounds {
        int id PK
        int event_id FK
        text name
        text state
        text visibility
        int version
    }
    registrations {
        int id PK
        int event_id FK
        int user_id FK
        int approved
    }
    cards {
        int id PK
        int round_id FK
        int registration_id FK
        int event_id FK
        int cutoff
    }
    revisions {
        int round_id PK,FK
        int version PK
        int card_id FK
        int attempt_no
        int raw_cs
        int penalty_cs
        int actor FK
        text reason
        text recorded_at
    }
    appeals {
        int id PK
        int card_id FK
        text message
        text response
        int reviewer FK
        text created_at
    }
```

Khóa ngoại ghép của cards bảo đảm phiếu, vòng thi và đăng ký cùng nội dung. Cặp round_id và version là khóa chính của revisions. Khi sửa, thêm dòng mới với cùng card_id và attempt_no. Truy vấn đến phiên bản v rồi lấy bản ghi cuối cùng mỗi lượt. Bảng xếp hạng được tính lại, tránh lưu hai nguồn điểm có thể lệch nhau. Chức năng phát lại tái dựng các lượt, không tái dựng lịch sử đăng nhập hoặc trạng thái chốt vòng.

## Kiến trúc theo trách nhiệm MVC

```mermaid
flowchart LR
    client[Swagger · Postman · Trình duyệt] --> routes[controllers]
    routes --> access[access.py và schemas.py]
    routes --> service[services]
    service --> model[models và engine]
    service --> storage[repositories, db.py và SQLite]
    service --> routes
    routes --> view[JSON và web/app.js]
    view --> client
```

Model bao gồm đối tượng nghiệp vụ và lưu trữ. Controller gồm các hàm route của FastAPI. View bao gồm biểu diễn JSON và bảng điểm HTML. Service xử lý các ca sử dụng quan trọng. Controller và service không thực thi SQL trực tiếp. Các truy vấn nằm ở repositories, db.py và quy trình nạp dữ liệu seed.py.

## Trình tự cập nhật trực tiếp

```mermaid
sequenceDiagram
    actor Admin as Ban tổ chức
    participant API as controllers/ket_qua.py
    participant Service as services/ket_qua.py
    participant DB as SQLite
    participant SSE as Kênh SSE
    actor Fan as Khán giả
    Fan->>SSE: GET stream
    Admin->>API: POST lượt mới hoặc PUT sửa lượt, version
    API->>DB: BEGIN IMMEDIATE
    API->>Service: Kiểm tra quyền, phiên bản, phiếu và số lượt
    alt Sai trạng thái hoặc phiên bản cũ
        Service-->>DB: Rollback qua dependency
        API-->>Admin: HTTP 409
    else Hợp lệ
        Service->>DB: INSERT revision và UPDATE version
        API->>DB: Commit khi kết thúc dependency
        API-->>Admin: HTTP 201 hoặc 200
        SSE->>DB: Đọc trạng thái đã commit
        SSE-->>Fan: version và state
        Fan->>API: GET rankings
        API->>Service: Dựng lại phiếu và tính hạng
        Service-->>Fan: Bảng hạng dạng JSON qua API
    end
```

Server kiểm tra phiên bản mỗi 0,6 giây cho từng kết nối SSE. Khi có thay đổi, client lấy bảng mới. Nếu nhiều lần ghi nối tiếp, thông báo có thể gộp đến phiên bản mới nhất. Mọi phiên bản điểm vẫn có trong CSDL. Kênh công khai không mang token. Vòng after chưa kết thúc chặn xem hạng, so sánh, phân tích và SSE công khai.

## Thuật toán cần bảo vệ

1. Dùng số nguyên phần trăm giây để tránh so sánh số thực. Với ba số nguyên dương, lấy (tổng + 1) chia nguyên 3 là làm tròn đúng vì phần dư chỉ có 0, 1 hoặc 2.
2. Ao5 lấy ba phần tử ở vị trí 1, 2, 3 của dãy thời gian hợp lệ đã tăng dần, chỉ khi có ít nhất bốn lượt hợp lệ trong năm lượt. DNF và DNS được lưu riêng. Toàn DNS không nhận hạng.
3. Với N phiếu, sắp theo cặp thành tích và best có độ phức tạp O(N log N). Đồng hạng dùng thứ tự 1, 1, 3. Phiếu chưa đủ lượt đứng ngoài bảng hạng. Quá trình dựng phiếu còn phải đọc V lần nhập hoặc chỉnh sửa, chi phí tuyến tính theo V.
4. Sau bốn lượt, thời gian lượt cuối càng lớn thì Ao5 và best không thể tốt lên. Vì vậy có thể tìm kiếm nhị phân trên 1 đến 59999 để tìm giá trị lớn nhất còn thắng đối thủ, tối đa 16 bước. Trường hợp DNF tính riêng. Với K, 681 cho cặp (601,490), tốt hơn F có (601,571). Giá trị 682 cho (602,490) nên không vượt F.
5. Khi sửa điểm, cả hai người cùng nhìn v79 chỉ một người ghi được v80. Người còn lại nhận 409 và phải xem lại bảng. Nếu chỉ kiểm tra phiên bản bên ngoài giao dịch, hai yêu cầu có thể đọc cùng giá trị cũ.
