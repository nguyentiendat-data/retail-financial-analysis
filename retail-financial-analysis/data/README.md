> **Bản nháp:** `data/input/financials.csv` hiện đã có số liệu 2021–2025 của MWG, FRT, PNJ đọc từ nguồn tổng hợp. Xem `docs/nguon_so_lieu.md` để biết nguồn và các chỗ cần đối chiếu với BCTC gốc.

# Cách nhập dữ liệu

File mẫu: `data/input/financials_template.csv`. Sao chép thành `data/input/financials.csv` rồi điền số.
Mỗi dòng là một công ty trong một năm tài chính.

## Quy ước (đọc trước khi nhập)

- **Nguồn:** báo cáo tài chính **hợp nhất, đã kiểm toán** của từng năm, tải từ trang quan hệ cổ đông của công ty hoặc trang công bố thông tin của sàn. Chỉ nhập số bạn đã nhìn thấy trong báo cáo. Ô nào chưa có thì để trống, không điền ước lượng.
- **Đơn vị:** tỷ đồng, mọi cột cùng một đơn vị. Báo cáo ghi bằng đồng thì chia 1.000.000.000.
- **Dấu số:** nhập số dương cho giá vốn, nợ, hàng tồn kho. Không dùng dấu phẩy ngăn cách hàng nghìn (`1234.5`, không phải `1,234.5`).
- **Năm 2020:** chỉ cần các khoản trên **bảng cân đối kế toán** để làm số đầu kỳ cho năm 2021. Không cần nhập kết quả kinh doanh năm 2020.
- **Số liệu được trình bày lại:** nếu báo cáo năm sau điều chỉnh số năm trước, hãy chọn một cách (số trong báo cáo gốc của năm đó, hoặc số so sánh trong báo cáo năm sau) và ghi vào cột `source` để nhất quán cho cả ba công ty.

## Ý nghĩa các cột

| Cột | Khoản mục trên báo cáo | Ghi chú |
|---|---|---|
| `company`, `year` | Mã công ty, năm tài chính | |
| `source` | Tên file hoặc trang báo cáo bạn lấy số | Để kiểm tra lại sau này |
| `revenue` | Doanh thu thuần về bán hàng và cung cấp dịch vụ | Doanh thu thuần, không phải doanh thu gộp |
| `cogs` | Giá vốn hàng bán | Số dương |
| `gross_profit` | Lợi nhuận gộp | Công cụ sẽ kiểm tra bằng doanh thu − giá vốn |
| `net_profit` | Lợi nhuận sau thuế (tổng, gồm cả cổ đông không kiểm soát) | Dùng cho ROA và biên lợi nhuận ròng |
| `net_profit_parent` | Lợi nhuận sau thuế của cổ đông công ty mẹ | Dùng cho ROE và DuPont |
| `operating_cash_flow` | Lưu chuyển tiền thuần từ hoạt động kinh doanh | |
| `inventory` | Hàng tồn kho | Sau dự phòng giảm giá, đúng như trên bảng cân đối |
| `total_assets` | Tổng tài sản | |
| `total_liabilities` | Nợ phải trả | |
| `total_equity` | Tổng vốn chủ sở hữu | Gồm cả lợi ích cổ đông không kiểm soát |
| `parent_equity` | Vốn chủ sở hữu thuộc cổ đông công ty mẹ | |
| `interest_bearing_debt` | Nợ vay có lãi (vay ngắn hạn + vay dài hạn) | Tự cộng từ thuyết minh. Ghi rõ có tính nợ thuê tài chính hay không, và dùng cùng cách cho cả ba công ty |
| `current_assets` | Tài sản ngắn hạn | |
| `current_liabilities` | Nợ ngắn hạn | |

## Sau khi nhập

```
python -m src.run_analysis --input data/input/financials.csv --out outputs
```

Công cụ in `CẢNH BÁO` nếu số liệu không khớp (tài sản khác nợ + vốn, doanh thu − giá vốn khác lợi nhuận gộp, năm bị thiếu). Sửa các cảnh báo này trước khi đọc kết quả, vì phần lớn là lỗi gõ.
