# TỪ ĐIỂN DỮ LIỆU
Mô tả từng cột của bảng sạch, kèm ý nghĩa, đơn vị và miền giá trị. Bảng là dạng dài hợp nhất 2 nguồn: mỗi dòng thuộc đúng 1 nguồn, cột của nguồn kia để trống.
- **WHO**: Global Health Observatory, Việt Nam ('health_indicators_vnm.csv'), giữ 4 chỉ số
- **GBD**: IHME Global Burden of Disease 2023, Việt Nam, chuẩn hoá tuổi, loại chỉ số 'Rate'

## 1. Khóa và cột dùng chung
| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| 'nam' | số nguyên | Năm quan sát. Khoá ghép chung của hai nguồn | năm dương lịch | 2000 - 2023 (theo `moc_nam` trong `cau_hinh.yaml`)| 
| `gioi_tinh` | chuỗi | Giới tính của quan sát. Dòng GBD lấy từ `sex_name`; dòng WHO lấy từ `ten_chieu` khi chiều đó là giới tính. **Để trống** với chỉ số cấp quốc gia không chia theo giới (chi y tế) | không có | `nam`, `nu`, `chung`, hoặc trống |
| `nam_co_o_moi_nguon` | logic | **Cột do khâu làm sạch tạo ra.** `True` nếu năm đó có số đo ở cả WHO và GBD; `False` nếu chỉ có ở một nguồn (dòng vẫn giữ) | không có | `True`, `False` |

## 2. Cột của nguồn GBD (dòng WHO để trống)
| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `nhom_benh` | chuỗi | Nhóm nguyên nhân bệnh (`cause_name`), đã chuẩn hoá | không có | `tat_ca`, `truyen_nhiem`, `khong_lay`, `chan_thuong` |
| `gia_tri_gbd` | số thực | Gánh nặng bệnh tật DALY (số năm sống mất đi do bệnh tật và tàn tật), **chuẩn hoá tuổi**, tỷ suất | DALY trên 100.000 dân | khoảng 2.437 – 49.318 (≥ 0) |
| `can_duoi_gbd` | số thực | Cận dưới khoảng bất định 95% của `gia_tri_gbd` | DALY trên 100.000 dân | ≥ 0, ≤ `gia_tri_gbd` |
| `can_tren_gbd` | số thực | Cận trên khoảng bất định 95% của `gia_tri_gbd` | DALY trên 100.000 dân | ≥ `gia_tri_gbd` |
| `ma_gioi_tinh` | số | Mã giới tính của IHME (`sex_id`) | mã | 1 = Male, 2 = Female, 3 = Both |
| `ma_nhom_benh` | số | Mã nhóm bệnh của IHME (`cause_id`) | mã | 294 = All causes, 295 = Communicable/maternal/neonatal/nutritional, 409 = Non-communicable diseases, 687 = Injuries |
| `nhom_tuoi` | chuỗi | Nhóm tuổi (`age_name`), cố định sau khi lọc | không có | `Age-standardized` |
| `ma_nhom_tuoi` | số | Mã nhóm tuổi (`age_id`) | mã | 27 |
| `loai_chi_so` | chuỗi | Loại chỉ số (`metric_name`), cố định sau khi lọc | không có | `Rate` |
| `ma_loai_chi_so` | số | Mã loại chỉ số (`metric_id`) | mã | 3 |
 
Ghi chú: ba nhóm bệnh `truyen_nhiem`, `khong_lay`, `chan_thuong` **cộng lại bằng** `tat_ca`.
Khi cộng đóng góp theo nhóm bệnh không được cộng thêm dòng `tat_ca`.

## 3. Cột của nguồn WHO (dòng GBD để trống)
 
| Cột | Kiểu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `ma_chi_so_who` | chuỗi | Mã chỉ số WHO (`GHO (CODE)`) | mã | `WHOSIS_000001` (tuổi thọ lúc sinh), `GHED_GGHE-D_pc_US_SHA2011` (chi y tế công bình quân đầu người), `WHOSIS_000002` (tuổi thọ khoẻ mạnh, tuỳ chọn), `GHED_CHE_pc_US_SHA2011` (tổng chi y tế bình quân đầu người, tuỳ chọn) |
| `ten_chi_so_who` | chuỗi | Tên đầy đủ của chỉ số | không có | tên tiếng Anh của 4 mã trên |
| `duong_dan_chi_so` | chuỗi | Đường dẫn trang mô tả chỉ số trên WHO | URL | địa chỉ `https://www.who.int/...` |
| `gia_tri_so_who` | số thực | Giá trị số của chỉ số (`Numeric`). Nếu thiếu nhưng `gia_tri_chuoi_who` là một số thì lấy số đó | **tuổi thọ**: năm; **chi y tế**: đô la Mỹ trên đầu người, **giá hiện hành, chưa loại lạm phát** | `WHOSIS_000001`: 68,2 – 78,8; `WHOSIS_000002`: 60,8 – 68,6; `GHED_GGHE-D_pc_US_SHA2011`: 8,4 – 87,4; `GHED_CHE_pc_US_SHA2011`: 21,1 – 197,2 |
| `gia_tri_chuoi_who` | chuỗi | Bản chữ của giá trị (`Value`), ví dụ `72.9 [69.9-75.9]`. Chỉ để đối chiếu, không dùng tính toán | như `gia_tri_so_who` | chuỗi |
| `can_duoi_who` | số thực | Cận dưới khoảng bất định (`Low`). **Trống** với hai chỉ số chi y tế (WHO không công bố) | như `gia_tri_so_who` | ≤ `gia_tri_so_who`, hoặc trống |
| `can_tren_who` | số thực | Cận trên khoảng bất định (`High`). Trống với hai chỉ số chi y tế | như `gia_tri_so_who` | ≥ `gia_tri_so_who`, hoặc trống |
| `ten_chieu` | chuỗi | Tên chiều phân tách của WHO (`DIMENSION (NAME)`). Trống với chỉ số không phân chiều | không có | `Both sexes`, `Female`, `Male`, hoặc trống |
| `ma_chieu` | chuỗi | Mã chiều phân tách | mã | `SEX_BTSX`, `SEX_FMLE`, `SEX_MLE`, hoặc trống |
| `loai_chieu` | chuỗi | Loại chiều phân tách | không có | `SEX`, hoặc trống |
| `nam_bat_dau` | chuỗi | Năm bắt đầu của kỳ báo cáo (`STARTYEAR`). Không dùng, không ép kiểu; trùng `nam` | năm | `2000`–`2023` |
| `nam_ket_thuc` | chuỗi | Năm kết thúc của kỳ báo cáo (`ENDYEAR`). Không dùng; trùng `nam` | năm | `2000`–`2023` |
| `ma_khu_vuc` | chuỗi | Mã khu vực WHO | mã | `WPR` |
| `ten_khu_vuc` | chuỗi | Tên khu vực WHO | không có | `Western Pacific` |
| `ma_quoc_gia` | chuỗi | Mã quốc gia (ISO 3 chữ cái) | mã | `VNM` |
| `ten_quoc_gia` | chuỗi | Tên quốc gia | không có | `Viet Nam` |

## 4. Quy ước giá trị thiếu
 
| Cột | Khi nào để trống | Cách xử lý |
|---|---|---|
| `gia_tri_so_who`, `gia_tri_gbd` | Không còn dòng nào thiếu: dòng không có số đo ở cả hai cột bị loại | Loại dòng (không nội suy) |
| `can_duoi_*`, `can_tren_*` | Nguồn không công bố khoảng bất định | Giữ trống |
| `gioi_tinh` | Chỉ số cấp quốc gia (chi y tế), 2 chỉ số × số năm | Giữ trống; khâu phân tích dùng chung cho cả hai giới |
| `nhom_benh` | Mọi dòng WHO | Giữ trống |
| Cột của GBD ở dòng WHO và ngược lại | Hai nguồn xếp chồng, cột của nguồn kia không có nghĩa | Giữ trống |