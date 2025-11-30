# 📊 Tại sao cần Persistent Stats cho BM25?

Bạn hỏi: *"Persistent Stats dùng làm gì?"*

Câu trả lời ngắn gọn: **Để BM25 thông minh hơn theo thời gian và không bị "mất trí nhớ" khi khởi động lại.**

## 1. Nguyên lý của BM25
BM25 đánh giá độ quan trọng của một từ dựa trên **độ hiếm** (IDF - Inverse Document Frequency) của từ đó trong **toàn bộ dữ liệu**.

- Từ **"the", "is", "learning"**: Xuất hiện ở khắp nơi → Điểm thấp (ít quan trọng).
- Từ **"transformer", "zero-shot"**: Xuất hiện ít → Điểm cao (từ khóa quan trọng).

## 2. Vấn đề của hệ thống Real-time/Incremental
Hệ thống của chúng ta chạy theo kiểu **Incremental** (thêm từng bài báo một), không phải train một lần trên tập dữ liệu lớn có sẵn.

Nếu **không lưu stats (Persistent Stats)**:
1. Khi chạy chương trình, bộ đếm bắt đầu từ 0.
2. Bài báo đầu tiên được thêm vào: Hệ thống thấy từ nào cũng "hiếm" (vì chưa thấy bao giờ) → Điểm số bị sai lệch.
3. Khi tắt chương trình (`Ctrl+C`), mọi thống kê bị mất.
4. Lần sau chạy lại, hệ thống lại học lại từ đầu. Các bài báo cũ đã lưu trong Milvus nhưng bộ Encoder lại không biết gì về phân phối từ vựng của chúng.

## 3. Giải pháp: Persistent Stats
Chúng ta lưu file `data/bm25_stats.json` chứa:
- `doc_count`: Tổng số bài báo đã xử lý.
- `avgdl`: Độ dài trung bình của bài báo.
- `doc_freqs`: Tần suất xuất hiện của từng từ.

**Lợi ích:**
✅ **Học tích lũy**: Càng chạy nhiều, hệ thống càng hiểu từ nào là phổ biến, từ nào là đặc thù trong lĩnh vực AI/Arxiv.
✅ **Nhất quán**: Đảm bảo cách tính điểm cho bài báo hôm nay giống với cách tính cho bài báo ngày mai.
✅ **Khởi động lại không mất tri thức**: Tắt app bật lại, nó vẫn nhớ "machine learning" là từ phổ biến.

## 🔍 Ví dụ minh họa

**Không có Persistent Stats:**
- Lần 1 chạy: Thêm bài A chứa "LLM". Hệ thống nghĩ "LLM" cực hiếm → Score rất cao.
- Tắt app.
- Lần 2 chạy: Thêm bài B chứa "LLM". Hệ thống lại nghĩ "LLM" cực hiếm → Score rất cao.
→ **Sai thực tế**: "LLM" là từ rất phổ biến trong tập dữ liệu này, lẽ ra score phải giảm dần.

**Có Persistent Stats:**
- Lần 1: Thêm bài A. Lưu stats: "LLM" xuất hiện 1 lần.
- Tắt app.
- Lần 2: Load stats. Thêm bài B. Stats cập nhật: "LLM" xuất hiện 2 lần.
→ Hệ thống hiểu "LLM" đang trở nên phổ biến hơn → Điều chỉnh score phù hợp hơn.
