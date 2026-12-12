# TỪ ĐIỂN DỮ LIỆU
Nhóm 02 – Chi y tế công, tuổi thọ và gánh nặng bệnh tật (DALY) ở Việt Nam, 2000–2023.
 
Tài liệu mô tả dữ liệu ở bốn mức: tệp nguồn, bảng thô sau khi nạp, bảng sạch và
bảng nghiên cứu dùng trong phân tích. Mọi tên cột, nhãn và điều kiện lọc lấy từ `cau_hinh.yaml`

## 1. Nguồn dữ liệu

| Nguồn (`nguon`) | Tệp | Nhà cung cấp | Nội dung | Số dòng | Số cột gốc | Khoảng năm | Bắt buộc |
|---|---|---|---|---|---|---|---|
| `gbd` | `data/raw/IHME-GBD_2023_DATA-5f64631d-1.csv` (3,4 MB) | IHME, Global Burden of Disease 2023 | DALY của Việt Nam theo giới, 22 nhóm tuổi, 4 nhóm nguyên nhân, dạng Number và Rate | 17.544 | 18 | 1990–2023 (34 năm) | Có |
| `who` | `data/raw/health_indicators_vnm.csv` (11,1 MB) | WHO Global Health Observatory | 631 mã chỉ số sức khoẻ của Việt Nam, có 42 loại chiều phân tách | 33.887 | 17 | 1961–2030 (67 năm khác nhau) | Có |
| `chi_so_gia` | `data/external/chi_so_gia.csv` | Bảng tra ngoài (GDP deflator) | Chỉ số giá theo năm, cột `nam` và `chi_so_gia` | Chưa có tệp | 2 | – | Không |

Ghi chú:
 
- Năm 2030 trong WHO là số dự báo hoặc mục tiêu của một số chỉ số, không phải số đo thực tế.
- Khoảng năm nhỏ nhất – lớn nhất không có nghĩa mọi năm ở giữa đều có dữ liệu.
- CSV gốc không bị chương trình sửa; `kiem_tra_cho_phep_ghi` chặn mọi lệnh ghi vào `data/raw` và `data/external`.

## 2. Các bảng trong quy trình
| Bảng | Tệp | Số dòng × cột (lần chạy hiện tại) | Tạo bởi | Mô tả |
|---|---|---|---|---|
| Bảng thô | `data/interim/du_lieu_tho.csv` | 51.431 × 35 | `nap_du_lieu` | Xếp chồng GBD và WHO, thêm cột `nguon`, đã đổi tên cột, chưa đổi kiểu |
| Bảng sạch | `data/processed/du_lieu_sach.csv` | 50.804 × 42 | `lam_sach` | Bảng dài, đã chuẩn hoá và loại trùng, giữ toàn bộ phạm vi nguồn |
| Bảng nghiên cứu | Chỉ trong bộ nhớ | 288 × 8 | `ChuanBiPhanTich.tao` | Bảng rộng theo năm × giới × nhóm bệnh, 2000–2023 |
| Bảng tổng hợp | `ket_qua/bang/b1_*.csv`, `b2_*.csv` | 12 và 72 dòng | `tong_hop` | Thống kê mô tả (mục 12) |
| Tóm tắt | `ket_qua/tom_tat.json` | – | `chay.py` | Kết quả cuối (mục 13) |
 
Bảng sạch là bảng bản ghi nguồn dạng dài, có cột `nguon`:
 
- GBD được giữ đầy đủ năm, nhóm tuổi, nguyên nhân và loại chỉ số.
- WHO được giữ đầy đủ các mã chỉ số trong tệp.
- Bảng chỉ số giá được nạp nếu tệp có mặt.
- Bước làm sạch không giới hạn bảng về phạm vi câu hỏi nghiên cứu; phần phân tích mới chọn phạm vi và ghép dữ liệu trong bộ nhớ.
 
Các cột không áp dụng cho một nguồn được để trống (ví dụ dòng WHO không có
`gia_tri_gbd`). Những ô đó không được tính là khuyết tật của nguồn kia.

## 3. Các cột dùng chung

| Cột | Kiểu | Miền giá trị | Ý nghĩa |
|---|---|---|---|
| `nguon` | Chuỗi | `gbd`, `who`, `chi_so_gia` | Nguồn của bản ghi; tên cột này được dành riêng, tệp nguồn có cột trùng tên sẽ bị từ chối. |
| `nam` | Số nguyên (Int64), có thể thiếu | 1 – 9999 | Năm đã chuyển kiểu; không bị giới hạn về 2000–2023 ở bước làm sạch. |
| `nam_goc_nguon` | Theo đầu vào | – | Giá trị năm trước khi chuyển kiểu, dùng để đối chiếu. |
| `gioi_tinh` | Chuỗi, có thể thiếu | `nam`, `nu`, `chung` | Giới tính đã chuẩn hoá. GBD lấy từ `sex_name`. WHO được điền từ `ma_chieu` khi `loai_chieu = SEX`; chỉ số WHO không phân giới để thiếu. |
 
Nhãn giới tính không có trong quy tắc được giữ nguyên để kiểm tra, không tự xoá bản ghi.

## 4. Cột của nguồn GBD (dòng WHO để trống)

| Cột | Cột gốc | Kiểu | Đơn vị / miền giá trị | Ý nghĩa |
|---|---|---|---|---|
| `ma_nhom_dan_so` | `population_group_id` | Số (mã) | 1 | Mã nhóm dân số. |
| `ten_nhom_dan_so` | `population_group_name` | Chuỗi | `All Population` | Tên nhóm dân số. |
| `ma_thuoc_do` | `measure_id` | Số (mã) | 2 | Mã thước đo. |
| `ten_thuoc_do` | `measure_name` | Chuỗi | `DALYs (Disability-Adjusted Life Years)` | Tên thước đo, quyết định ý nghĩa giá trị. |
| `ma_dia_diem` | `location_id` | Số (mã) | 20 | Mã địa điểm. |
| `ten_dia_diem` | `location_name` | Chuỗi | `Viet Nam` | Tên địa điểm. |
| `ma_gioi_tinh` | `sex_id` | Số (mã) | 1, 2, 3 | Mã giới tính của GBD. |
| `gioi_tinh` | `sex_name` | Chuỗi | Male, Female, Both → `nam`, `nu`, `chung` | Xem mục 3. |
| `ma_nhom_tuoi` | `age_id` | Số (mã) | – | Mã nhóm tuổi. |
| `nhom_tuoi` | `age_name` | Chuỗi | 22 nhóm: `<5 years` … `95+ years`, `All ages`, `Age-standardized` | Nhóm tuổi; không chỉ gồm Age-standardized. |
| `ma_nhom_benh` | `cause_id` | Số (mã) | 294, 295, 409, 687 | Mã nhóm nguyên nhân. |
| `nhom_benh` | `cause_name` | Chuỗi | `tat_ca`, `truyen_nhiem`, `khong_lay`, `chan_thuong` (mục 9) | Nhóm nguyên nhân đã chuẩn hoá; nhãn khác được giữ. |
| `ma_loai_chi_so` | `metric_id` | Số (mã) | 1, 3 | Mã loại chỉ số. |
| `loai_chi_so` | `metric_name` | Chuỗi | `Number`, `Rate` | Number = số DALY tuyệt đối; Rate = DALY trên 100.000 dân. |
| `gia_tri_gbd` | `val` | Số thực ≥ 0 | Theo `loai_chi_so` | Giá trị ước tính trung tâm. |
| `can_duoi_gbd` | `lower` | Số thực ≥ 0 | Như trên | Cận dưới khoảng bất định 95%. |
| `can_tren_gbd` | `upper` | Số thực ≥ 0 | Như trên | Cận trên khoảng bất định 95%. |
 
Ghi chú:
 
- `ten_nhom_dan_so`, `ten_thuoc_do`, `ten_dia_diem` và các mã đi kèm chỉ có một giá trị trong tệp (khai báo ở `nguon.gbd.cot_hang_so`).
- Đơn vị của giá trị và các cận phụ thuộc thước đo, loại chỉ số và nhóm tuổi. Không mặc định mọi dòng GBD là DALY chuẩn hoá tuổi trên 100.000 dân.
- Các cột mã là định danh, không phải số đo để tính trung bình.
- Không cộng dòng Number với dòng Rate, cũng không cộng nhóm `tat_ca` với ba nhóm thành phần của nó.

## 5. Cột của nguồn WHO (dòng GBD để trống)
 
| Cột | Cột gốc | Kiểu | Đơn vị / miền giá trị | Ý nghĩa |
|---|---|---|---|---|
| `ma_chi_so_who` | `GHO (CODE)` | Chuỗi | 631 mã | Mã chỉ số WHO; giữ mọi mã trong nguồn. |
| `ten_chi_so_who` | `GHO (DISPLAY)` | Chuỗi | – | Tên chỉ số. |
| `duong_dan_chi_so` | `GHO (URL)` | Chuỗi (URL) | – | Trang mô tả chỉ số. |
| `nam` | `YEAR (DISPLAY)` | Số nguyên | 1961–2030 | Xem mục 3. |
| `nam_bat_dau` | `STARTYEAR` | Số | – | Đầu kỳ báo cáo. |
| `nam_ket_thuc` | `ENDYEAR` | Số | – | Cuối kỳ báo cáo. |
| `ma_khu_vuc` | `REGION (CODE)` | Chuỗi | `WPR` | Mã khu vực WHO. |
| `ten_khu_vuc` | `REGION (DISPLAY)` | Chuỗi | `Western Pacific` | Tên khu vực. |
| `ma_quoc_gia` | `COUNTRY (CODE)` | Chuỗi | `VNM` | Mã quốc gia; dùng làm điều kiện lọc `nguon.who.loc`. |
| `ten_quoc_gia` | `COUNTRY (DISPLAY)` | Chuỗi | `Viet Nam` | Tên quốc gia. |
| `loai_chieu` | `DIMENSION (TYPE)` | Chuỗi, có thể thiếu | 42 loại, ví dụ `SEX`, `AGEGROUP`, `RESIDENCEAREATYPE` | Loại chiều phân tách; không chỉ có giới tính. |
| `ma_chieu` | `DIMENSION (CODE)` | Chuỗi, có thể thiếu | Ví dụ `SEX_MLE`, `SEX_FMLE`, `SEX_BTSX` | Mã của chiều phân tách. |
| `ten_chieu` | `DIMENSION (NAME)` | Chuỗi, có thể thiếu | – | Tên của chiều phân tách. |
| `gia_tri_so_who` | `Numeric` | Số thực, có thể thiếu | Theo từng mã chỉ số | Giá trị số; nếu thiếu thì thử đọc từ Value. |
| `gia_tri_chuoi_who` | `Value` | Chuỗi | Ví dụ `22.28`, `72.9 [69.9-75.9]`, `Yes`, `10 to 50` | Giá trị dạng hiển thị, giữ để bổ sung số hoặc đối chiếu. |
| `can_duoi_who` | `Low` | Số thực, có thể thiếu | Như `gia_tri_so_who` | Cận dưới. |
| `can_tren_who` | `High` | Số thực, có thể thiếu | Như `gia_tri_so_who` | Cận trên. |

Ghi chú:
 
- Đơn vị phụ thuộc từng mã chỉ số. Không lấy trung bình chung `gia_tri_so_who` giữa các chỉ số khác đơn vị.
- Value có thể là chữ, khoảng hoặc biểu diễn khác. Không mặc định mọi Numeric trống đều là lỗi phải điền.
- Khi Numeric thiếu, chương trình đọc số trước dấu `[` trong Value. Nếu không đọc được, Value vẫn được giữ và hàng không bị xoá.

## 6. Nhóm cột chỉ số giá (tuỳ chọn)
 
| Cột | Kiểu | Miền giá trị | Ý nghĩa |
|---|---|---|---|
| `nam` | Số nguyên | – | Năm của chỉ số giá. |
| `chi_so_gia` | Số thực > 0, có thể thiếu | – | Chỉ số giá (GDP deflator); giá trị ≤ 0 hoặc không đọc được thành thiếu. |
 
Có bảng giá không tự động có nghĩa chi tiêu đã được quy đổi. Phải kiểm tra
đơn vị tiền tệ, nguồn chỉ số và phương pháp trước khi bật
`tham_so.dieu_chinh_gia`. Lần chạy hiện tại không có tệp này và
`dieu_chinh_gia: false`, nên mọi chi tiêu là giá hiện hành.

## 7. Các cột giữ giá trị trước chuyển kiểu
 
Khi có cột nguồn tương ứng, bảng sạch có thêm:
 
- `gia_tri_gbd_goc`, `can_duoi_gbd_goc`, `can_tren_gbd_goc`
- `gia_tri_so_who_goc`, `can_duoi_who_goc`, `can_tren_who_goc`
- `chi_so_gia_goc`, nếu có bảng giá
 
Đây là giá trị trước bước chuyển số của chương trình, không thay thế việc giữ
nguyên các CSV gốc. Bảng sạch hiện tại có 42 cột = 35 cột của bảng thô +
`nam_goc_nguon` + 6 cột `*_goc`.

## 8. Kết quả khảo sát chất lượng dữ liệu
 
Số liệu lấy từ `notebooks/1.0-khao-sat-ban-dau.ipynb`, chạy trên bảng thô.
Tỷ lệ thiếu tính trên số dòng của chính nguồn đó.
 
| Nguồn | Cột | Số ô thiếu | Tỷ lệ thiếu | Lý do chính |
|---|---|---|---|---|
| WHO | `can_duoi_who`, `can_tren_who` | 16.718 mỗi cột | 49,33% | Nhiều chỉ số không công bố khoảng bất định |
| WHO | `gia_tri_so_who` | 2.762 | 8,15% | Chỉ số dạng chữ hoặc ký hiệu `. . .` |
| WHO | `ten_chieu` | 2.639 | 7,79% | Chỉ số không phân tách theo chiều nào |
| WHO | `loai_chieu`, `ma_chieu` | 2.596 mỗi cột | 7,66% | Như trên |
| WHO | `gia_tri_chuoi_who` | 189 | 0,56% | Nguồn không ghi Value |
| GBD | Tất cả 18 cột | 0 | 0% | – |
 
| Dấu hiệu | GBD | WHO |
|---|---|---|
| Dòng trùng nguyên bản | 0 | 627 |
| Dòng trùng thêm do chuẩn hoá danh mục | 0 | 0 |
| Năm hoặc số không đọc được | 0 | 0 |
 
Bốn chỉ số WHO dùng cho phân tích có đủ 24/24 năm (2000–2023) cho mọi nhóm giới
cần dùng, không có giá trị thiếu hay mâu thuẫn.

## 9. Danh mục chuẩn hoá và điều kiện chọn
 
**Giới tính** (`chuan_hoa_danh_muc.gioi_tinh`)
 
| Giá trị gốc | Nhãn chuẩn |
|---|---|
| `Male`, `SEX_MLE` | `nam` |
| `Female`, `SEX_FMLE` | `nu` |
| `Both`, `Both sexes`, `SEX_BTSX` | `chung` |
 
**Nhóm bệnh** (`chuan_hoa_danh_muc.nhom_benh`)
 
| Giá trị gốc | Nhãn chuẩn | Nhãn trên biểu đồ |
|---|---|---|
| All causes | `tat_ca` | (nhóm tổng, không vẽ) |
| Communicable, maternal, neonatal, and nutritional diseases | `truyen_nhiem` | Truyền nhiễm, mẹ - sơ sinh, dinh dưỡng |
| Non-communicable diseases | `khong_lay` | Không lây nhiễm |
| Injuries | `chan_thuong` | Chấn thương |
 
So khớp không phân biệt hoa/thường và khoảng trắng. Nhãn không có trong quy tắc được giữ nguyên.
 
**Chỉ số WHO dùng cho phân tích** (`chi_so_who`)
 
| Tên biến | Mã WHO | Đơn vị | Phân theo | Bắt buộc |
|---|---|---|---|---|
| `tuoi_tho` | `WHOSIS_000001` | Năm | Giới (nam, nu, chung) | Có |
| `tuoi_tho_khoe_manh` | `WHOSIS_000002` | Năm | Giới | Không |
| `chi_y_te_cong_binh_quan_usd` | `GHED_GGHE-D_pc_US_SHA2011` | US$/người, giá hiện hành | Chỉ theo năm | Có |
| `chi_y_te_binh_quan_usd` | `GHED_CHE_pc_US_SHA2011` | US$/người, giá hiện hành | Chỉ theo năm | Không |
 
**Điều kiện chọn dòng GBD** (`loc_gbd`): `ten_nhom_dan_so = All Population`,
`ten_thuoc_do = DALYs (Disability-Adjusted Life Years)`, `ten_dia_diem = Viet Nam`,
`nhom_tuoi = Age-standardized`, `loai_chi_so = Rate`.
 
**Phạm vi năm**: `tham_so.nam_bat_dau` – `nam_ket_thuc` = 2000–2023, trừ các năm trong `nam_loai_tru` (hiện rỗng).

## 10. Nhận diện trùng
 
Chương trình tạo bản so sánh tạm:
 
1. Cắt khoảng trắng và đổi các ký hiệu trong `gia_tri_thieu` (`""`, `. . .`, `...`, `n/a`, `N/A`, `NA`, `-`) thành thiếu.
2. Áp dụng bảng chuẩn hoá danh mục (mục 9).
3. Không phân biệt hoa/thường tại các cột khai báo trong `nguon.<ten>.cot_so_sanh_khong_phan_biet_hoa_thuong`.
4. So sánh toàn bộ bản ghi trên bản so sánh đó.
5. Giữ bản đầu tiên, loại bản sao thừa.
 
Không tự chuyển URL, mã tự do hoặc Value thành chữ thường. Khác năm, tuổi, mã
nhận diện hoặc giá trị đo lường thì không được coi là trùng. Việc xác định trùng
còn phụ thuộc bản xuất có đủ các chiều quan sát hay không.
 
## 11. Chính sách giá trị thiếu và bốn thống kê làm sạch
 
Chính sách:
 
- Không dùng dropna trên toàn bộ bảng.
- Không tự điền mean, median hoặc 0; không nội suy.
- Cận bất định thiếu được giữ.
- Năm không đọc được để thiếu, giữ giá trị năm gốc trong `nam_goc_nguon`.
- Các hàng chưa đủ khoá được giữ để đối chiếu; không mặc định dùng cho phân tích.
- Tỷ lệ thiếu và cơ sở chọn phương pháp được trình bày trong `notebooks/1.0-khao-sat-ban-dau.ipynb`.
 
| Khoá | Đơn vị | Giá trị lần chạy hiện tại | Ý nghĩa |
|---|---|---|---|
| `gia_tri_thieu` | Ô | 27.807 | Ô thiếu ở các cột cần thiết của từng nguồn: GBD xét `nam`, `gioi_tinh`, `nhom_benh` và 3 cột số; WHO xét `nam`, `ma_chi_so_who` và 3 cột số trên các dòng có số liệu; chỉ số giá xét `nam`, `chi_so_gia`. |
| `ban_ghi_trung` | Dòng | 627 | Bản sao thừa bị loại sau chuẩn bị chuỗi và chuẩn hoá bảng so sánh (toàn bộ thuộc WHO). |
| `kieu_sai` | Ô | 0 | Giá trị không chuyển được thành số hợp lệ, hoặc vi phạm miền số (GBD âm, chỉ số giá ≤ 0). |
| `danh_muc_chuan_hoa` | Ô | 56.699 | Giá trị danh mục bị đổi hoặc được bổ sung khi chuẩn hoá (giới tính, nhóm bệnh, điều kiện lọc, `loai_chieu`). |
 
Không cộng bốn số này thành một tổng lỗi hoặc vẽ thành bốn phần của một biểu đồ
tròn, vì chúng khác đơn vị và có thể chồng lặp. `gia_tri_thieu` không phải số ô
đã được điền.
 
## 12. Bảng nghiên cứu và các biến phân tích
 
Phần phân tích chọn năm, thước đo, tuổi, nhóm bệnh và chỉ số WHO, rồi ghép thành
bảng rộng 288 dòng = 24 năm × 3 giới × 4 nhóm bệnh. Khoá: `nam`, `gioi_tinh`, `nhom_benh`.
 
**Cột của bảng nghiên cứu** (thứ tự 6 cột đầu theo `cot.phan_tich`; chương trình đọc theo vị trí)
 
| Cột | Đơn vị | Mức quan sát | Ý nghĩa |
|---|---|---|---|
| `nam` | Năm | – | Năm 2000–2023. |
| `gioi_tinh` | – | – | `nam`, `nu`, `chung`. |
| `nhom_benh` | – | – | Một trong 4 nhãn ở mục 9. |
| `tuoi_tho` | Năm | Năm × giới | Tuổi thọ lúc sinh. |
| `chi_y_te_cong_binh_quan_usd` | US$/người, giá hiện hành | Năm | Chi y tế của chính phủ bình quân đầu người. |
| `daly_chuan_hoa_tuoi` | DALY trên 100.000 dân | Năm × giới × nhóm bệnh | DALY chuẩn hoá theo tuổi. |
| `tuoi_tho_khoe_manh` | Năm | Năm × giới | Tuổi thọ khoẻ mạnh, có nếu có chỉ số. |
| `chi_y_te_binh_quan_usd` | US$/người, giá hiện hành | Năm | Tổng chi y tế bình quân đầu người, có nếu có chỉ số. |
| `chi_so_gia` | – | Năm | Chỉ có khi có bảng giá. |
 
Tuổi thọ lặp lại trên 4 dòng nhóm bệnh; chi tiêu lặp lại theo giới và nhóm bệnh.
Không coi các bản lặp đó là quan sát độc lập. Khi tổng hợp không theo nhóm bệnh,
DALY chỉ lấy dòng `tat_ca`; không lấy trung bình `tat_ca` cùng ba nhóm thành phần.
 
**Bảng thay đổi theo năm** (`tinh_thay_doi`, một dòng cho mỗi năm × giới trong `gioi_tinh_ve` = nam, nu)
 
| Cột | Đơn vị | Ý nghĩa | Câu hỏi phụ |
|---|---|---|---|
| `daly_chuan_hoa_tuoi_tat_ca` | DALY/100.000 dân | DALY chuẩn hoá tuổi của nhóm `tat_ca`. | P4 |
| `chi_y_te_cong_thuc` | US$/người, giá năm `nam_goc_gia` | Chi y tế công đã quy về giá cố định; thiếu khi `dieu_chinh_gia: false`. | P2 |
| `chi_y_te_cong_phan_tich` | US$/người | Chuỗi chi tiêu dùng cho phân tích: giá cố định nếu có điều chỉnh, ngược lại giá hiện hành. | P2, P3 |
| `chi_y_te_da_quy_ve_gia_co_dinh` | Logic | True nếu đã điều chỉnh giá. | P2 |
| `thay_doi_tuoi_tho` | Năm | Tuổi thọ năm t trừ năm t−1; thiếu nếu năm trước không liền kề. | P1 |
| `thay_doi_daly_chuan_hoa` | DALY/100.000 dân | Thay đổi DALY `tat_ca` so với năm trước; âm = giảm. | P4 |
| `thay_doi_chi_y_te_cong_thuc`, `thay_doi_chi_y_te_cong_phan_tich` | US$/người | Thay đổi chi tiêu so với năm trước. | P2, P3 |
| `ty_le_thay_doi_chi_y_te_cong_thuc`, `ty_le_thay_doi_chi_y_te_cong_phan_tich` | Tỷ lệ | Thay đổi chia mức năm trước; thiếu khi mẫu số ≤ `sai_so_mau_so`. | P2 |
 
**Các cờ đánh dấu** (`danh_dau_nam_tang_it`)
 
| Cột | Kiểu | Cách tính | Câu hỏi phụ |
|---|---|---|---|
| `nguong_tuoi_tho_tang_it` | Năm | Phân vị `phan_vi_tang_it` (0,25) của `thay_doi_tuoi_tho`, tính riêng từng giới. | P3 |
| `nguong_daly_giam_it` | DALY/100.000 dân | Phân vị `phan_vi_giam_it` (0,25) của mức giảm DALY (= −`thay_doi_daly_chuan_hoa`), từng giới. | P4 |
| `tuoi_tho_tang_it` | Logic | `thay_doi_tuoi_tho` ≤ ngưỡng tuổi thọ. | P3 |
| `chi_tang` | Logic | `thay_doi_chi_y_te_cong_phan_tich` > 0. | P3 |
| `tang_cham_du_chi_tang` | Logic | `tuoi_tho_tang_it` và `chi_tang`. | P3 |
| `daly_giam_it` | Logic | Mức giảm DALY ≤ ngưỡng, hoặc DALY tăng. | P4 |
| `co_dong_thoi` | Logic | `tang_cham_du_chi_tang` và `daly_giam_it`. | P4 |
| `giai_doan` | Chuỗi | Khoảng `so_nam_moi_giai_doan` (5) năm chứa năm t: `2000-2004` … `2020-2023`. | P5 |
 
Tuổi thọ của WHO làm tròn đến 0,1 năm, nên phần lớn các thay đổi là 0,0 hoặc 0,1
và ngưỡng phân vị 25% hiện bằng 0,05 năm ở cả hai giới.
 
## 13. Đóng góp nhóm bệnh
 
Chỉ dùng cặp năm liên tiếp có đủ:
 
- Tất cả nhóm bệnh thành phần được khai báo.
- DALY tổng (`tat_ca`).
- Cả năm trước và năm hiện tại.
 
Các nhóm dùng cùng tập năm. Lần chạy hiện tại dùng 23 cặp năm cho mỗi giới (46 cặp năm – giới).
 
| Cột kết quả | Đơn vị | Ý nghĩa |
|---|---|---|
| `so_nam` | Cặp năm | Số sai phân năm hợp lệ được dùng. |
| `dong_gop_nhom_benh` | DALY/100.000 dân | Tổng thay đổi DALY của nhóm trên tập năm hợp lệ. |
| `thay_doi_daly_tong` | DALY/100.000 dân | Thay đổi DALY `tat_ca` trên cùng tập năm. |
| `ty_le_dong_gop_nhom_benh` | Tỷ lệ | Đóng góp của nhóm chia thay đổi DALY tổng; thiếu khi mẫu số gần 0. |
 
Giai đoạn được gán theo năm kết thúc của sai phân. Không có cặp năm hợp lệ thì
`so_nam = 0` và đóng góp để thiếu, không ghi bằng 0. Tổng các nhóm thành phần
phải khớp DALY tổng trong dung sai `sai_so_mau_so`; chương trình không tự chỉnh
một nhóm để ép tổng khớp.
 
## 14. Bảng tổng hợp đầu ra
 
| Tệp | Nhóm theo | Số dòng |
|---|---|---|
| `ket_qua/bang/b1_tong_hop_theo_gioi_nhom_benh.csv` | `gioi_tinh`, `nhom_benh` | 12 |
| `ket_qua/bang/b2_tong_hop_theo_nam_gioi.csv` | `nam`, `gioi_tinh` | 72 |
 
Mỗi bảng có cột nhóm, cột `so_dong` (số dòng của bảng nghiên cứu trong nhóm), và
với mỗi chỉ số `<cs>` trong `tuoi_tho`, `chi_y_te_cong_binh_quan_usd`, `daly_chuan_hoa_tuoi`:
 
| Hậu tố | Ý nghĩa |
|---|---|
| `<cs>_trung_binh` | Trung bình |
| `<cs>_trung_vi` | Trung vị |
| `<cs>_do_lech_chuan` | Độ lệch chuẩn (thiếu khi nhóm chỉ có 1 quan sát) |
| `<cs>_nho_nhat`, `<cs>_lon_nhat` | Nhỏ nhất, lớn nhất |
| `<cs>_so_quan_sat` | Số quan sát độc lập sau khi bỏ bản lặp theo mức quan sát của chỉ số |
 
## 15. Tệp tóm tắt `tom_tat.json`
 
| Khoá | Kiểu | Ý nghĩa |
|---|---|---|
| `nhom`, `thanh_vien`, `cau_hoi` | Chuỗi / danh sách | Thông tin nhóm và câu hỏi nghiên cứu từ `du_an`. |
| `nguon_du_lieu` | Danh sách | Tên, loại, đường dẫn của các nguồn đã nạp. |
| `so_dong_tho`, `so_dong_sach` | Số nguyên | 51.431 và 50.804. |
| `thong_ke_lam_sach` | Từ điển | Bốn thống kê ở mục 11. |
| `ket_qua` | Từ điển | Kết quả của `tra_loi_cau_hoi`, bảng dưới. |
| `hinh`, `bang` | Danh sách | Đường dẫn 4 hình PNG và 2 bảng CSV. |
| `seed`, `phien_ban_python`, `thoi_gian_chay_giay` | – | Thông tin tái lập lần chạy. |
 
Các khoá trong `ket_qua` (hậu tố `_<gioi>` là `_nam` hoặc `_nu`; `_<nhom>` là một nhóm bệnh thành phần):
 
| Khoá | Ý nghĩa | Câu hỏi phụ |
|---|---|---|
| `so_dong_bang_nghien_cuu` | Số dòng bảng nghiên cứu (288). | – |
| `chi_y_te_da_quy_ve_gia_co_dinh`, `co_so_gia_chi_y_te` | Chi tiêu theo giá cố định hay giá hiện hành. | P2 |
| `phan_vi_nguong` | Phân vị dùng làm ngưỡng tăng chậm. | P3 |
| `tuoi_tho_dau_<gioi>`, `tuoi_tho_cuoi_<gioi>` | Tuổi thọ năm 2000 và 2023. | P1 |
| `he_so_chi_y_te_cong_thuc_<gioi>` | Chi y tế thực năm cuối chia năm đầu; null khi chưa điều chỉnh giá. | P2 |
| `daly_dau_<gioi>`, `daly_cuoi_<gioi>` | DALY `tat_ca` năm 2000 và 2023. | P4 |
| `cac_nam_tang_cham_<gioi>`, `so_nam_tang_cham_<gioi>` | Các năm tuổi thọ tăng chậm dù chi tăng. | P3 |
| `cac_nam_co_dong_thoi_<gioi>`, `so_nam_co_dong_thoi_<gioi>`, `ty_le_dong_thoi_<gioi>` | Trong các năm đó, những năm DALY cũng giảm chậm hoặc tăng. | P4 |
| `ty_le_daly_giam_it_nam_con_lai_<gioi>` | Tỷ lệ DALY giảm chậm ở các năm còn lại, để so sánh. | P4 |
| `thay_doi_daly_tb_nam_tang_cham_<gioi>`, `thay_doi_daly_tb_nam_con_lai_<gioi>` | Thay đổi DALY trung bình của hai nhóm năm. | P4 |
| `tuong_quan_<gioi>` | Hệ số tương quan Pearson giữa thay đổi tuổi thọ và thay đổi DALY. | P4 |
| `dong_gop_ca_giai_doan_<gioi>_<nhom>` | Tỷ lệ đóng góp của nhóm bệnh vào thay đổi DALY cả giai đoạn. | P5 |
| `so_nam_du_du_lieu_dong_gop_<gioi>` | Số cặp năm dùng để tính đóng góp. | P5 |
| `nhom_benh_dong_gop_lon_nhat_<gioi>` | Nhóm bệnh có tỷ lệ đóng góp lớn nhất. | P5 |