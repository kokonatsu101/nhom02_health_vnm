# Chi y tế công, tuổi thọ và gánh nặng bệnh tật tại Việt Nam, 2000–2023
<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
Đồ án cuối kỳ học phần **MTH10605 — Python cho Khoa học Dữ liệu**.

**Nhóm:** 02  
**Thành viên:** 24110106, 24110014, 24110016, 24110043.

- Phân công chi tiết: [PHAN_CONG.md](PHAN_CONG.md).
- Từ điển dữ liệu: [tai_lieu/tu_dien_du_lieu.md](tai_lieu/tu_dien_du_lieu.md).
- Khảo sát ban đầu: [notebooks/1.0-khao-sat-ban-dau.ipynb](notebooks/1.0-khao-sat-ban-dau.ipynb).

<<<<<<< Updated upstream
Chương trình tổ chức bằng lớp, thực hiện nạp dữ liệu, làm sạch,
chuẩn bị bảng nghiên cứu, phân tích và xuất bảng, biểu đồ, tệp tóm tắt.

Các số liệu về quy mô và làm sạch trong tài liệu này là mốc kết quả
nhóm đã ghi nhận. Khi thay đổi dữ liệu hoặc cấu hình, cần chạy lại
và cập nhật tài liệu theo cùng một phiên bản kết quả.
=======
Chương trình tổ chức bằng lớp, thực hiện nạp dữ liệu, làm sạch, chuẩn bị bảng nghiên cứu, phân tích và xuất bảng, biểu đồ, tệp tóm tắt.

Các số liệu về quy mô và làm sạch trong tài liệu này là mốc kết quả nhóm đã ghi nhận. Khi thay đổi dữ liệu hoặc cấu hình, cần chạy lại và cập nhật tài liệu theo cùng một phiên bản kết quả.
>>>>>>> Stashed changes

## Cau hoi phan tich

> Trong giai đoạn 2000–2023, ở những năm tuổi thọ của người Việt tăng chậm
> dù chi tiêu của chính phủ cho y tế bình quân mỗi người tăng lên,
> thì gánh nặng bệnh tật (DALY, chuẩn hóa theo tuổi) có giảm chậm
> tương ứng hay không, và mỗi nhóm bệnh đóng góp bao nhiêu vào
> sự thay đổi đó ở nam và ở nữ?

### Phạm vi và quy ước

- Phạm vi thời gian hiện tại: 2000–2023.
- Phân tích thay đổi và biểu đồ theo giới: nam và nữ.
- Tuổi thọ: WHO `WHOSIS_000001`.
- Chi y tế công bình quân đầu người:
  WHO `GHED_GGHE-D_pc_US_SHA2011`.
- DALY: GBD, nhóm tuổi `Age-standardized`, loại chỉ số `Rate`.
- Chi tiêu là chỉ tiêu toàn quốc theo năm, không tách nam/nữ.
- `dieu_chinh_gia: false`: chi tiêu đang dùng US$ giá hiện hành,
  chưa điều chỉnh lạm phát.

Với mỗi giới, chương trình tính:

1. Thay đổi tuổi thọ: mức năm hiện tại trừ mức năm trước.
2. Mức giảm DALY: đối dấu của thay đổi DALY.
3. Ngưỡng tuổi thọ tăng chậm: phân vị `phan_vi_tang_it`
   của thay đổi tuổi thọ.
4. Ngưỡng DALY giảm chậm: phân vị `phan_vi_giam_it`
   của mức giảm DALY.

Hai phân vị hiện được cấu hình bằng `0.25` và tính riêng theo giới.

Năm được chọn phải đồng thời có:
- Thay đổi tuổi thọ không vượt ngưỡng.
- Chi y tế công tăng so với năm trước.

DALY tăng cũng được xếp vào nhóm DALY cải thiện chậm.
Các quy ước này phục vụ mô tả dữ liệu, không phải ngưỡng đánh giá y khoa.

Chỉ tính thay đổi giữa hai năm liên tiếp.
<<<<<<< Updated upstream
Với cách chọn phạm vi hiện tại, năm 2000 không sử dụng năm 1999 làm năm nền,
nên thay đổi của năm đầu được để thiếu, không điền bằng 0.
=======
Với cách chọn phạm vi hiện tại, năm 2000 không sử dụng năm 1999 làm năm nền, nên thay đổi của năm đầu được để thiếu, không điền bằng 0.
>>>>>>> Stashed changes

## Nguon du lieu

### Hai nguồn chính

| Nguồn | Đường dẫn tải hoặc thông tin bản xuất cụ thể | Ngày tải | Giấy phép/điều khoản sử dụng |
|---|---|---|---|
| **GBD** | Global Burden of Disease Results Tool (IHME VizHub)<br>URL: `https://vizhub.healthdata.org/gbd-results/` | 27/11/2026 | **IHME Terms and Conditions** (Miễn phí cho mục đích phi thương mại, nghiên cứu & giáo dục)<br>Link: `https://www.healthdata.org/about/terms-and-conditions` |
| **WHO** | Humanitarian Data Exchange (HDX) – *WHO Indicators for Viet Nam*<br>URL: `https://data.humdata.org/dataset/who-data-for-vnm`<br>(Tệp: `health_indicators_vnm.csv`, 10.6 MB) | 16/11/2026 | **Creative Commons Attribution 4.0 International (CC BY 4.0)**<br>Link: `https://docs.humdata.org/about/data-licenses` |

Các trang tham chiếu không thay thế thông tin về chính bản xuất
đang được sử dụng. Nếu tải lại, cần đối chiếu đúng cấu trúc,
phiên bản và phạm vi dữ liệu.

### Các mức dữ liệu

| Mức dữ liệu | Quy mô đã ghi nhận | Vai trò |
|---|---:|---|
| Bảng sau nạp | 51.431 dòng × 35 cột | Nối toàn bộ bản ghi GBD và WHO, thêm cột `nguon` |
| Bảng sạch | 50.804 dòng × 42 cột | Chuẩn hóa, xử lý số và loại bản sao; giữ phạm vi nguồn |
| Bảng nghiên cứu | 288 dòng × 8 cột | Chọn 24 năm × 3 giới × 4 nhóm nguyên nhân rồi ghép chỉ tiêu trong bộ nhớ |

Bảng nghiên cứu có thể chứa `chung` để tổng hợp, trong khi
phân tích thay đổi và hình theo giới sử dụng `nam`, `nu`
theo cấu hình.

<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
### Bảo quản dữ liệu

- Không sửa CSV nguồn bằng tay.
- Không loại trước năm, nhóm tuổi hoặc mã chỉ tiêu ở bước nạp.
- Không coi các cột không áp dụng cho một nguồn là dữ liệu thiếu của nguồn đó.
- Notebook đọc nguồn để khảo sát, không ghi dữ liệu sạch.
- Các tệp trung gian và kết quả được sinh từ chương trình.
- Dữ liệu, môi trường ảo và kết quả sinh tự động được quản lý theo
  `.gitignore`.

## Cach chay

### 1. Chuẩn bị dữ liệu

Mở PowerShell tại thư mục gốc dự án.
<<<<<<< Updated upstream
=======
**Cách nhanh:** tải cả hai tệp CSV đúng phiên bản nhóm đã dùng tại
https://drive.google.com/drive/folders/1ILnJkPtcwqSPiiCEIR1UbV91Vgd1c0IN
rồi đặt vào `data/raw/` như sơ đồ bên dưới.
>>>>>>> Stashed changes

Đặt hai CSV nguồn vào:

```text
data/raw/
├── IHME-GBD_2023_DATA-5f64631d-1.csv
└── health_indicators_vnm.csv
```

### 2. Tạo môi trường và cài thư viện

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
<<<<<<< Updated upstream
.\.venv\Scripts\python.exe -m pip install matplotlib==3.11.2 pytest==9.2.0
=======
>>>>>>> Stashed changes
```

Các lệnh gọi trực tiếp Python của môi trường ảo,
không cần kích hoạt môi trường bằng PowerShell.

### 3. Chạy toàn bộ

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Kết quả thành công:

```text
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```

### 4. Chạy từng giai đoạn

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan nap --cau-hinh cau_hinh.yaml
.\.venv\Scripts\python.exe chay.py --giai-doan lam-sach --cau-hinh cau_hinh.yaml
.\.venv\Scripts\python.exe chay.py --giai-doan phan-tich --cau-hinh cau_hinh.yaml
.\.venv\Scripts\python.exe chay.py --giai-doan bieu-do --cau-hinh cau_hinh.yaml
```

Chạy theo thứ tự khi chưa có kết quả trung gian.

Sau khi thay đổi dữ liệu, cấu hình hoặc cấu trúc bảng trung gian,
nên chạy lại `tat-ca`. Chương trình có kiểm tra mã băm cấu hình
trong trạng thái chạy.

### 5. Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Xem chi tiết khi có lỗi:

```powershell
.\.venv\Scripts\python.exe -m pytest -v --tb=short
```

Kiểm thử dùng dữ liệu mẫu và thư mục tạm, gồm:

- Cấu hình và danh sách 5 hình.
<<<<<<< Updated upstream
- Nạp đủ dữ liệu, không lọc hoặc loại trùng sớm.
=======
- `nap_du_lieu`: nạp đủ hai nguồn, nhận một thư mục hoặc một tệp CSV,
  không lọc, không loại trùng sớm, không ghi tệp; bảng rỗng, thiếu cột,
  cột toàn thiếu.
>>>>>>> Stashed changes
- Làm sạch không sửa đầu vào và không ghi tệp.
- Duplicate có kiểm soát đối với danh mục.
- Không đổi thường tùy tiện mã chỉ tiêu hoặc URL.
- Không tính sai phân qua năm thiếu.
- Không đếm lặp chỉ tiêu do ghép nhiều nhóm bệnh.
- Kiểm tra tổng DALY và đóng góp các nhóm.
- Kiểm tra 5 PNG và dữ liệu dùng vẽ.

### 6. Notebook khảo sát ban đầu

Mở:

```text
notebooks/1.0-khao-sat-ban-dau.ipynb
```

Chọn kernel của môi trường dự án và chạy
**Restart Kernel → Run All**.

Notebook hiện đọc trực tiếp hai CSV nguồn, không cần chạy `chay.py` trước.

Nội dung notebook:
- Thông tin cơ bản của dữ liệu.
- Thống kê chung hai nguồn bằng số lượng và tỷ lệ.
- Missing/NA, duplicate, số/năm không hợp lệ, biến thể danh mục.
- Bản ghi minh họa và cơ sở lựa chọn chính sách làm sạch.

### 7. Nhật ký

```powershell
Get-Content .\ket_qua\nhat_ky.log -Tail 60
```

Nếu Python đang gọi bằng `py` đã có đủ thư viện,
có thể thay `.\.venv\Scripts\python.exe` bằng `py`.

## Cau truc thu muc

```text
.
├── .gitignore
├── cau_hinh.yaml
├── chay.py
├── PHAN_CONG.md
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── health_indicators_vnm.csv
│   │   └── IHME-GBD_2023_DATA-5f64631d-1.csv
│   ├── external/
│   │   └── chi_so_gia.csv                  # Tùy chọn
│   ├── interim/
│   │   ├── du_lieu_tho.csv
│   │   └── trang_thai_chay.json
│   └── processed/
│       └── du_lieu_sach.csv
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
├── src/
│   └── chi_tieu_y_te/
│       ├── __init__.py
│       ├── bieu_do.py
│       ├── cau_hinh.py
│       ├── lam_sach.py
│       ├── lop_co_so.py
│       ├── nap.py
│       └── phan_tich.py
├── tests/
│   ├── conftest.py
│   ├── test_bieu_do.py
│   ├── test_cau_hinh.py
│   ├── test_lam_sach.py
│   ├── test_nap.py
│   ├── test_phan_tich.py
│   └── du_lieu_mau/
│       ├── lam_sach_mau.csv
│       └── phan_tich_mau.csv
├── ket_qua/
│   ├── nhat_ky.log
│   ├── tom_tat.json
│   ├── bang/
│   │   ├── b1_tong_hop_theo_gioi_nhom_benh.csv
│   │   └── b2_tong_hop_theo_nam_gioi.csv
│   └── hinh/
│       ├── h1_tuoi_tho.png
│       ├── h2_chi_y_te_cong.png
│       ├── h3_nam_tang_cham.png
│       ├── h4_dong_gop_nhom_benh.png
│       └── h5_tuoi_tho_va_daly.png
└── tai_lieu/
    ├── tu_dien_du_lieu.md
<<<<<<< Updated upstream
    ├── BAO_CAO.pdf                         # Sản phẩm bàn giao
    └── SLIDE.pdf                          # Sản phẩm bàn giao
=======
    ├── BAO_CAO.pdf                         
    └── SLIDE.pdf                          
>>>>>>> Stashed changes
```

Luồng chương trình:

```text
CSV nguồn
→ nạp đầy đủ và nối bản ghi có cột nguon
→ bảng thô
→ làm sạch theo nguồn
→ bảng sạch đầy đủ
→ chọn và ghép bảng nghiên cứu trong bộ nhớ
→ phân tích
→ bảng CSV, 5 hình PNG và tom_tat.json
```

### Phụ trách các thành phần

| MSSV | Phần phụ trách |
|---|---|
| 24110106 | Cấu hình, ngoại lệ, điều phối, YAML, fixture dùng chung, test cấu hình và phân công |
| 24110014 | Phân tích, biểu đồ, test phân tích và test biểu đồ |
| 24110016 | Nạp dữ liệu, test nạp, notebook khảo sát và README |
| 24110043 | Làm sạch, test làm sạch và từ điển dữ liệu |

Họ tên và số commit thực tế được ghi trong `PHAN_CONG.md`.

<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
## Danh sach lop

| Tên lớp | Tệp | Trách nhiệm |
|---|---|---|
| `CauHinh` | `cau_hinh.py` | Đọc, kiểm tra và cung cấp cấu hình. |
| `NapDuLieuBase` | `nap.py` | Giao diện trừu tượng và thao tác đọc CSV dùng chung. |
| `NapGBDCSV` | `nap.py` | Nạp đầy đủ GBD và gắn nguồn. |
| `NapWHOCSV` | `nap.py` | Nạp đầy đủ WHO và giữ nội dung dạng chữ. |
| `NapChiSoGiaCSV` | `nap.py` | Nạp chỉ số giá tùy chọn. |
| `GhepNguon` | `nap.py` | Chứa các bộ nạp và nối bản ghi nguồn. |
| `LamSachNguon` | `lam_sach.py` | Giao diện trừu tượng và khuôn làm sạch nguồn. |
| `LamSachGBD` | `lam_sach.py` | Chuẩn hóa GBD và các trường số. |
| `LamSachWHO` | `lam_sach.py` | Chuẩn hóa WHO, bổ sung số từ Value. |
| `QuyTrinhLamSach` | `lam_sach.py` | Điều phối, loại bản sao và thống kê thao tác. |
| `ChuanBiPhanTich` | `phan_tich.py` | Chọn phạm vi và ghép bảng nghiên cứu. |
<<<<<<< Updated upstream
| `ThamSoPhanTich` | `phan_tich.py` | Lưu và kiểm tra tham số, gồm hai phân vị. |
=======
| `ThamSoPhanTich` | `phan_tich.py` | Lưu tham số phân tích lấy từ cấu hình và kiểm tra hai phân vị nằm trong (0, 1). |
>>>>>>> Stashed changes
| `PhanTichChiYTe` | `phan_tich.py` | Tổng hợp, tính thay đổi, đánh dấu và phân rã đóng góp. |
| `VeBieuDo` | `bieu_do.py` | Tạo và lưu 5 PNG từ kết quả phân tích. |
| `DieuPhoi` | `chay.py` | Điều phối, ghi tệp và quản lý trạng thái chạy. |
| `LoiDuAn` | `lop_co_so.py` | Ngoại lệ gốc kèm thông tin tệp và cột. |
| `NguonDuLieuError` | `lop_co_so.py` | Báo lỗi nguồn hoặc tệp dữ liệu. |
| `CauHinhError` | `lop_co_so.py` | Báo cấu hình không hợp lệ. |
| `ThieuCotError` | `lop_co_so.py` | Báo thiếu cột. |
| `BangRongError` | `lop_co_so.py` | Báo bảng không có bản ghi. |
| `CotRongError` | `lop_co_so.py` | Báo cột bắt buộc toàn thiếu. |

Ngoại trừ `chay.py`, các tệp mã ở bảng trên nằm trong
`src/chi_tieu_y_te/`.

Các quan hệ chính:
- Ba bộ nạp kế thừa `NapDuLieuBase`.
- Hai bộ làm sạch kế thừa `LamSachNguon`.
- `GhepNguon` chứa bộ nạp; `QuyTrinhLamSach` chứa bộ làm sạch.
- `VeBieuDo` nhận và sử dụng `PhanTichChiYTe`.
<<<<<<< Updated upstream
- Các lớp có `__repr__`, `PhanTichChiYTe` có `__len__`,
=======
- Các lớp xử lý đều có `__repr__` (`ThamSoPhanTich` dùng `__repr__`
  do `dataclass` sinh), `LoiDuAn` có `__str__` kèm tệp và cột,
  `PhanTichChiYTe` có `__len__`,
>>>>>>> Stashed changes
  cùng các `property`, `classmethod`, `staticmethod` phù hợp.

### Sáu hàm công khai

```python
nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame
lam_sach(df: pd.DataFrame) -> pd.DataFrame
thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]
tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame
tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]
ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]
```

Các hàm được xuất qua `__init__.py` và là lớp vỏ gọi đối tượng xử lý.
<<<<<<< Updated upstream
=======
`nap_du_lieu` nhận thư mục `data/raw` (nạp mọi nguồn khai báo trong
`cau_hinh.yaml`) hoặc một tệp CSV (nhận diện nguồn theo tên cột).
>>>>>>> Stashed changes

## Quyet dinh lam sach du lieu

Mốc dữ liệu đã ghi nhận: 51.431 dòng đầu vào, 50.804 dòng sạch;
627 bản sao thừa bị loại, khoảng 1,22% toàn bộ dữ liệu
hoặc 1,85% số dòng WHO.

| Tình huống và bằng chứng | Cách xử lý | Lý do |
|---|---|---|
| 627 bản sao thừa thuộc WHO | So sánh toàn bộ bản ghi sau chuẩn hóa được phép, giữ bản đầu. | Tránh đếm lặp. |
| Ô rỗng và ký hiệu trong `gia_tri_thieu` | Cắt khoảng trắng và chuyển ký hiệu được khai báo thành thiếu. | Thống nhất cách biểu diễn. |
| Numeric WHO có 2.762 ô thiếu, khoảng 8,15% WHO | Ưu tiên Numeric; thử đọc số từ Value khi trường số chưa dùng được. | Khôi phục thông tin nguồn, không coi toàn bộ 2.762 ô là đã điền. |
| Value dạng chữ/khoảng hoặc chưa đọc được số | Giữ nội dung và bản ghi. | Không phải mọi chỉ tiêu là một số đơn. |
| Hai cận WHO thiếu 16.718 ô mỗi cột | Giữ thiếu, không xóa hàng chỉ vì thiếu cận. | Giá trị chính vẫn có thể dùng. |
| Số/năm không hợp lệ nếu phát hiện; mốc hiện tại ghi nhận 0 ô | Chuyển thành thiếu và giữ thông tin trước chuyển kiểu. | Không tự đoán số đo. |
| 56.699 ô bị đổi/bổ sung khi chuẩn hóa | Ánh xạ giới, nhóm bệnh và nhãn đã biết; WHO chỉ suy giới khi chiều là SEX. | Thống nhất liên nguồn, không phải số lỗi của nhà cung cấp. |
| Dữ liệu ngoài phạm vi nghiên cứu | Giữ trong bảng sạch; chọn ở phần phân tích. | Ngoài phạm vi không đồng nghĩa sai. |
| Giá trị thiếu theo năm | Không điền mean, median, 0; không nội suy. | Tránh tạo thay đổi và ngưỡng giả. |
| Chuỗi nghi mã hóa hoặc ký hiệu chưa khai báo | Gắn cờ khảo sát, chưa tự sửa toàn bộ. | Không khẳng định đã xử lý trường hợp code chưa hỗ trợ. |

Dấu `—` chưa có trong danh sách ký hiệu thiếu hiện tại.
Không tự chuyển mã chỉ tiêu, URL hoặc Value thành chữ thường.

### Bốn thống kê làm sạch

| Khóa | Giá trị tham chiếu | Đơn vị |
|---|---:|---|
| `gia_tri_thieu` | 27.807 | Ô theo chính sách đếm |
| `ban_ghi_trung` | 627 | Dòng |
| `kieu_sai` | 0 | Ô |
| `danh_muc_chuan_hoa` | 56.699 | Ô |

Không cộng chúng thành tổng lỗi hoặc bốn phần của biểu đồ tròn.
`gia_tri_thieu` không phải số ô đã điền.
Chuyển nhãn liên nguồn không tự chứng minh nguồn có lỗi danh mục.

Notebook cung cấp bằng chứng khảo sát, không chạy lại làm sạch.
Ba loại khuyết tật đã xử lý, theo thống kê làm sạch ở bảng trên:
giá trị thiếu (27.807 ô), bản ghi trùng (627 dòng) và danh mục chưa
thống nhất giữa hai nguồn (56.699 ô, ví dụ `SEX_MLE` và `Male` cùng
thành `nam`). Khoảng trắng thừa trong tên chỉ tiêu WHO mới được
ghi nhận ở khảo sát, chưa được sửa trong bảng sạch.

## Ket qua chinh

Các số liệu dưới đây lấy từ `ket_qua/tom_tat.json` của lần chạy cuối
(`chay.py --giai-doan tat-ca`), với chi y tế công theo US$ giá hiện hành.
Tỷ lệ trong JSON được nhân 100 khi trình bày bằng phần trăm.

### Kết quả chính theo giới

| Chỉ tiêu | Nam | Nữ | Khóa JSON |
<<<<<<< Updated upstream
|---|---|---|---|
=======
|---|---:|---:|---|
>>>>>>> Stashed changes
| Tuổi thọ năm 2000 | 68,2 năm | 76,7 năm | `tuoi_tho_dau_<gioi>` |
| Tuổi thọ năm 2023 | 70,1 năm | 78,5 năm | `tuoi_tho_cuoi_<gioi>` |
| DALY năm 2000 | 41.343,6 | 27.883,0 | `daly_dau_<gioi>` |
| DALY năm 2023 | 32.623,7 | 22.725,4 | `daly_cuoi_<gioi>` |
| Các năm được chọn có đủ dữ liệu đối chiếu | 2003, 2004, 2008, 2009, 2021, 2022 | 2003, 2010, 2015, 2021, 2022 | `cac_nam_tang_cham_<gioi>` |
| Số năm được chọn có đủ dữ liệu đối chiếu | 6 | 5 | `so_nam_tang_cham_<gioi>` |
| Các năm đồng thời DALY cải thiện chậm | 2009, 2021 | 2015, 2021 | `cac_nam_co_dong_thoi_<gioi>` |
| Số năm đồng thời | 2 | 2 | `so_nam_co_dong_thoi_<gioi>` |
| Tỷ lệ đồng thời | 33,33% | 40,00% | `ty_le_dong_thoi_<gioi>` |
| Thay đổi DALY trung bình ở các năm được chọn | −259,4263 | −112,9775 | `thay_doi_daly_tb_nam_tang_cham_<gioi>` |
| Thay đổi DALY trung bình ở các năm còn lại đủ dữ liệu | −421,3743 | −255,1541 | `thay_doi_daly_tb_nam_con_lai_<gioi>` |
| Tỷ lệ năm DALY cải thiện chậm trong các năm còn lại | 23,53% | 22,22% | `ty_le_daly_giam_it_nam_con_lai_<gioi>` |
| Tương quan thay đổi tuổi thọ và thay đổi DALY | −0,0456 | −0,3540 | `tuong_quan_<gioi>` |

DALY tính theo DALY trên 100.000 dân, chuẩn hóa theo tuổi.
<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
Ở cả hai giới, nhóm năm được chọn có mức giảm DALY trung bình nhỏ hơn
nhóm năm còn lại. Tuy nhiên, sự đồng thời theo ngưỡng không xuất hiện
ở mọi năm được chọn.

Hệ số chi y tế công cuối/đầu kỳ là 10,0961 theo giá hiện hành,
không phải mức tăng đã khử lạm phát.
<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes
Khóa JSON: `he_so_chi_y_te_cong_thuc_<gioi>`; phải đọc cùng
`co_so_gia_chi_y_te` (hiện là `gia_hien_hanh`).

### Đóng góp ở các năm được chọn

| Nhóm bệnh | Nam | Nữ | Khóa tỷ lệ |
|---|---:|---:|---|
| Truyền nhiễm, mẹ–sơ sinh, dinh dưỡng | 26,58% | 62,96% | `dong_gop_nam_tang_cham_<gioi>_truyen_nhiem` |
| Không lây nhiễm | 29,93% | 14,49% | `dong_gop_nam_tang_cham_<gioi>_khong_lay` |
| Chấn thương | 43,49% | 22,55% | `dong_gop_nam_tang_cham_<gioi>_chan_thuong` |
| Nhóm đóng góp lớn nhất | Chấn thương | Truyền nhiễm | `nhom_benh_dong_gop_lon_nhat_nam_tang_cham_<gioi>` |
| Số năm dùng để tính | 6 | 5 | `so_nam_du_du_lieu_dong_gop_nam_tang_cham_<gioi>` |

Chấn thương có tỷ lệ đóng góp lớn nhất ở nam;
nhóm truyền nhiễm, mẹ–sơ sinh, dinh dưỡng lớn nhất ở nữ.

Không thay bảng này bằng tỷ lệ toàn giai đoạn:
trên toàn giai đoạn, tỷ lệ nhóm truyền nhiễm là 56,37% ở nam
và 81,59% ở nữ (khóa `dong_gop_ca_giai_doan_<gioi>_<nhom>`,
`nhom_benh_dong_gop_lon_nhat_<gioi>`, tính trên 23 cặp năm mỗi giới).

Các năm được chọn có 2021 (DALY tăng) và 2022 (DALY giảm mạnh),
nên tổng thay đổi có bù trừ giữa các năm. Mức đóng góp theo từng năm
được thể hiện ở hình 4.

### Năm hình

| Tệp | Nội dung |
|---|---|
| `h1_tuoi_tho.png` | Tuổi thọ và DALY tổng theo năm, hai ô riêng |
| `h2_chi_y_te_cong.png` | Chi toàn quốc và phần trăm thay đổi theo năm |
| `h3_nam_tang_cham.png` | Thay đổi tuổi thọ và các năm được đánh dấu |
| `h4_dong_gop_nhom_benh.png` | Đóng góp theo từng năm được chọn |
| `h5_tuoi_tho_va_daly.png` | Đối chiếu thay đổi tuổi thọ và DALY |

Hình 4 dùng cùng tập năm được chọn với JSON (`tang_cham_du_chi_tang`).
Hình chỉ chứa tiêu đề, trục, đơn vị, chú giải và nhãn năm;
nhận xét và kết luận được viết trong báo cáo.

### Giới hạn

- Đây là phân tích mô tả, không chứng minh quan hệ nhân quả.
- Không kết luận nguyên nhân biến động chỉ từ DALY tổng.
- Chi tiêu giá hiện hành chịu ảnh hưởng của lạm phát và tỷ giá.
- Các nhóm dùng cùng tập cặp năm đủ dữ liệu.
- Tỷ lệ đóng góp có thể âm hoặc vượt 100% do bù trừ.
- Không có dữ liệu thì dùng `null`, không tự đổi thành 0.
- Tỷ lệ trong JSON cần nhân 100 để trình bày bằng phần trăm.

## Moi truong

| Thành phần | Thông tin |
|---|---|
| Hệ điều hành | Windows, chạy bằng PowerShell |
| Python | 3.12.3 |
<<<<<<< Updated upstream
| Thư viện | numpy 2.5.5, pandas 3.1.2, PyYAML 6.0.4, theo `requirements.txt`; matplotlib 3.11.2 và pytest 9.2.0 cài thêm ở mục `Cach chay` |
=======
| Thư viện | numpy 2.5.5, pandas 3.1.2, PyYAML 6.0.4, matplotlib 3.11.2, pytest 9.2.0 và các gói phụ thuộc, ghim trong `requirements.txt` (sinh bằng `pip freeze`) |
>>>>>>> Stashed changes
| Notebook | Cần thêm kernel Jupyter (`pip install ipykernel`) nếu chưa có |
| Seed mặc định | 2026, lấy từ `cau_hinh.yaml` |

Kiểm tra môi trường thực tế:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -c "import platform; print(platform.platform())"
.\.venv\Scripts\python.exe -m pip freeze
```
Phiên bản Python và thời gian chạy thực tế được ghi trong `tom_tat.json`.
