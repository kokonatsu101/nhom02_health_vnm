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