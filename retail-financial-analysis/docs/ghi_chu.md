# Ghi chú phân tích

> **Bản nháp.** Các con số dưới đây lấy từ `outputs/ket_qua.xlsx`, tính trên số liệu chưa đối chiếu với BCTC kiểm toán gốc (xem `nguon_so_lieu.md`). Sau khi đối chiếu, chạy lại và cập nhật các con số trong ghi chú này.

Mỗi nhận định theo khuôn **số liệu → ý nghĩa → hạn chế**.

## 0. Phạm vi và dữ liệu

- Công ty: MWG (Thế Giới Di Động), FRT (FPT Retail), PNJ (Phú Nhuận Jewelry)
- Giai đoạn: số liệu 2021–2025; ROE, ROA, vòng quay hàng tồn kho có từ 2022 (năm 2021 chỉ dùng làm số đầu kỳ)
- Nguồn: trang tổng hợp BCTC (StockAnalysis), báo cáo thường niên PNJ, báo cáo của TCBS và ABS. **Chưa** đối chiếu với BCTC hợp nhất đã kiểm toán
- Cách tính: bình quân đầu và cuối kỳ cho ROE, ROA, vòng quay hàng tồn kho (`--basis average`); ROE dùng lợi nhuận và vốn của cổ đông công ty mẹ
- Cách tính nợ vay có lãi: "Total Debt" của nguồn, có thể gồm cả nợ thuê tài chính; chưa thống nhất theo thuyết minh
- Giả định: PNJ không có cổ đông thiểu số (lợi nhuận mẹ = lợi nhuận tổng, vốn mẹ = tổng vốn)
- Cảnh báo từ công cụ kiểm tra: không có (tài sản = nợ + vốn, giá vốn khớp lợi nhuận gộp ở cả 15 dòng)

## 1. Bức tranh chung: ROE

- **Số liệu:** ROE 2022 → 2025: FRT 21,3% → −19,2% → 17,8% → 26,1%; MWG 18,5% → 0,7% → 14,6% → 23,3%; PNJ 25,1% → 21,6% → 20,1% → 23,1%.
- **Ý nghĩa:** PNJ ổn định nhất (dao động trong khoảng 20–25%). MWG và FRT cùng giảm mạnh năm 2023 rồi hồi phục. Năm 2025 ba công ty gần nhau (23–26%).
- **Hạn chế:** năm 2023 là năm bất thường của MWG (lợi nhuận gần bằng 0) và FRT (lỗ). ROE của FRT năm 2024 và 2025 phụ thuộc số lợi nhuận mẹ mà hai nguồn đang lệch nhau.

## 2. Nguyên nhân chênh lệch ROE (DuPont)

Chạy: `python -m src.run_analysis --gap MWG PNJ --year 2025` và `--gap MWG FRT --year 2025`.

- **Số liệu (2025):**

| | Biên LN ròng (mẹ) | Vòng quay tài sản | Đòn bẩy | ROE |
|---|---:|---:|---:|---:|
| FRT | 1,6% | 2,58x | 6,50x | 26,1% |
| MWG | 4,5% | 2,02x | 2,56x | 23,3% |
| PNJ | 8,1% | 1,87x | 1,52x | 23,1% |

  Phân rã MWG so với PNJ (log_diff): biên lợi nhuận −0,58, vòng quay +0,08, đòn bẩy +0,52 (tổng +0,01). MWG so với FRT: biên +1,07, vòng quay −0,25, đòn bẩy −0,93 (tổng −0,11).
- **Ý nghĩa:** ROE gần nhau nhưng đến từ ba nguồn khác nhau. PNJ dựa vào biên lợi nhuận cao và gần như không dùng đòn bẩy. FRT dựa vào đòn bẩy cao và vòng quay nhanh, biên rất mỏng. MWG ở giữa, bù biên thấp hơn PNJ bằng đòn bẩy cao hơn. Cùng mức ROE, mô hình của FRT nhạy hơn với biến động lợi nhuận (năm 2023 lỗ thì ROE xuống −19,2%).
- **Hạn chế:** khi ROE hai công ty gần nhau, cột `share_of_roe_gap` không ổn định (có thể rất lớn hoặc âm), nên đọc `log_diff`. Phân rã chỉ là phép tính, không chứng minh nhân quả.

## 3. Hiệu quả vận hành

- **Số liệu:** biên lợi nhuận gộp 2025: FRT 19,6% (14,0% năm 2021), MWG 19,9% (22,5% năm 2021), PNJ 22,0% (18,4% năm 2021). Số ngày tồn kho 2022 → 2025: MWG 98 → 72; FRT 82 → 98; PNJ 126 → 193. Vòng quay hàng tồn kho 2025: MWG 5,05x, FRT 3,71x, PNJ 1,89x. Vòng quay tổng tài sản của PNJ giảm từ 2,83x (2022) xuống 1,87x (2025). Doanh thu PNJ năm 2025 giảm (37.823 → 34.976 tỷ) trong khi lợi nhuận tăng (2.113 → 2.828 tỷ).
- **Ý nghĩa:** MWG cải thiện việc xoay vòng hàng tồn kho rõ nhất. PNJ giữ hàng lâu hơn, đi cùng việc vòng quay tài sản giảm.
- **Hạn chế:** tồn kho của PNJ (vàng, trang sức) rất khác điện máy hay nhà thuốc, nên vòng quay và số ngày tồn kho không so trực tiếp được. Dữ liệu chưa cho biết cơ cấu tồn kho hay lý do tăng, nên chưa kết luận nguyên nhân.

## 4. Rủi ro tài chính

- **Số liệu (2025):** nợ phải trả / vốn: FRT 3,61x, MWG 1,53x, PNJ 0,52x; nợ vay có lãi / vốn: 1,96x, 0,90x, 0,32x. Thanh toán hiện hành: 1,17x, 1,52x, 2,71x; thanh toán nhanh: 0,53x, 0,98x, 0,40x. Dòng tiền kinh doanh của FRT âm 2021–2023 (−1.304, −1.508, −1.857 tỷ) trong lúc nợ vay tăng từ 6.047 lên 8.108 tỷ, rồi dương 2024 và 2025 (627 và 2.747 tỷ). Dòng tiền kinh doanh / lợi nhuận của PNJ: 0,04x (2024) và 0,01x (2025). Vốn chủ của FRT năm 2025 tăng từ 2.120 lên 5.139 tỷ.
- **Ý nghĩa:** FRT có đòn bẩy và rủi ro thanh khoản cao nhất trong ba công ty. PNJ ít vay và thanh toán hiện hành tốt, nhưng dòng tiền kinh doanh thấp so với lợi nhuận, cùng chiều với việc tồn kho tăng. Thanh toán nhanh của PNJ thấp (0,40x) vì tồn kho chiếm phần lớn tài sản ngắn hạn.
- **Hạn chế:** nợ vay có lãi lấy từ nguồn có thể gồm nợ thuê. Dòng tiền kinh doanh của PNJ năm 2024 hai nguồn lệch (83,2 và 100,3 tỷ). Nguyên nhân vốn chủ FRT tăng năm 2025 (ví dụ tăng vốn) chưa được xác nhận. Con số 20,45x của MWG năm 2023 là do lợi nhuận gần bằng 0, không phản ánh chất lượng dòng tiền.

## 5. Kết luận và điều chưa chắc

1. ROE năm 2025 của ba công ty xấp xỉ nhau nhưng chất lượng khác nhau: PNJ dựa vào biên lợi nhuận, FRT dựa vào đòn bẩy, MWG ở giữa.
2. MWG cải thiện rõ nhất giai đoạn 2023–2025 về lợi nhuận và vòng quay tồn kho.
3. FRT có rủi ro tài chính cao nhất (đòn bẩy, thanh toán nhanh thấp, dòng tiền kinh doanh âm nhiều năm).
4. PNJ cần theo dõi tồn kho và dòng tiền: ngày tồn kho tăng, dòng tiền kinh doanh thấp so với lợi nhuận.

Điều dữ liệu này chưa cho biết, và cần để kết luận chắc hơn:
- đối chiếu các số trong `nguon_so_lieu.md` với BCTC kiểm toán gốc;
- cơ cấu tồn kho của PNJ và lý do doanh thu giảm trong khi lợi nhuận tăng;
- lý do vốn chủ FRT tăng năm 2025;
- thuyết minh về nợ vay (có tính nợ thuê hay không) để thống nhất cách tính D/E.

Đây là phân tích tỷ số từ báo cáo năm cho mục đích học tập, không phải khuyến nghị đầu tư.

## 6. Khuôn luyện case (60 phút)

Mỗi tuần chọn một công ty, tự viết một trang theo thứ tự: (1) sinh lời ra sao; (2) nguyên nhân qua DuPont; (3) rủi ro; (4) khuyến nghị cho nhà đầu tư hoặc ban lãnh đạo; (5) điều còn chưa chắc. Không xem kết quả của công cụ trước khi viết nháp.
