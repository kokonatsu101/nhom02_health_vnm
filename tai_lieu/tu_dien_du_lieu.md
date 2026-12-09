# TỪ ĐIỂN DỮ LIỆU
Mô tả từng cột của bảng sạch, kèm ý nghĩa, đơn vị và miền giá trị. Bảng là dạng dài hợp nhất 2 nguồn: mỗi dòng thuộc đúng 1 nguồn, cột của nguồn kia để trống.
- **WHO**: Global Health Observatory, Việt Nam ('health_indicators_vnm.csv'), giữ 4 chỉ số
- **GBD**: IHME Global Burden of Disease 2023, Việt Nam, chuẩn hoá tuổi, loại chỉ số 'Rate'

## 1. Khóa và cột dùng chung
| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| 'nam' | số nguyên | Năm quan sát. Khoá ghép chung của hai nguồn | năm dương lịch | 2000 - 2023 (theo `moc_nam` trong `cau_hinh.yaml`)| 
| `gioi_tinh` | chuỗi | Giới tính của quan sát. Dòng GBD lấy từ `sex_name`; dòng WHO lấy từ `ten_chieu` khi chiều đó là giới tính. **Để trống** với chỉ số cấp quốc gia không chia theo giới (chi y tế) | không có | `nam`, `nu`, `chung`, hoặc trống |
| `co_dong_thoi` | logic | **Cột do khâu làm sạch tạo ra.** `True` nếu năm đó có số đo ở cả WHO và GBD; `False` nếu chỉ có ở một nguồn (dòng vẫn giữ) | không có | `True`, `False` |

## 2. Cột của nguồn GBD (dòng WHO để trống)
| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `nhom_benh` | chuỗi | Nhóm nguyên nhân bệnh (`cause_name`), đã chuẩn hoá | không có | `tat_ca`, `truyen_nhiem`, `khong_lay`, `chan_thuong` |
| `gia_tri_gbd` | số thực | Gánh nặng bệnh tật DALY (số năm sống mất đi do bệnh tật và tàn tật), **chuẩn hoá tuổi**, tỷ suất | DALY trên 100.000 dân | khoảng 2.437 – 49.318 (≥ 0) |
| `can_duoi_gbd` | số thực | Cận dưới khoảng bất định 95% của `gia_tri_gbd` | DALY trên 100.000 dân | ≥ 0, ≤ `gia_tri_gbd` |
| `can_tren_gbd` | số thực | Cận trên khoảng bất định 95% của `gia_tri_gbd` | DALY trên 100.000 dân | ≥ `gia_tri_gbd` |
| `ma_gioi_tinh` | số | Mã giới tính của IHME (`sex_id`) | mã | 1 = Male, 2 = Female, 3 = Both |
| `ma_nhom_benh` | số | Mã nhóm bệnh của IHME (`cause_id`) | mã | 294 = All causes, 295 = Communicable/maternal/neonatal/nutritional, 409 = Non-communicable, 687 = Injuries |
| `nhom_tuoi` | chuỗi | Nhóm tuổi (`age_name`), cố định sau khi lọc | không có | `Age-standardized` |
| `ma_nhom_tuoi` | số | Mã nhóm tuổi (`age_id`) | mã | 27 |
| `loai_chi_so` | chuỗi | Loại chỉ số (`metric_name`), cố định sau khi lọc | không có | `Rate` |
| `ma_loai_chi_so` | số | Mã loại chỉ số (`metric_id`) | mã | 3 |
 
Ghi chú: ba nhóm bệnh `truyen_nhiem`, `khong_lay`, `chan_thuong` **cộng lại bằng** `tat_ca`.
Khi cộng đóng góp theo nhóm bệnh không được cộng thêm dòng `tat_ca`.