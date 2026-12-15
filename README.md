## Quyết định làm sạch
 
Bước làm sạch (`lam_sach`) chạy trên bảng thô 51.431 dòng (GBD 17.544, WHO 33.887) và trả về bảng sạch 50.804 dòng. Chỉ 627 dòng trùng bị loại; mọi quyết định dưới đây dựa trên khảo sát trong `notebooks/1.0-khao-sat-ban-dau.ipynb`.
 
| Vấn đề | Bằng chứng trong dữ liệu | Cách xử lý | Lý do |
|---|---|---|---|
| Bản ghi trùng | 627 dòng WHO trùng hoàn toàn (1,85% WHO); GBD không có | Loại bản sao, giữ bản đầu. So sánh sau khi cắt khoảng trắng, chuẩn hoá danh mục và bỏ phân biệt hoa/thường ở các cột khai báo trong `cot_so_sanh_khong_phan_biet_hoa_thuong` | Bản sao không thêm thông tin; giữ lại sẽ đếm một quan sát nhiều lần |
| Ký hiệu thiếu và khoảng trắng thừa | Value có `. . .`, `—`; ô rỗng | Cắt khoảng trắng; đổi các ký hiệu trong `gia_tri_thieu` thành giá trị thiếu | Một cách biểu diễn thiếu thống nhất cho mọi nguồn |
| Numeric WHO trống nhưng Value có số | 2.762 ô `gia_tri_so_who` trống (8,15%) | Đọc số đứng trước dấu `[` trong Value, ví dụ `72.9 [69.9-75.9]` → 72,9 | Khôi phục từ chính bản ghi nguồn, không tạo số ước tính |
| Value dạng chữ | Ví dụ `Yes`, `No`, `10 to 50` | Giữ Value, để `gia_tri_so_who` thiếu, không xoá hàng | Là thông tin hợp lệ nhưng không phải một con số |
| Thiếu cận bất định | `can_duoi_who`, `can_tren_who` thiếu 16.718 ô mỗi cột (49,33%) | Giữ thiếu | Nhiều chỉ số không công bố khoảng bất định; thiếu cận không làm mất giá trị chính |
| Năm hoặc số đo không đọc được, sai miền | 0 ô ở lần chạy hiện tại | Để thiếu; giữ giá trị gốc trong `nam_goc_nguon` và các cột `*_goc`. GBD âm và chỉ số giá ≤ 0 tính là sai kiểu | Không tự đoán năm hay số đo |
| Nhãn danh mục khác nhau giữa hai nguồn | 56.699 ô được chuẩn hoá | `Male`/`SEX_MLE` → `nam`, `Female`/`SEX_FMLE` → `nu`, `Both`/`SEX_BTSX` → `chung`; 4 nhóm bệnh → `tat_ca`, `truyen_nhiem`, `khong_lay`, `chan_thuong`. Giới tính WHO điền từ `ma_chieu` khi `loai_chieu = SEX` | Để ghép GBD và WHO theo cùng khoá năm – giới |
| Dữ liệu ngoài phạm vi câu hỏi | GBD có 22 nhóm tuổi, Number và Rate, 1990–2023; WHO có 631 chỉ số, 1961–2030 | Giữ nguyên trong bảng sạch; bước phân tích mới chọn 2000–2023, DALY Age-standardized Rate và 4 chỉ số WHO | Tách làm sạch khỏi chọn phạm vi; ngoài phạm vi không có nghĩa là dữ liệu lỗi |
| Điền giá trị thiếu | 4 chỉ số WHO dùng cho phân tích đủ 24/24 năm | Không điền mean, median, 0, không nội suy; không dropna toàn bảng | Điền số sẽ làm sai thay đổi theo năm và ngưỡng phân vị 25% |
 
Bốn thống kê làm sạch của lần chạy hiện tại:
 
| Thống kê | Giá trị | Đơn vị |
|---|---|---|
| `gia_tri_thieu` | 27.807 | Ô |
| `ban_ghi_trung` | 627 | Dòng |
| `kieu_sai` | 0 | Ô |
| `danh_muc_chuan_hoa` | 56.699 | Ô |
 
Bốn số này khác đơn vị và có thể chồng lặp, nên không cộng thành một tổng lỗi.