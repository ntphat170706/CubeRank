# Thiết kế CubeRank Live

## Ca sử dụng chính

Khách xem bảng công khai và phát lại. Thí sinh đăng ký tài khoản, nộp hoặc rút đăng ký trước khi bắt đầu, theo dõi kết quả và gửi yêu cầu kiểm tra phiếu của mình trong vòng đang mở. BTC tạo giải, chọn nội dung, tạo vòng, duyệt đăng ký, mở vòng với danh sách đã duyệt, nhập hoặc sửa lượt, trả lời yêu cầu và chốt vòng.

Mỗi vòng đi từ draft đến live rồi final. Không chỉnh sửa kho WCA. Có thể tạo nhiều bản demo, mỗi bản có giải và vòng độc lập. Hệ thống luôn gắn thể thức với mã nội dung trong EVENTS.

## Sơ đồ lớp nghiệp vụ tính hạng

```mermaid
classDiagram
direction TB
class Attempt {
    +int raw_cs
    +int penalty_cs
    +int value
    +__post_init__()
}
class Card {
    +int id
    +str name
    +tuple attempts
    +bool cutoff
}
class Result {
    +Card card
    +int best
    +int score
    +str status
    +int rank
}
class Format {
    <<abstract>>
    +int size
    +calculate(valid) int*
    +evaluate(card) Result
    +key(result) tuple
    +rank(cards) list
}
class AverageOf5 {
    +int size = 5
    +calculate(valid) int
    +chase(card, rival) dict
}
class MeanOf3 {
    +int size = 3
    +calculate(valid) int
}
class BestOf3 {
    +int size = 3
    +calculate(valid) int
}
Card "1" *-- "0..5" Attempt : attempts
Result --> "1" Card : card
Format <|-- AverageOf5
Format <|-- MeanOf3
Format <|-- BestOf3
Format ..> Card : evaluate
Format ..> Result : rank
AverageOf5 ..> Result : chase
```

Attempt, Card và Result bất biến. Các trường best, score, rank có thể chưa có giá trị. Format gom các bước dùng chung gồm kiểm tra số lượt, lọc kết quả hợp lệ, tính lượt tốt nhất và xếp hạng. calculate là phương thức trừu tượng. Ví dụ, MeanOf3 cần đủ ba lượt hợp lệ, AverageOf5 cho phép một DNF. Cách này tương ứng với đa hình trong BTTH4.

### Các lớp nhận dữ liệu ở tầng API

```mermaid
classDiagram
class Input {
    +model_config
}
class Login {
    +str username
    +str password
}
class Registration {
    +str name
}
class Competition {
    +str name
}
class Event {
    +str code
}
class RoundSetup {
    +str name
    +str visibility
}
class Approval {
    +bool approved
}
class Lineup {
    +list registration_ids
}
class Version {
    +int version
}
class Solve {
    +str status
    +int raw_cs
    +int penalty_cs
    +validate_attempt()
}
class Correction {
    +str reason
}
class Message {
    +str message
}
Input <|-- Login
Login <|-- Registration
Input <|-- Competition
Input <|-- Event
Input <|-- RoundSetup
Input <|-- Approval
Input <|-- Lineup
Input <|-- Version
Version <|-- Solve
Solve <|-- Correction
Input <|-- Message
```

Các lớp Pydantic có nhiệm vụ kiểm tra kiểu, miền giá trị và quan hệ giữa các trường. Registration ở đây là mẫu đăng ký tài khoản. Bảng registrations lưu đăng ký dự thi của một tài khoản cho một nội dung.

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
    client[Swagger · Postman · Trình duyệt] --> routes[catalog.py và live.py]
    routes --> access[access.py và schemas.py]
    routes --> service[service.py]
    service --> model[scoring.py]
    service --> storage[db.py và SQLite]
    routes --> storage
    service --> routes
    routes --> view[JSON và web/app.js]
    view --> client
```

Model bao gồm đối tượng nghiệp vụ và lưu trữ. Controller gồm các hàm route của FastAPI. View bao gồm biểu diễn JSON và bảng điểm HTML. Service xử lý các ca sử dụng quan trọng. CRUD đơn giản trong catalog.py gọi SQL trực tiếp. Đây là cấu trúc MVC điều chỉnh cho API, không thêm các lớp Controller rỗng chỉ để đặt tên.

## Trình tự cập nhật trực tiếp

```mermaid
sequenceDiagram
    actor Admin as Ban tổ chức
    participant API as live.py
    participant Service as service.py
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
