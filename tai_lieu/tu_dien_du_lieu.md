# TỪ ĐIỂN DỮ LIỆU

**Nhóm 02 — Chi y tế công, tuổi thọ và gánh nặng bệnh tật tại Việt Nam, 2000–2023.**

Tài liệu mô tả nguồn, bảng sau nạp, bảng sạch, bảng nghiên cứu,
các biến dẫn xuất và kết quả đầu ra.

Đường dẫn, ánh xạ cột, danh mục và điều kiện chọn chủ yếu lấy từ
`cau_hinh.yaml`. Tên biến dẫn xuất được định nghĩa trong mã phân tích.

Các số liệu quy mô và chất lượng là mốc nhóm đã ghi nhận.
Khi dữ liệu hoặc cấu hình thay đổi, cần cập nhật theo lần chạy cuối.

## 1. Nguồn dữ liệu

| Nguồn | Tệp | Nhà cung cấp | Nội dung | Số dòng | Số cột gốc | Khoảng năm |
|---|---|---|---|---:|---:|---|
| `gbd` | `data/raw/IHME-GBD_2023_DATA-5f64631d-1.csv` | IHME, GBD 2023 | DALY Việt Nam theo giới, tuổi, nguyên nhân và loại chỉ số | 17.544 | 18 | 1990–2023 |
| `who` | `data/raw/health_indicators_vnm.csv` | WHO GHO | Chỉ tiêu sức khỏe và chi tiêu y tế Việt Nam | 33.887 | 17 | 1961–2030 |
| `chi_so_gia` | `data/external/chi_so_gia.csv` | Nguồn cần xác định nếu sử dụng | Chỉ số giá theo năm | Chưa có tệp | 2 cột chuẩn | Chưa áp dụng |

Thông tin đã ghi nhận:
- GBD: khoảng 3,4 MB, 34 năm, 22 nhóm tuổi, 4 nhóm nguyên nhân.
- WHO: khoảng 11,1 MB, 631 mã chỉ tiêu, 42 loại chiều phân tách,
  67 giá trị năm khác nhau.
- GBD và WHO bắt buộc; chỉ số giá tùy chọn.

Khoảng năm nhỏ nhất–lớn nhất không chứng minh mọi năm ở giữa đều có dữ liệu.

Các bản ghi năm 2030 cần đối chiếu metadata để xác định dự báo,
mục tiêu hay dạng thông tin khác; không tự coi là quan sát đã xảy ra.

Đường dẫn tải chính xác, ngày tải và giấy phép được quản lý trong README.
CSV nguồn không được chương trình sửa.

## 2. Các bảng trong quy trình

| Mức | Vị trí | Quy mô tham chiếu | Cách tạo |
|---|---|---|---|
| Bảng sau nạp | `data/interim/du_lieu_tho.csv` | 51.431 × 35 | `nap_du_lieu()` tạo bảng, `chay.py` ghi |
| Bảng sạch | `data/processed/du_lieu_sach.csv` | 50.804 × 42 | `lam_sach()` tạo bảng, `chay.py` ghi |
| Bảng nghiên cứu | Trong bộ nhớ | 288 × 8 | `ChuanBiPhanTich.tao()` |
| Bảng tổng hợp | `ket_qua/bang/` | 12 và 72 dòng | `tong_hop()`, điều phối ghi |
| Biểu đồ | `ket_qua/hinh/` | 5 PNG | `ve_bieu_do()` |
| Tóm tắt | `ket_qua/tom_tat.json` | JSON | `chay.py` |

Nạp dữ liệu:
- Giữ mọi năm, tuổi, nguyên nhân và loại chỉ số GBD.
- Giữ mọi chỉ tiêu và nội dung dạng chữ WHO.
- Giữ các cột hằng.
- Chưa chuyển số, loại trùng hoặc ghép bảng nghiên cứu theo khóa.

Bảng sạch vẫn giữ phạm vi nguồn. Phân tích mới chọn 2000–2023
và các chỉ tiêu cần dùng.

Ô không áp dụng cho một nguồn, ví dụ `gia_tri_gbd` ở dòng WHO,
không phải khuyết tật của nguồn đó.

## 3. Kiểu dữ liệu và cột dùng chung

Kiểu trong tài liệu mô tả vai trò logic hoặc kiểu sau xử lý.

Bộ nạp giữ giá trị dạng chuỗi/object. Khi đọc lại CSV, pandas có thể
suy luận kiểu. Không phải mọi cột mã hoặc metadata đều được ép
sang một dtype cố định.

| Cột | Kiểu/miền | Ý nghĩa |
|---|---|---|
| `nguon` | Chuỗi: `gbd`, `who`, `chi_so_gia` | Nguồn bản ghi; tên dành riêng |
| `nam` | `Int64`, có thể thiếu, 1–9999 | Năm sau chuyển kiểu, chưa giới hạn nghiên cứu ở bước làm sạch |
| `nam_goc_nguon` | Theo đầu vào | Năm trước chuyển kiểu |
| `gioi_tinh` | Chuỗi, có thể thiếu | Nhãn chuẩn `nam`, `nu`, `chung`; nhãn chưa có quy tắc có thể được giữ |

GBD lấy giới từ `sex_name`.
WHO chỉ suy giới từ `ma_chieu` khi loại chiều là `SEX`.
Không diễn giải nơi cư trú, tuổi hoặc nhóm tài sản thành giới tính.

## 4. Các cột GBD

| Cột chuẩn | Cột gốc | Kiểu logic/miền | Ý nghĩa |
|---|---|---|---|
| `ma_nhom_dan_so` | `population_group_id` | Mã, hiện có 1 | Nhóm dân số |
| `ten_nhom_dan_so` | `population_group_name` | Chuỗi | Hiện là `All Population` |
| `ma_thuoc_do` | `measure_id` | Mã, hiện có 2 | Thước đo |
| `ten_thuoc_do` | `measure_name` | Chuỗi | Tên thước đo DALY |
| `ma_dia_diem` | `location_id` | Mã, hiện có 20 | Địa điểm |
| `ten_dia_diem` | `location_name` | Chuỗi | Hiện là `Viet Nam` |
| `ma_gioi_tinh` | `sex_id` | Mã: 1, 2, 3 | Giới tính GBD |
| `gioi_tinh` | `sex_name` | Chuỗi | Giới tính được chuẩn hóa |
| `ma_nhom_tuoi` | `age_id` | Mã | Nhóm tuổi |
| `nhom_tuoi` | `age_name` | Chuỗi | Tuổi cụ thể, `All ages`, `Age-standardized` |
| `ma_nhom_benh` | `cause_id` | Mã: 294, 295, 409, 687 | Nhóm nguyên nhân |
| `nhom_benh` | `cause_name` | Chuỗi | Nhóm nguyên nhân được chuẩn hóa |
| `ma_loai_chi_so` | `metric_id` | Mã: 1, 3 | Loại chỉ số |
| `loai_chi_so` | `metric_name` | `Number`, `Rate` | Số tuyệt đối hoặc tỷ suất |
| `gia_tri_gbd` | `val` | Số thực không âm hoặc thiếu | Ước tính trung tâm |
| `can_tren_gbd` | `upper` | Số thực không âm hoặc thiếu | Cận trên bất định |
| `can_duoi_gbd` | `lower` | Số thực không âm hoặc thiếu | Cận dưới bất định |

Trong tệp DALY:
- `Number`: số DALY tuyệt đối.
- `Rate`: DALY trên 100.000 dân.
- `Age-standardized` và `Rate`: DALY chuẩn hóa tuổi trên 100.000 dân.

Không cộng Number với Rate, tổng nguyên nhân với thành phần,
Both với nam/nữ hoặc nhóm tổng tuổi với các nhóm tuổi con.

Mã là định danh, không phải số đo để tính trung bình.
Các cột hằng được giữ trong bản nạp hiện tại.

## 5. Các cột WHO

| Cột chuẩn | Cột gốc | Kiểu logic | Ý nghĩa |
|---|---|---|---|
| `ma_chi_so_who` | `GHO (CODE)` | Chuỗi định danh | Mã chỉ tiêu |
| `ten_chi_so_who` | `GHO (DISPLAY)` | Chuỗi | Tên chỉ tiêu |
| `duong_dan_chi_so` | `GHO (URL)` | URL | Trang metadata |
| `nam` | `YEAR (DISPLAY)` | Năm được chuyển `Int64` | Năm dùng xử lý |
| `nam_bat_dau` | `STARTYEAR` | Metadata năm | Đầu kỳ báo cáo |
| `nam_ket_thuc` | `ENDYEAR` | Metadata năm | Cuối kỳ báo cáo |
| `ma_khu_vuc` | `REGION (CODE)` | Chuỗi định danh | Hiện có `WPR` |
| `ten_khu_vuc` | `REGION (DISPLAY)` | Chuỗi | Tên khu vực |
| `ma_quoc_gia` | `COUNTRY (CODE)` | Chuỗi định danh | Mã quốc gia, chọn `VNM` |
| `ten_quoc_gia` | `COUNTRY (DISPLAY)` | Chuỗi | Tên quốc gia |
| `loai_chieu` | `DIMENSION (TYPE)` | Chuỗi, có thể thiếu | Loại chiều: SEX, AGEGROUP, RESIDENCEAREATYPE… |
| `ma_chieu` | `DIMENSION (CODE)` | Chuỗi, có thể thiếu | Mã của chiều |
| `ten_chieu` | `DIMENSION (NAME)` | Chuỗi, có thể thiếu | Nhãn của chiều |
| `gia_tri_so_who` | `Numeric` | Số thực, có thể thiếu | Giá trị số theo mã chỉ tiêu |
| `gia_tri_chuoi_who` | `Value` | Chuỗi, có thể thiếu | Giá trị hiển thị |
| `can_duoi_who` | `Low` | Số thực, có thể thiếu | Cận dưới |
| `can_tren_who` | `High` | Số thực, có thể thiếu | Cận trên |

Không mặc định STARTYEAR/ENDYEAR đã qua cùng kiểm tra với `nam`.

Đơn vị phụ thuộc chỉ tiêu. Không lấy trung bình chung giữa
các chỉ tiêu khác đơn vị.

Khi Numeric chưa dùng được, bộ làm sạch thử đọc phần trước `[` của Value,
loại khoảng trắng trong biểu diễn số rồi chuyển số.

`Yes`, `No`, `10 to 50` không được tự biến thành giá trị trung bình.
Nếu chưa đọc được số, Value và bản ghi vẫn được giữ.

## 6. Chỉ số giá tùy chọn

| Cột | Kiểu sau xử lý | Ý nghĩa |
|---|---|---|
| `nam` | `Int64`, có thể thiếu | Năm |
| `chi_so_gia` | Số thực > 0 hoặc thiếu | Chỉ số giá |
| `chi_so_gia_goc` | Theo đầu vào | Giá trị trước chuyển số |

Nguồn này chưa có trong mốc dữ liệu hiện tại.
`dieu_chinh_gia: false` nên dùng giá hiện hành.

Trước khi bật điều chỉnh giá phải kiểm tra nguồn chỉ số,
năm gốc, đơn vị tiền tệ và tính phù hợp với chuỗi USD.
Kiểm thử đúng công thức chưa tự chứng minh phương pháp quy đổi
phù hợp về kinh tế học.

## 7. Các cột giữ giá trị trước chuyển kiểu

- `nam_goc_nguon`
- `gia_tri_gbd_goc`
- `can_duoi_gbd_goc`
- `can_tren_gbd_goc`
- `gia_tri_so_who_goc`
- `can_duoi_who_goc`
- `can_tren_who_goc`
- `chi_so_gia_goc`, nếu có nguồn giá.

Các cột này giữ giá trị trước bước chuyển kiểu tương ứng,
không thay thế CSV gốc.
Pandas có thể đã suy luận kiểu/nhận diện thiếu khi đọc CSV trung gian.

Với hai nguồn hiện tại:
35 cột sau nạp + năm gốc + 6 cột số gốc = 42 cột sạch.

## 8. Khảo sát chất lượng

Notebook đọc trực tiếp hai CSV để khảo sát thông tin và dấu hiệu chất lượng.
Các hình tổng quan sử dụng tập bản ghi gộp; ô thiếu được xác định
theo cột thực sự thuộc nguồn.

Notebook không chạy làm sạch và không kiểm chứng toàn bộ công thức nghiên cứu.

### Giá trị thiếu tham chiếu

Mẫu số của tỷ lệ trong bảng là số dòng của chính nguồn.

| Nguồn | Cột | Số ô thiếu | Tỷ lệ |
|---|---|---:|---:|
| WHO | `can_duoi_who` | 16.718 | 49,33% |
| WHO | `can_tren_who` | 16.718 | 49,33% |
| WHO | `gia_tri_so_who` | 2.762 | 8,15% |
| WHO | `ten_chieu` | 2.639 | 7,79% |
| WHO | `loai_chieu` | 2.596 | 7,66% |
| WHO | `ma_chieu` | 2.596 | 7,66% |
| WHO | `gia_tri_chuoi_who` | 189 | 0,56% |
| GBD | Các cột nguồn | 0 | 0% |

Nguyên nhân thiếu cần đối chiếu từng chỉ tiêu và metadata.
Không mặc định mọi ô trống đều là dữ liệu lỗi.

2.762 ô Numeric thiếu không phải số ô đã được khôi phục.
Khả năng bổ sung phải kiểm tra đồng thời Numeric và Value.

### Các dấu hiệu khác

| Dấu hiệu | GBD | WHO |
|---|---:|---:|
| Bản sao thừa nguyên bản | 0 | 627 |
| Bản sao thừa thêm sau chuẩn hóa danh mục | 0 | 0 |
| Ô số/năm không hợp lệ theo quy tắc đang kiểm tra | 0 | 0 |

627 bản sao tương ứng khoảng 1,85% WHO và 1,22% toàn bộ dữ liệu.

Có thao tác đổi nhãn liên nguồn không tự chứng minh nguồn sai danh mục.

Ba loại khuyết tật đã xử lý, theo thống kê làm sạch ở mục bốn bộ đếm:
giá trị thiếu (27.807 ô), bản ghi trùng (627 dòng) và danh mục chưa
thống nhất giữa hai nguồn (56.699 ô, ví dụ `SEX_MLE` và `Male` cùng
thành `nam`). Kiểu dữ liệu sai có quy tắc kiểm tra nhưng mốc hiện tại
ghi nhận 0 ô. Khoảng trắng thừa trong tên chỉ tiêu WHO mới được
ghi nhận ở khảo sát, chưa được sửa trong bảng sạch.

## 9. Chuẩn hóa và phạm vi nghiên cứu

### Giới tính

| Nhãn gốc | Nhãn chuẩn |
|---|---|
| `Male`, `SEX_MLE` | `nam` |
| `Female`, `SEX_FMLE` | `nu` |
| `Both`, `Both sexes`, `SEX_BTSX` | `chung` |

### Nhóm nguyên nhân

| Nhãn gốc | Nhãn chuẩn | Vai trò |
|---|---|---|
| All causes | `tat_ca` | DALY tổng, dùng ở hình 1 và điểm tổng hình 4 |
| Communicable, maternal, neonatal, and nutritional diseases | `truyen_nhiem` | Nhóm thành phần |
| Non-communicable diseases | `khong_lay` | Nhóm thành phần |
| Injuries | `chan_thuong` | Nhóm thành phần |

Nhãn ngoài quy tắc được giữ để kiểm tra.

### Chỉ tiêu WHO

| Biến | Mã | Đơn vị | Mức quan sát | Bắt buộc |
|---|---|---|---|---|
| `tuoi_tho` | `WHOSIS_000001` | Năm | Năm–giới | Có |
| `tuoi_tho_khoe_manh` | `WHOSIS_000002` | Năm | Năm–giới | Không |
| `chi_y_te_cong_binh_quan_usd` | `GHED_GGHE-D_pc_US_SHA2011` | US$/người | Năm | Có |
| `chi_y_te_binh_quan_usd` | `GHED_CHE_pc_US_SHA2011` | US$/người | Năm | Không |

### Điều kiện GBD

- `ten_nhom_dan_so = All Population`
- `ten_thuoc_do = DALYs (Disability-Adjusted Life Years)`
- `ten_dia_diem = Viet Nam`
- `nhom_tuoi = Age-standardized`
- `loai_chi_so = Rate`

Phạm vi năm hiện là 2000–2023, trừ `nam_loai_tru`.
Điều kiện nghiên cứu áp dụng sau làm sạch, không dùng lọc sớm khi nạp.

## 10. Nhận diện trùng

1. Cắt khoảng trắng và nhận diện ký hiệu thiếu.
2. Tạo bản so sánh tạm.
3. Áp dụng ánh xạ danh mục.
4. Không phân biệt hoa/thường tại các trường được cấu hình.
5. So sánh toàn bộ bản ghi.
6. Giữ bản đầu, loại bản sao thừa.

Không đổi thường tùy tiện mã chỉ tiêu, URL hoặc Value.

Chuẩn hóa bản so sánh không có nghĩa mọi giá trị đầu ra bị đổi thường.
Khác năm, tuổi, chiều quan sát hoặc giá trị đo vẫn có thể là
quan sát khác nhau.

Bản xuất thiếu chiều quan sát có thể khiến kết luận trùng về nghiệp vụ
chưa đủ chắc chắn.

## 11. Chính sách thiếu và thống kê làm sạch

### Chính sách

- Không dropna toàn bảng.
- Không điền mean, median, 0 hoặc nội suy.
- Giữ thiếu cận.
- Bổ sung số từ Value khi Numeric chưa dùng được.
- Giữ WHO định tính hoặc nội dung chưa đọc được số.
- Năm không hợp lệ để thiếu.
- GBD âm hoặc chỉ số giá không dương bị coi là không hợp lệ
  tại các cột số tương ứng.
- Không áp một quy tắc dấu chung cho mọi chỉ tiêu WHO.
- Giữ dữ liệu ngoài phạm vi nghiên cứu.
- Chưa tự sửa toàn bộ chuỗi nghi mã hóa.

Ký hiệu thiếu hiện tại:
`""`, `. . .`, `...`, `n/a`, `N/A`, `NA`, `-`.

Dấu `—` và dạng mã hóa lỗi của dấu này chưa được mặc định
xử lý như NA nếu không có trong cấu hình.

### Bốn bộ đếm

| Khóa | Giá trị tham chiếu | Đơn vị | Ý nghĩa |
|---|---:|---|---|
| `gia_tri_thieu` | 27.807 | Ô | Thiếu theo các cột và dòng được chính sách đếm |
| `ban_ghi_trung` | 627 | Dòng | Bản sao thừa bị loại |
| `kieu_sai` | 0 | Ô | Không chuyển được hợp lệ hoặc vi phạm điều kiện dấu |
| `danh_muc_chuan_hoa` | 56.699 | Ô | Ô bị đổi hoặc bổ sung trong các bước được đếm |

`gia_tri_thieu` được ghi nhận sau loại bản sao, trước chuyển số/bổ sung:
- GBD: năm, giới, nhóm bệnh và các cột số.
- WHO: năm, mã chỉ tiêu; các cột số trên dòng có Numeric,
  Value đọc được số hoặc thuộc chỉ tiêu nghiên cứu.
- Giá: năm và các cột số giá.

Đây không phải tổng mọi ô trống hay số ô đã điền.
Không cộng bốn bộ đếm thành tổng lỗi.

## 12. Bảng nghiên cứu và biến dẫn xuất

### Bảng nghiên cứu

Khóa: `nam`, `gioi_tinh`, `nhom_benh`.

Mốc hiện tại: 288 dòng = 24 năm × 3 giới × 4 nhóm.

`cot.phan_tich` là danh sách tên theo vai trò mà chương trình đọc theo vị trí;
không phải yêu cầu DataFrame vật lý có đúng thứ tự sáu cột đầu.

| Cột | Đơn vị | Mức quan sát |
|---|---|---|
| `nam` | Năm | Năm |
| `gioi_tinh` | Nhãn | Giới |
| `nhom_benh` | Nhãn | Nguyên nhân |
| `tuoi_tho` | Năm | Năm–giới |
| `chi_y_te_cong_binh_quan_usd` | US$/người | Năm |
| `daly_chuan_hoa_tuoi` | DALY/100.000 dân | Năm–giới–nguyên nhân |
| `tuoi_tho_khoe_manh` | Năm | Năm–giới; tùy chọn |
| `chi_y_te_binh_quan_usd` | US$/người | Năm; tùy chọn |
| `chi_so_gia` | Chỉ số | Năm; tùy chọn |

Các lần lặp tuổi thọ/chi tiêu do ghép nhóm bệnh không phải
quan sát mới. Tổng hợp DALY không theo nguyên nhân chỉ dùng `tat_ca`.

### Bảng thay đổi

`tinh_thay_doi()` trả một dòng mỗi năm–giới trong `gioi_tinh_ve`.

| Cột | Ý nghĩa |
|---|---|
| `nam`, `gioi_tinh` | Khóa chuỗi |
| `tuoi_tho` | Mức tuổi thọ hiện tại |
| `chi_y_te_cong_binh_quan_usd` | Mức chi giá hiện hành |
| `daly_chuan_hoa_tuoi_tat_ca` | DALY tổng |
| `chi_y_te_cong_thuc` | Chi sau điều chỉnh; thiếu khi không điều chỉnh |
| `chi_y_te_cong_phan_tich` | Chuỗi chi thực sự dùng phân tích |
| `chi_y_te_da_quy_ve_gia_co_dinh` | Cờ điều chỉnh giá |
| `thay_doi_tuoi_tho` | Tuổi thọ t trừ t−1, đơn vị năm |
| `thay_doi_daly_chuan_hoa` | DALY tổng t trừ t−1, DALY/100.000 dân |
| `thay_doi_chi_y_te_cong_thuc` | Sai phân chuỗi chi sau điều chỉnh |
| `thay_doi_chi_y_te_cong_phan_tich` | Sai phân chuỗi chi phân tích |
| `ty_le_thay_doi_chi_y_te_cong_thuc` | Sai phân chia mức chi thực năm trước |
| `ty_le_thay_doi_chi_y_te_cong_phan_tich` | Sai phân chia mức chi phân tích năm trước |

Chỉ giữ sai phân của hai năm liên tiếp.
Tỷ lệ để thiếu khi trị tuyệt đối mẫu số không vượt `sai_so_mau_so`.
Nhân 100 khi vẽ phần trăm.

Năm đầu phạm vi không tự có sai phân; không điền 0.

### Ngưỡng và cờ

| Cột | Ý nghĩa |
|---|---|
| `nguong_tuoi_tho_tang_it` | Phân vị thay đổi tuổi thọ riêng từng giới |
| `nguong_daly_giam_it` | Phân vị mức giảm DALY riêng từng giới |
| `tuoi_tho_tang_it` | Thay đổi tuổi thọ không vượt ngưỡng |
| `chi_tang` | Thay đổi chi phân tích > 0 |
| `tang_cham_du_chi_tang` | Hai điều kiện trên cùng đúng |
| `daly_giam_it` | Mức giảm không vượt ngưỡng hoặc DALY tăng |
| `co_dong_thoi` | Năm được chọn đồng thời DALY cải thiện chậm |
| `giai_doan` | Giai đoạn chứa năm kết thúc sai phân |

Hai phân vị được lưu riêng trong `ThamSoPhanTich`.
`phan_vi_daly` ưu tiên giá trị DALY truyền trực tiếp,
sau đó cấu hình đi kèm; cách khởi tạo cũ không có cả hai
mới dùng phân vị tuổi thọ làm giá trị dự phòng.

Giá trị ngưỡng thực tế phải tính từ dữ liệu, không viết cố định là 0,05.

## 13. Đóng góp nhóm bệnh

Chỉ dùng cặp năm liên tiếp có đủ tất cả nhóm thành phần và DALY tổng
ở cả hai năm.

| Cột | Đơn vị | Ý nghĩa |
|---|---|---|
| `gioi_tinh` | Nhãn | Giới |
| `nam`/`giai_doan` | Theo `theo` | Nhãn nhóm nếu yêu cầu |
| `nhom_benh` | Nhãn | Nhóm thành phần |
| `so_nam` | Cặp năm | Số sai phân hợp lệ |
| `dong_gop_nhom_benh` | DALY/100.000 dân | Tổng thay đổi của nhóm |
| `thay_doi_daly_tong` | DALY/100.000 dân | Tổng thay đổi DALY tổng trên cùng tập |
| `ty_le_dong_gop_nhom_benh` | Tỷ lệ | Tổng thay đổi nhóm chia tổng thay đổi chung |

Không có cặp hợp lệ: `so_nam = 0`, đóng góp thiếu.
Mẫu số gần 0: tỷ lệ thiếu, nhưng đóng góp tuyệt đối vẫn có thể bằng 0.

Tỷ lệ có thể âm hoặc vượt 1 do bù trừ.
Không lấy trung bình tỷ lệ của từng năm.

Tổng nhóm phải khớp DALY tổng trong dung sai;
không tự điều chỉnh dữ liệu để ép khớp.

### Hai phạm vi

- `ca_giai_doan`: mọi cặp năm hợp lệ trong phạm vi.
- `nam_tang_cham`: chỉ năm có `tang_cham_du_chi_tang = True`.

Phương thức `dong_gop_nam_tang_cham()` phục vụ cả JSON và hình 4:
- `theo=[]`: tổng hợp theo giới.
- `theo=["nam"]`: đóng góp từng năm.

Không lọc thêm `co_dong_thoi`.

Nếu không có năm được chọn, phương thức trả bảng rỗng đúng cột;
JSON vẫn tạo các khóa, dùng số năm 0 và giá trị `null`.

Với 24 năm đầy đủ có tối đa 23 cặp năm mỗi giới.
Con số đó không phải mặc định của phạm vi năm tăng chậm.

## 14. Bảng tổng hợp và hình

### Bảng CSV

| Tệp | Nhóm theo | Số dòng tham chiếu |
|---|---|---:|
| `b1_tong_hop_theo_gioi_nhom_benh.csv` | Giới, nhóm bệnh | 12 |
| `b2_tong_hop_theo_nam_gioi.csv` | Năm, giới | 72 |

Các tệp nằm trong `ket_qua/bang/`.

| Hậu tố | Ý nghĩa |
|---|---|
| `<cs>_trung_binh` | Trung bình |
| `<cs>_trung_vi` | Trung vị |
| `<cs>_do_lech_chuan` | Độ lệch chuẩn mẫu |
| `<cs>_nho_nhat` | Nhỏ nhất |
| `<cs>_lon_nhat` | Lớn nhất |
| `<cs>_so_quan_sat` | Số giá trị không thiếu sau bỏ lần lặp theo khóa chỉ tiêu trong nhóm |
| `so_dong` | Số dòng bảng nghiên cứu trong nhóm |

Khóa chỉ tiêu:
- Tuổi thọ: năm–giới.
- Chi: năm.
- DALY: năm–giới–nhóm bệnh.

Đây là kiểm soát lặp do ghép, không phải tuyên bố độc lập thống kê.

### Hình PNG

| Tệp | Nội dung |
|---|---|
| `h1_tuoi_tho.png` | Tuổi thọ và DALY tổng theo năm |
| `h2_chi_y_te_cong.png` | Mức chi toàn quốc và phần trăm thay đổi |
| `h3_nam_tang_cham.png` | Thay đổi tuổi thọ và năm được đánh dấu |
| `h4_dong_gop_nhom_benh.png` | Đóng góp từng năm được chọn |
| `h5_tuoi_tho_va_daly.png` | Đối chiếu thay đổi tuổi thọ và DALY |

Có 5 hình, không phải 4.

Hình 4 dùng cột nhóm thành phần và điểm DALY tổng.
Hình 5 chỉ dùng điểm có đủ ba thay đổi:
tuổi thọ, DALY và chi.

Nhãn năm được nối về tọa độ gốc; không làm tròn hoặc di chuyển điểm.
Hình không chứa kết luận, hệ số tương quan hay diễn giải nguyên nhân.

## 15. Tóm tắt JSON

### Khóa cấp ngoài

| Khóa | Ý nghĩa |
|---|---|
| `nhom`, `thanh_vien`, `cau_hoi` | Thông tin từ cấu hình |
| `nguon_du_lieu` | Nguồn thực tế đã nạp |
| `so_dong_tho`, `so_dong_sach` | Số dòng trước/sau làm sạch |
| `thong_ke_lam_sach` | Bốn bộ đếm |
| `ket_qua` | Kết quả phân tích |
| `hinh`, `bang` | Đường dẫn 5 PNG và 2 CSV |
| `seed` | Seed cấu hình |
| `phien_ban_python` | Phiên bản thực thi |
| `thoi_gian_chay_giay` | Tổng thời gian các giai đoạn |

### Khóa phân tích chung

`<gioi>` là `nam` hoặc `nu`.

| Khóa | Ý nghĩa |
|---|---|
| `so_dong_bang_nghien_cuu` | Số dòng bảng nghiên cứu |
| `chi_y_te_da_quy_ve_gia_co_dinh` | Có điều chỉnh giá |
| `co_so_gia_chi_y_te` | `gia_hien_hanh` hoặc `gia_co_dinh` |
| `phan_vi_tang_it` | Phân vị tuổi thọ |
| `phan_vi_nguong` | Bí danh cũ của phân vị tuổi thọ |
| `phan_vi_giam_it` | Phân vị mức giảm DALY |
| `tuoi_tho_dau_<gioi>`, `tuoi_tho_cuoi_<gioi>` | Tuổi thọ đầu/cuối chuỗi |
| `he_so_chi_y_te_cong_<gioi>` | Mức chi phân tích cuối chia đầu |
| `he_so_chi_y_te_cong_thuc_<gioi>` | Bí danh cũ, cùng giá trị với khóa trung tính |
| `daly_dau_<gioi>`, `daly_cuoi_<gioi>` | DALY tổng đầu/cuối |
| `cac_nam_tang_cham_<gioi>` | Năm được chọn có đủ ba thay đổi để đối chiếu |
| `so_nam_tang_cham_<gioi>` | Số năm trên |
| `cac_nam_co_dong_thoi_<gioi>` | Năm được chọn đồng thời DALY cải thiện chậm |
| `so_nam_co_dong_thoi_<gioi>` | Số năm đồng thời |
| `ty_le_dong_thoi_<gioi>` | Số năm đồng thời chia số năm được chọn đủ dữ liệu |
| `ty_le_daly_giam_it_nam_con_lai_<gioi>` | Tỷ lệ DALY cải thiện chậm ở nhóm năm còn lại |
| `thay_doi_daly_tb_nam_tang_cham_<gioi>` | Thay đổi DALY trung bình ở nhóm được chọn đủ dữ liệu |
| `thay_doi_daly_tb_nam_con_lai_<gioi>` | Thay đổi DALY trung bình ở nhóm còn lại đủ dữ liệu |
| `tuong_quan_<gioi>` | Pearson giữa thay đổi tuổi thọ và DALY trên tập đủ ba thay đổi |

Hệ số chi tiêu vẫn có giá trị khi dùng giá hiện hành.
Tên cũ có chữ `_thuc` không phải bằng chứng đã khử lạm phát.

### Đóng góp hai phạm vi

`<nhom>` là `truyen_nhiem`, `khong_lay` hoặc `chan_thuong`.

| Khóa | Ý nghĩa |
|---|---|
| `dong_gop_ca_giai_doan_<gioi>_<nhom>` | Tỷ lệ đóng góp toàn giai đoạn |
| `dong_gop_tuyet_doi_ca_giai_doan_<gioi>_<nhom>` | Đóng góp tuyệt đối toàn giai đoạn |
| `thay_doi_daly_tong_ca_giai_doan_<gioi>` | Tổng thay đổi DALY trên tập cặp năm toàn kỳ hợp lệ |
| `so_nam_du_du_lieu_dong_gop_<gioi>` | Số cặp năm toàn kỳ hợp lệ |
| `nhom_benh_dong_gop_lon_nhat_<gioi>` | Nhóm có tỷ lệ lớn nhất toàn kỳ |
| `dong_gop_nam_tang_cham_<gioi>_<nhom>` | Tỷ lệ đóng góp ở các năm được chọn đủ dữ liệu |
| `dong_gop_tuyet_doi_nam_tang_cham_<gioi>_<nhom>` | Đóng góp tuyệt đối ở tập năm đó |
| `thay_doi_daly_tong_nam_tang_cham_<gioi>` | Tổng thay đổi DALY tổng ở cùng tập năm |
| `so_nam_duoc_chon_dong_gop_<gioi>` | Số năm được đánh dấu trước kiểm tra đủ thành phần |
| `cac_nam_duoc_chon_dong_gop_<gioi>` | Danh sách năm được đánh dấu |
| `so_nam_du_du_lieu_dong_gop_nam_tang_cham_<gioi>` | Số năm được chọn thực sự đủ dữ liệu đóng góp |
| `cac_nam_du_du_lieu_dong_gop_nam_tang_cham_<gioi>` | Danh sách năm thực sự được dùng |
| `nhom_benh_dong_gop_lon_nhat_nam_tang_cham_<gioi>` | Nhóm có tỷ lệ đóng góp lớn nhất ở tập năm được chọn |

Không có dữ liệu thì các khóa giá trị vẫn tồn tại với `null`;
số năm bằng 0 và danh sách năm là chuỗi rỗng.

Đóng góp tuyệt đối có đơn vị DALY/100.000 dân.
Tỷ lệ lưu dạng số, nhân 100 khi viết phần trăm.

Không nhầm:
- Không có dữ liệu: đóng góp tuyệt đối `null`.
- Có dữ liệu nhưng thay đổi bằng 0: đóng góp tuyệt đối 0.
- Tổng thay đổi gần 0: tỷ lệ có thể `null` dù đóng góp tuyệt đối xác định.

Nhóm có tỷ lệ lớn nhất không tự động là nhóm làm giảm DALY mạnh nhất
trong mọi trường hợp, nhất là khi tổng DALY tăng hoặc có bù trừ trái dấu.