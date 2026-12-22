# Hồ sơ dữ liệu Vietnam Championship 2025

Trích các trường số công khai từ [kết quả theo thí sinh](https://www.worldcubeassociation.org/competitions/VietnamChampionship2025/results/by_person), [thông tin giải](https://www.worldcubeassociation.org/competitions/VietnamChampionship2025), truy cập 22/12/2026. Tên và WCA ID được thay bằng mã thứ tự VNxxx. Phần mềm lưu tên hiển thị dạng “Thí sinh VN001” và tên giải “Giải vô địch Rubik Việt Nam 2025”. Đây là dữ liệu đã thay mã, vẫn có thể đối chiếu với kết quả công khai. Không có email, mật khẩu hay thông tin liên hệ của thí sinh trong tập dữ liệu.

## Định dạng tệp

Mỗi dòng trong vietnam_2025.csv là một thí sinh trong một vòng, được nhóm liên tiếp theo event và round. Mã vòng 1, 2, s, f tương ứng vòng 1, vòng 2, bán kết, chung kết. Các cột t1 đến t5 là kết quả từng lượt đã được WCA công bố, đơn vị 1/100 giây, -1 là DNF, -2 là DNS, trống là lượt không có. Dữ liệu công khai đã bao gồm điều chỉnh nếu có, không suy diễn mức phạt gốc.

Các cột rank, best_cs, average_cs chỉ làm đáp án đối chiếu. Lớp tính hạng nhận các lượt, không lấy hạng trong CSV làm đầu ra. Với Best of 3 chỉ kiểm tra best và hạng, không dùng cột trung bình phụ để xếp hạng. Mã A–P trong bản demo được gán theo thứ hạng gốc để tái hiện ví dụ, sau đó mọi thứ hạng được tính lại. Thứ tự nhập và mốc ghi vào SQLite không phải dòng thời gian thật của giải.

| Mã nội dung | Vòng | Phiếu | Lượt |
|---|---:|---:|---:|
| 333 | 4 | 363 | 1815 |
| 222 | 3 | 288 | 1440 |
| 333oh | 3 | 220 | 1085 |
| 444 | 2 | 166 | 776 |
| 555 | 2 | 126 | 588 |
| 666 | 1 | 63 | 173 |
| 777 | 1 | 55 | 129 |
| 333bf | 2 | 57 | 171 |
| 444bf | 1 | 17 | 51 |
| 555bf | 1 | 13 | 39 |
| clock | 1 | 67 | 317 |
| minx | 1 | 73 | 317 |
| pyram | 2 | 135 | 663 |
| skewb | 2 | 117 | 576 |
| sq1 | 1 | 47 | 226 |
| Tổng | 27 | 1807 | 8366 |

244 mã khác nhau trong các nội dung đã chọn. Bỏ Fewest Moves và Multi-Blind vì cách tính khác. Với 95 phiếu dừng trước số lượt đầy đủ, dùng số lượt thực sự có và xếp theo lượt tốt nhất sau nhóm có trung bình hợp lệ. Đây là cách tái hiện kho kết quả, chưa có cấu hình cutoff cho giải mới.

## Nguồn học và thư viện

- [WCA Regulations, Điều 9](https://www.worldcubeassociation.org/regulations/#9f8) cho thể thức và tiêu chí phụ. [Điều 2g3a](https://www.worldcubeassociation.org/regulations/#2g3a) về khả năng hạn chế xem. Chỉ mô hình hóa một tập luật.
- [WCA Live](https://github.com/thewca/wca-live) tham khảo chức năng nhập lượt, tính hạng và công bố. [WCIF](https://github.com/thewca/wcif) tham khảo cấu trúc giải, vòng và kết quả. Không sao chép hoặc chạy mã nguồn của các repo này. CSV trong dự án là định dạng nội bộ.
- Phần triển khai ở đây dùng FastAPI, Pydantic, Uvicorn, sqlite3, pytest, TestClient. Thuật toán Ao5, Mo3, Bo3, xếp hạng đồng hạng, tìm kiếm nhị phân và dựng lại phiên bản được triển khai trong các gói models và engine.
- Tham khảo cách [CampusFind](https://github.com/lpgiahuy/campus-find) tổ chức README, quy trình Git và kiểm thử. Không sử dụng mã nguồn hay dữ liệu của dự án đó.
- Khi nộp cần ghi đúng ngày truy cập, phạm vi tham khảo, phần tự phát triển, tài liệu tham khảo theo style TLTK. Không dùng logo WCA hay tuyên bố WCA chứng nhận hệ thống.
