# TỪ ĐIỂN DỮ LIỆU

## 1. Cấu trúc dữ liệu

Bảng sạch là bảng bản ghi nguồn dạng dài, có cột `nguon`.

- GBD được giữ đầy đủ năm, nhóm tuổi, nguyên nhân và loại chỉ số.
- WHO được giữ đầy đủ các mã chỉ số trong tệp.
- Bảng chỉ số giá được nạp nếu nguồn đó có mặt.
- Bước làm sạch không giới hạn toàn bộ bảng về phạm vi câu hỏi nghiên cứu.
- Phần phân tích chọn phạm vi và ghép dữ liệu trong bộ nhớ.

Các cột không áp dụng cho một nguồn có thể để trống.
Không tính những ô đó như khuyết tật của nguồn khác.

CSV gốc không bị sửa.

## 2. Các cột chung

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `nguon` | Chuỗi | `gbd`, `who` hoặc `chi_so_gia`. |
| `nam` | Số nguyên có thể thiếu | Năm đã chuyển kiểu; không bị giới hạn về 2000–2023 ở bước làm sạch. |
| `nam_goc_nguon` | Theo đầu vào | Giá trị năm trước chuyển kiểu, dùng đối chiếu. |
| `gioi_tinh` | Chuỗi hoặc thiếu | Giới tính chuẩn hoá; WHO không phân giới có thể để thiếu. |

Các nhãn giới tính chuẩn là `nam`, `nu`, `chung`.
Nhãn khác được giữ để kiểm tra, không tự động xoá toàn bộ bản ghi.

## 3. Nhóm cột GBD

| Cột | Ý nghĩa |
|---|---|
| `ma_nhom_dan_so` | Mã nhóm dân số theo nguồn. |
| `ten_nhom_dan_so` | Tên nhóm dân số. |
| `ma_thuoc_do` | Mã thước đo. |
| `ten_thuoc_do` | Tên thước đo, quyết định ý nghĩa giá trị. |
| `ma_dia_diem` | Mã địa điểm. |
| `ten_dia_diem` | Tên địa điểm. |
| `ma_gioi_tinh` | Mã giới tính của GBD. |
| `ma_nhom_tuoi` | Mã nhóm tuổi. |
| `nhom_tuoi` | Tên nhóm tuổi, không chỉ gồm Age-standardized. |
| `ma_nhom_benh` | Mã nguyên nhân hoặc nhóm bệnh. |
| `nhom_benh` | Nhãn bệnh; nhãn đã biết được chuẩn hoá, nhãn khác được giữ. |
| `ma_loai_chi_so` | Mã loại chỉ số. |
| `loai_chi_so` | Ví dụ Number hoặc Rate. |
| `gia_tri_gbd` | Giá trị số GBD đã chuyển kiểu. |
| `can_duoi_gbd` | Cận dưới theo nguồn, có thể thiếu. |
| `can_tren_gbd` | Cận trên theo nguồn, có thể thiếu. |

Đơn vị của giá trị và các cận phụ thuộc thước đo, loại chỉ số và phạm vi tuổi.
Không mặc định tất cả dòng GBD là DALY chuẩn hoá tuổi trên 100.000 dân.

Các cột mã nhận diện không phải số đo để tính trung bình.

Không cộng dữ liệu Number với Rate hoặc cộng nhóm nguyên nhân cha với
các nhóm con chồng lặp.

## 4. Nhóm cột WHO

| Cột | Ý nghĩa |
|---|---|
| `ma_chi_so_who` | Mã chỉ số WHO, giữ mọi mã trong nguồn. |
| `ten_chi_so_who` | Tên chỉ số. |
| `duong_dan_chi_so` | URL mô tả chỉ số. |
| `nam_bat_dau` | Đầu kỳ báo cáo theo nguồn. |
| `nam_ket_thuc` | Cuối kỳ báo cáo theo nguồn. |
| `ma_khu_vuc` | Mã khu vực WHO. |
| `ten_khu_vuc` | Tên khu vực. |
| `ma_quoc_gia` | Mã quốc gia. |
| `ten_quoc_gia` | Tên quốc gia. |
| `loai_chieu` | Loại chiều phân tách, không chỉ có giới tính. |
| `ma_chieu` | Mã của chiều phân tách. |
| `ten_chieu` | Tên của chiều phân tách. |
| `gia_tri_so_who` | Numeric sau xử lý, có thể thiếu. |
| `gia_tri_chuoi_who` | Value được giữ để bổ sung số hoặc đối chiếu. |
| `can_duoi_who` | Cận dưới từ Low, có thể thiếu. |
| `can_tren_who` | Cận trên từ High, có thể thiếu. |

Đơn vị phụ thuộc từng mã chỉ số.
Không lấy trung bình chung `gia_tri_so_who` giữa các chỉ số khác đơn vị.

WHO có thể có nội dung chữ, khoảng hoặc biểu diễn khác trong Value.
Không mặc định mọi Numeric trống đều là lỗi phải điền.

Khi Numeric không dùng được, chương trình thử đọc số trước dấu `[` trong Value.
Nếu không đọc được, Value vẫn được giữ, không tự xoá hàng.

## 5. Các cột giữ giá trị trước chuyển kiểu

Khi có cột nguồn tương ứng, chương trình giữ:

- `gia_tri_gbd_goc`
- `can_duoi_gbd_goc`
- `can_tren_gbd_goc`
- `gia_tri_so_who_goc`
- `can_duoi_who_goc`
- `can_tren_who_goc`
- `chi_so_gia_goc`, nếu có bảng giá

Đây là giá trị trước bước chuyển số của chương trình.
Không thay thế việc giữ nguyên các CSV gốc.

## 6. Chỉ số giá tùy chọn

`chi_so_gia` là chỉ số giá từ nguồn ngoài, được chuyển thành số hữu hạn dương
hoặc để thiếu khi không hợp lệ.

Có bảng giá không tự động có nghĩa chi tiêu đã được quy đổi.
Phải kiểm tra đơn vị tiền tệ, nguồn chỉ số và phương pháp trước khi bật
`dieu_chinh_gia`.

## 7. Nhận diện trùng

Chương trình tạo bản so sánh tạm:

1. Chuẩn bị khoảng trắng và ký hiệu thiếu.
2. Áp dụng bảng chuẩn hoá danh mục.
3. Không phân biệt hoa/thường tại các cột được khai báo trong:
   `nguon.<ten>.cot_so_sanh_khong_phan_biet_hoa_thuong`.
4. So sánh toàn bộ bản ghi trên bản so sánh đó.
5. Giữ bản đầu tiên, loại bản sao thừa.

Không tự chuyển toàn bộ URL, mã tự do hoặc Value thành chữ thường.
Khác năm, tuổi, mã nhận diện hoặc giá trị đo lường không tự được coi là trùng.

Việc xác định trùng còn phụ thuộc bản xuất có đủ các chiều quan sát hay không.

## 8. Chính sách giá trị thiếu

- Không dùng dropna trên toàn bộ bảng.
- Không tự điền mean, median hoặc 0.
- Cận bất định thiếu được giữ.
- Năm không đọc được để thiếu, giữ giá trị năm gốc.
- Các hàng chưa đủ khóa được giữ để đối chiếu; không mặc định dùng cho phân tích.
- Bảng khảo sát trong notebook giải thích tỷ lệ và cơ sở chọn phương pháp.

## 9. Bốn thống kê làm sạch

| Khóa | Đơn vị | Ý nghĩa |
|---|---|---|
| `gia_tri_thieu` | Ô | Thiếu được ghi nhận theo các cột và quy tắc của từng nguồn. |
| `ban_ghi_trung` | Dòng | Bản sao thừa bị loại sau chuẩn bị chuỗi và chuẩn hoá bảng so sánh. |
| `kieu_sai` | Ô | Giá trị không chuyển được hợp lệ hoặc vi phạm miền số đang kiểm tra. |
| `danh_muc_chuan_hoa` | Ô | Giá trị danh mục được thay đổi hoặc bổ sung khi chuẩn hoá. |

Không cộng bốn số này thành một tổng lỗi hoặc dùng làm bốn phần của một
biểu đồ tròn vì khác đơn vị và có thể chồng lặp.

`gia_tri_thieu` không phải số ô đã được điền.

## 10. Bảng nghiên cứu và kết quả phân tích

Phần phân tích mới chọn năm, thước đo, tuổi, nhóm bệnh và chỉ số WHO.

Các cột nghiên cứu chính:

| Cột | Đơn vị |
|---|---|
| `tuoi_tho` | Năm |
| `tuoi_tho_khoe_manh` | Năm, nếu có chỉ số |
| `chi_y_te_cong_binh_quan_usd` | US$/người, giá hiện hành |
| `chi_y_te_binh_quan_usd` | US$/người, giá hiện hành, nếu có chỉ số |
| `daly_chuan_hoa_tuoi` | DALY trên 100.000 dân, sau khi đã chọn đúng dữ liệu |

Tuổi thọ lặp trên các dòng nhóm bệnh; chi tiêu chung lặp theo giới và nhóm bệnh.
Không coi các bản sao đó là quan sát độc lập.

Khi tổng hợp không theo nhóm bệnh, DALY lấy dòng `tat_ca`.
Không lấy trung bình `tat_ca` với ba nhóm thành phần.

## 11. Đóng góp nhóm bệnh

Chỉ sử dụng cặp năm liên tiếp có đủ:
- Tất cả nhóm bệnh thành phần được khai báo.
- DALY tổng.
- Cả năm trước và năm hiện tại.

Các nhóm dùng cùng tập năm.

| Cột kết quả | Ý nghĩa |
|---|---|
| `so_nam` | Số sai phân năm hợp lệ được sử dụng. |
| `dong_gop_nhom_benh` | Tổng thay đổi DALY của nhóm trên tập năm hợp lệ. |
| `thay_doi_daly_tong` | Thay đổi DALY tổng trên cùng tập năm. |
| `ty_le_dong_gop_nhom_benh` | Đóng góp của nhóm chia thay đổi DALY tổng; thiếu khi mẫu số gần 0. |

Giai đoạn được gán theo năm kết thúc của sai phân.
Không có cặp năm hợp lệ thì `so_nam = 0`, nhưng đóng góp để thiếu, không bằng 0.

Tổng thành phần phải khớp tổng DALY trong dung sai số học đã cấu hình.
Không tự điều chỉnh một nhóm để ép tổng khớp.
