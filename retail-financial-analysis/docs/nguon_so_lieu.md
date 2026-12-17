# Nguồn số liệu và chỗ cần kiểm tra

**Trạng thái: bản nháp, chưa đối chiếu với BCTC kiểm toán gốc.** Số liệu trong `data/input/financials.csv` được đọc từ các trang tổng hợp báo cáo tài chính và báo cáo của công ty chứng khoán, không phải từ file BCTC kiểm toán. Hãy đối chiếu các mục ở phần "Danh sách cần kiểm tra" với BCTC gốc trước khi dùng kết quả cho CV hoặc cuộc thi.

Giai đoạn: 2021–2025, đơn vị tỷ đồng. Vì dùng bình quân đầu và cuối kỳ nên ROE, ROA, vòng quay hàng tồn kho có từ 2022.

## Nguồn theo từng nhóm số liệu

| Nhóm số liệu | MWG | FRT | PNJ |
|---|---|---|---|
| Doanh thu thuần, lợi nhuận gộp | StockAnalysis (tổng hợp từ BCTC) | StockAnalysis | StockAnalysis |
| Giá vốn | Doanh thu − lợi nhuận gộp (tự tính) | Tự tính | Tự tính |
| LNST công ty mẹ | StockAnalysis ("Net Income") | StockAnalysis | Báo cáo thường niên PNJ (làm tròn tỷ) |
| LNST tổng | TCBS 06/2026 (làm tròn tỷ) | ABS 03/2026 (làm tròn tỷ), thiếu 2021 | Báo cáo thường niên PNJ (làm tròn tỷ) |
| Dòng tiền kinh doanh | StockAnalysis | StockAnalysis | StockAnalysis |
| Bảng cân đối kế toán | StockAnalysis | StockAnalysis | StockAnalysis |
| Nợ vay có lãi | "Total Debt" của StockAnalysis | Như MWG | Như MWG |

## Các chỗ nguồn lệch nhau hoặc cần giả định

1. **LNST công ty mẹ của FRT năm 2024 và 2025.** StockAnalysis cho 312.46 và 792.42. Báo cáo ABS cho 318 và 795. Đã dùng số StockAnalysis để nhất quán cả 5 năm. Ảnh hưởng trực tiếp đến ROE và DuPont của FRT.
2. **PNJ: giả định LNST mẹ = LNST tổng và vốn mẹ = tổng vốn chủ sở hữu**, tức không có cổ đông thiếu số. Báo cáo Mirae ghi lợi ích cổ đông thiếu số bằng 0 cho năm 2024; các năm khác chưa kiểm chứng.
3. **Vì sao không dùng "Net Income" của StockAnalysis cho PNJ:** số đó (ví dụ 2,591.8 năm 2025) thấp hơn LNST công bố (2,828) khoảng 190–240 tỷ mỗi năm. Có thể do trích quỹ khen thưởng phúc lợi khi tính lợi nhuận cho cổ đông; đây là suy đoán chưa kiểm chứng. Bạn dùng LNST công bố trong báo cáo thường niên.
4. **Dòng tiền kinh doanh của PNJ năm 2024:** StockAnalysis cho 83.2, Mirae cho 100.3. Đã dùng số StockAnalysis.
5. **Nợ vay có lãi:** "Total Debt" của StockAnalysis có thể gồm cả nợ thuê tài chính. Ví dụ MWG 2023: 25,481 so với vay ngắn và dài hạn 25,114 theo KBSV. Chỉ số D/E nợ vay vì vậy có thể cao hơn nhẹ so với tính trực tiếp từ vay.
6. **Lợi nhuận gộp PNJ năm 2025:** 7,683.8 (StockAnalysis) so với 7,703 (báo cáo tháng 12/2025 của PNJ, chưa kiểm toán). Đã dùng số StockAnalysis.
7. **Doanh thu PNJ năm 2024:** 37,822.8 (khớp báo cáo thường niên PNJ: 37,823). Báo cáo Mirae ghi 38,232.4 nên không dùng.
8. **Nợ ngắn hạn gần bằng tổng nợ phải trả** ở MWG (2024, 2025 bằng hẳn) và FRT (chênh dưới 1 tỷ). Số này khớp nhau giữa các nguồn nên nhiều khả năng đúng: hai công ty gần như không có nợ dài hạn. Hệ quả: tỷ số thanh toán hiện hành của MWG và FRT thấp.
9. **LNST tổng làm tròn đến tỷ** (MWG, FRT, PNJ), nên ROA và biên lợi nhuận ròng có sai số làm tròn nhỏ.

## Danh sách cần kiểm tra với BCTC gốc

Làm theo thứ tự này, mỗi mục mở BCTC hợp nhất đã kiểm toán đúng năm:

1. FRT năm 2024 và 2025: lợi nhuận sau thuế của cổ đông công ty mẹ (312.46 hay 318; 792.42 hay 795).
2. FRT năm 2025: vốn chủ sở hữu của cổ đông công ty mẹ (4,171.5) và lợi ích cổ đông không kiểm soát (967.6).
3. PNJ: lợi ích cổ đông không kiểm soát có bằng 0 các năm 2021–2025 không; LNST của cổ đông công ty mẹ từng năm.
4. PNJ năm 2024 và 2025: dòng tiền thuần từ hoạt động kinh doanh (83.2 và 18.9).
5. MWG năm 2025: LNST của cổ đông công ty mẹ (7,033.7) và tổng LNST (7,073).
6. Cả ba công ty: khoản vay có lãi trên thuyết minh, và có tính nợ thuê tài chính hay không. Sau đó thống nhất một cách cho cả ba công ty.

Khi sửa số nào, cập nhật cột `source` của dòng đó và chạy lại `python -m src.run_analysis`.
