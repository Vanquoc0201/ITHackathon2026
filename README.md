<p align="center">
  <img src="assets/dreamlab-logo.png" alt="DREAM Lab Logo" width="110" />
</p>

<h1 align="center">DREAM Lab — Nesting Studio</h1>

<p align="center">
  <strong>CPBLG-Nest – A Hybrid Heuristic for 2D Garment Nesting Optimization</strong>
</p>

> *Tối ưu hóa bài toán xếp bộ rập 2D tốc độ cao bằng phương pháp phân cụm, ghép cặp đảo chiều và xếp dải đa chiến lược — kèm giao diện Web Fullstack trực quan hóa sơ đồ SVG & kiểm định thời gian thực.*

---

## 1. Thông tin đội thi
- **Tên đội:** DreamLabsTeam
- **Cuộc thi:** IT Hackathon 2026

| Thành viên | Vai trò chính | Phạm vi phụ trách |
| :--- | :--- | :--- |
| **Võ Văn Quốc** | Team Leader, System Integration & Binary Search | Tích hợp 5 kỹ thuật vào `solve()`, tối ưu tìm kiếm nhị phân, xây dựng Fullstack Web Visualizer (React + FastAPI) |
| **Vũ Quang Minh** | Clustering & Gap Filling | Phân nhóm mảnh (`major`, `thin`, `small`), lấp khe trống thông minh & thiết kế hiển thị nhãn SVG |
| **Phan Tự Quyết** | Pairwise Placement & Geometry Caching | Ghép cặp đảo chiều 180°, đo khoảng cách biên thực (`G = 1.008 mm`) và cache `profile` |
| **Nguyễn Thị Tuyết Mai** | Lane-based Packing, Validation & Docs | Xếp dải dọc/hỗn hợp, kiểm thử độc lập `kiem_tra.py`, tổng hợp Proposal & Slide |

---

## 2. Tính năng nổi bật của Web Visualizer
- **Chọn nhanh tệp mẫu (`set_*.json`) hoặc tải lên tệp `.json` tùy chỉnh.**
- **Chạy trực tiếp thuật toán Python (`Solver`) + kiểm định độc lập (`kiem_tra.py`)** qua API FastAPI.
- **Trực quan hóa SVG tương tác:**
  - Nhãn mảnh (`A`, `B`, `C`...) tự động căn giữa theo `maximum_inscribed_circle`.
  - Rê chuột lên mảnh bất kỳ để làm nổi bật **toàn bộ các mảnh cùng 1 bộ (`set_id`)**.
  - Rê chuột vào bảng **Chú giải (Legend)** để highlight tất cả mảnh cùng loại rập.
  - Nút phóng to / thu nhỏ / đặt lại (`+` / `-` / `Reset`).
- **Bảng Evaluation Metrics thời gian thực:** Số bộ (`n`), Tổng mảnh, Độ phủ (`%`), Vải thừa (`m²`), Khe nhỏ nhất (`mm`), Thời gian chạy (`ms`), Số vi phạm.
- **Xuất kết quả nhanh:** Tải về file **JSON** tọa độ chuẩn hoặc file **SVG** tự động vừa màn hình.

### Giao diện Demo thực tế (`set_000008.json` — 10 bộ, 320 mảnh, 76.11% độ phủ, 0 vi phạm)

![DREAM Lab Nesting Studio Demo](assets/demo-ui.JPG)

---

## 3. Kiến trúc thuật toán (5 kỹ thuật liên hoàn)
1. **Clustering:** Gom bản sao cùng ID, phân loại thành 3 nhóm (`major`, `thin`, `small`).
2. **Pairwise Placement:** Ghép cặp cùng hướng và đảo 180°, lưu cache để tái sử dụng.
3. **Binary Search:** Chia đôi bước dịch an toàn (`G = 1.008 mm`) và tìm nhanh số bộ tối đa `n`.
4. **Lane-based Packing:** Xếp các cặp mảnh thành các dải dọc và dải hỗn hợp đồng nhất.
5. **Gap Filling:** Tận dụng khoảng trống trên nóc dải và mép phải cho các mảnh dài/nhỏ.

---

## 4. Kết quả thực nghiệm (trên 1.000 tệp công khai)
- **Tỷ lệ hợp lệ:** `100%` (417.783 mảnh, khe nhỏ nhất `~1,008 mm`, **0 vi phạm** nội bộ)
- **Độ phủ trung bình:** `76,39%` (**17.723 bộ**, giảm **32,82%** vải thừa so với hộp bao)
- **Thời gian xử lý:** Trung bình **`0,0532 s/tệp`**, tối đa **`0,2217 s/tệp`** (giới hạn đề `120 s`)

---

## 5. Công nghệ sử dụng
- **Backend:** Python, FastAPI, Uvicorn, Pydantic, NumPy, Shapely
- **Frontend:** React, Vite, TypeScript, TailwindCSS, Axios, `react-zoom-pan-pinch`, Lucide Icons
- **Deployment:** Render (Backend) & Vercel (Frontend)

---

## 6. Hướng dẫn chạy Local

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000