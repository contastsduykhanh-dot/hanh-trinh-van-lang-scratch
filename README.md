# Hành Trình Về Phong Châu — Nước Văn Lang (Game Scratch 3.0 `.sb3`)

Trò chơi giáo dục lịch sử gồm **4 màn chơi** trên **Scratch 3.0** tái hiện hành trình khám phá **Nước Văn Lang — Thời đại Hùng Vương** (Lịch sử Lớp 6), với toàn bộ đồ họa vector SVG, âm thanh ngũ cung WAV và khối lệnh Scratch trực quan, dễ hiểu cho học sinh.

[![Chơi ngay trên TurboWarp](https://img.shields.io/badge/Ch%C6%A1i%20ngay-TurboWarp-dc2626?style=for-the-badge)](https://turbowarp.org/?project_url=https://raw.githubusercontent.com/contastsduykhanh-dot/hanh-trinh-van-lang-scratch/main/hanh-trinh-van-lang.sb3)
[![Xem khối lệnh](https://img.shields.io/badge/Xem%20kh%E1%BB%91i%20l%E1%BB%87nh-Scratch%20Editor-d97706?style=for-the-badge)](https://turbowarp.org/editor?project_url=https://raw.githubusercontent.com/contastsduykhanh-dot/hanh-trinh-van-lang-scratch/main/hanh-trinh-van-lang.sb3)

![Ảnh minh họa 6 màn hình game Hành Trình Về Phong Châu - Nước Văn Lang](./docs/gameplay-preview.png)

---

## Cách mở và chơi file `.sb3`

1. **Chơi trực tuyến ngay (không cần cài đặt):**
   - Nhấn nút **Chơi ngay — TurboWarp** ở trên để vào game trực tiếp trên trình duyệt.
2. **Mở trên Scratch 3.0 (Online hoặc Scratch Desktop):**
   - Tải file [`hanh-trinh-van-lang.sb3`](./hanh-trinh-van-lang.sb3) về máy.
   - Mở [scratch.mit.edu/projects/editor](https://scratch.mit.edu/projects/editor) hoặc **Scratch Desktop**.
   - Chọn **Tập tin (File) → Mở từ máy tính (Load from your computer)** → chọn `hanh-trinh-van-lang.sb3`.
   - Nhấn **Cờ xanh** rồi bấm **BẮT ĐẦU HÀNH TRÌNH ▶**!

---

## Nội dung 4 Màn chơi

### Màn 1: Hành trình về Phong Châu (Game Mê cung)
- **Điều khiển:** Phím mũi tên `← ↑ ↓ →` hoặc `W A S D`.
- **Nhiệm vụ:** Điều khiển nhân vật Lạc Việt vượt qua mê cung rừng núi trung du để tìm đường đến kinh đô **Phong Châu — nước Văn Lang** và gặp **Vua Hùng** (`+20 điểm`).

### Màn 2: Nghề trồng lúa nước Văn Lang (Game Hứng vật phẩm)
- **Điều khiển:** Phím `← →` hoặc `A / D` di chuyển người nông dân hứng vật phẩm vào thúng tre.
- **Nhiệm vụ:** Thu thập đủ **12 Lúa & Nông cụ** (Bông lúa chín `+10đ`, Lưỡi cày đồng `+15đ`, Rìu đồng `+15đ`), tránh **Đá lăn** (`-5đ`).
- **Kiến thức lịch sử:** Ở các mốc thu thập (`1`, `4`, `8`, `12`), nhân vật chia sẻ kiến thức về nghề trồng lúa nước, nông cụ đồng và kỹ thuật đắp đê trị thủy của cư dân Văn Lang.

### Màn 3: Dựng làng Văn Lang (Game Kéo thả)
- **Điều khiển:** Nhấn giữ chuột vào từng biểu tượng dưới khay và kéo thả vào đúng khu vực trên bản đồ:
  - **Nhà Sàn** → **Khu đất cao** (tránh ẩm ướt, lũ lụt và thú dữ)
  - **Thuyền Độc Mộc** → **Bến sông** (phương tiện đi lại đường thủy chủ yếu)
  - **Trống Đồng Đông Sơn** → **Sân lễ hội** (biểu tượng văn hóa và lễ hội trung tâm)
- **Thưởng:** Mỗi biểu tượng đặt đúng cộng **`+20 điểm`** kèm giải thích lịch sử ngắn gọn; đặt sai sẽ tự trượt về khay để thử lại.

### Màn 4: Đố vui Lịch sử & Trao thưởng (Game Quiz)
- **Điều khiển:** Nhấp chuột chọn đáp án **A**, **B** hoặc **C** cho **6 câu hỏi lịch sử** về kinh đô Phong Châu, Vua Hùng, nghề trồng lúa nước, trống đồng Đông Sơn, nhà sàn và thuyền độc mộc.
- **Thưởng & Kết thúc chương trình:** Mỗi câu đúng nhận **`+15 điểm`** và giải thích từ Vua Hùng. Hoàn thành cả 6 câu sẽ nhận **Huy hiệu Trống Đồng Vàng** (đúng ≥ 5/6) hoặc **Huy hiệu Con Rồng Cháu Tiên**, tổng kết điểm số và cho phép **CHƠI LẠI TỪ ĐẦU**.

---

## Cấu trúc dự án Scratch (1 Sân khấu + 17 Nhân vật)

- **Sân khấu (`Stage` — 6 phông nền):** `Man_hinh_chao`, `Man_1_Me_cung`, `Man_2_Lua_Nuoc`, `Man_3_Keo_Tha`, `Man_4_Quiz`, `Man_Chien_Thang`.
- **17 Nhân vật (`Sprites`):**
  1. `Tường Rừng Núi` — Mê cung rừng núi Màn 1 (đã kiểm chứng đường đi giải được bằng BFS)
  2. `Nhân Vật Chính` — Chiến binh Lạc Việt (Màn 1) & Nông dân hứng lúa (Màn 2)
  3. `Vua Hùng` — Mục tiêu Màn 1, người dẫn chuyện chuyển màn, chủ tọa Màn 4 Quiz & trao thưởng
  4. `Vật Phẩm Lúa & Nông Cụ` — Bản sao (`Clone`) Bông lúa, Lưỡi cày đồng, Rìu đồng và Đá lăn
  5–7. `Vị Trí Nhà Sàn`, `Vị Trí Thuyền`, `Vị Trí Trống Đồng` — 3 vùng đích có gợi ý & dấu tích xanh
  8–10. `Nhà Sàn`, `Thuyền`, `Trống Đồng` — 3 biểu tượng kéo thả Màn 3
  11. `Bảng Câu Hỏi` — 6 thẻ câu hỏi Màn 4
  12–14. `Nút Đáp Án A`, `Nút Đáp Án B`, `Nút Đáp Án C` — 3 nút trắc nghiệm tự cập nhật theo số câu
  15. `Phần Thưởng` — Huy hiệu Trống Đồng Vàng / Huy hiệu Con Rồng Cháu Tiên
  16. `Nút Bắt Đầu` — Nút Bắt đầu hành trình & Chơi lại từ đầu
  17. `Nút Tiếp Tục` — Nút chuyển sang Màn 2, Màn 3 và Màn 4

---

## Tự build lại & kiểm thử file `.sb3`

```bash
# Tạo lại file hanh-trinh-van-lang.sb3 từ mã nguồn Python
python3 src/generate_game.py

# Kiểm tra tính hợp lệ toàn diện của file .sb3 (ZIP, MD5, SVG, WAV, khối lệnh)
python3 scripts/validate_sb3.py hanh-trinh-van-lang.sb3

# Xuất lại ảnh minh họa 6 màn hình
python3 scripts/render_preview.py
```
