# Prompt + nội dung bổ sung AI cho Word (EduConnect)

> **Cách dùng:** Copy toàn bộ phần **「PROMPT GỬI CLAUDE」** bên dưới (hoặc cả file) vào Claude, kèm file `word.docx`. Claude sẽ chèn/sửa nội dung AI theo đúng cấu trúc tiểu luận.

---

## PROMPT GỬI CLAUDE

```
Bạn là trợ lý soạn thảo báo cáo đồ án. Tôi có file word.docx tiểu luận môn học về nền tảng EduConnect (Python Flask + SQLite), đã có các chương về e-learning, ví điện tử, MVC… nhưng THIẾU hoặc CHƯA ĐẦY ĐỦ phần AI cá nhân hóa học tập.

Nhiệm vụ:
1. Đọc word.docx hiện tại, giữ nguyên format Times New Roman 13, giãn dòng 1.5, heading đánh số như hiện có.
2. Bổ sung TOÀN BỘ nội dung AI trong khối 「NỘI DUNG CẦN CHÈN」 bên dưới — chỉnh lời cho mạch văn học thuật, không đổi sự thật kỹ thuật.
3. Vị trí chèn (theo thứ tự ưu tiên):
   - Chương 1 (Giới thiệu): thêm đoạn điểm khác biệt AI vào mục giới thiệu EduConnect; bổ sung 1 dòng vào bảng module (nếu có).
   - Chương 2 (Cơ sở lý thuyết): chèn mục **2.10 Hệ thống AI cá nhân hóa** TRƯỚC mục 「Đặc tả chức năng」; cập nhật bảng công nghệ thêm dòng Gemini + Rule engine.
   - Chương 2: thêm **Bảng 2.x** và **Hình 2.8** (placeholder caption) luồng AI.
   - Chương 3: thêm use case / API AI nếu có bảng chức năng — bổ sung 3 chức năng 38–40.
   - Chương 4: chèn **4.2.6 Tab AI cá nhân hóa** trước mục Kiểm thử; thêm 3 dòng test case 19–21 vào bảng Black-box.
   - Chương 5: cập nhật kết luận và hướng phát triển AI (đã có sẵn gợi ý).
4. KHÔNG viết lại toàn bộ đề tài sang Node.js — stack chính là **Python Flask**.
5. Cloud AI: mô tả **Gemini API** (chính) và ghi chú có thể dùng Claude qua `AI_CLOUD_PROVIDER`; fallback **rule_engine** nội bộ.
6. Sau khi sửa: liệt kê ngắn các mục đã thêm/sửa.

Dưới đây là nội dung kỹ thuật chính xác từ mã nguồn dự án — hãy dùng làm nguồn sự thật.
```

---

## NỘI DUNG CẦN CHÈN

### A. Đoạn ngắn — Chương 1 (sau giới thiệu EduConnect)

**Điểm khác biệt — AI cá nhân hóa**

Ngoài các nghiệp vụ LMS truyền thống (khóa học, ví nội bộ, phân quyền), EduConnect tích hợp **module AI cá nhân hóa học tập** tách riêng tại `services/ai_personalization.py`. Module phân tích hành vi từ `enrollments`, `lesson_progress` và kết quả quiz để: (1) phân loại nhóm học viên (segment), (2) chấm **risk score** nguy cơ bỏ học, (3) gợi ý bài học tiếp theo và khóa học phù hợp, (4) sinh **AI Coach** theo mô hình **Hybrid** — ưu tiên cloud (Gemini API) khi có cấu hình, tự động **fallback** sang engine quy tắc nội bộ miễn phí khi cloud lỗi hoặc không có API key.

---

### B. Dòng bảng module (Bảng 1.3 hoặc tương đương)

| Thành phần | Mô tả chi tiết |
|------------|----------------|
| AI cá nhân hóa | Phân tích tiến độ, risk score (0–100), phân loại segment, gợi ý khóa/bài học, AI Coach hybrid (Gemini + rule engine), phản hồi sau quiz, kế hoạch ôn 3 ngày, nhắc học trên trang bài học |

---

### C. Chương 2 — Mục 2.10 Hệ thống AI cá nhân hóa học tập

#### 2.10.1 Mục tiêu và phạm vi

Hệ thống AI của EduConnect không nhằm thay thế giảng viên mà **hỗ trợ quyết định học tập** dựa trên dữ liệu thực tế: tiến độ từng khóa, bài đã hoàn thành, số ngày không hoạt động và điểm quiz. Phạm vi phiên bản hiện tại gồm: hồ sơ AI trên tab tài khoản, API JSON cho frontend, nhắc học trên trang bài học, phản hồi sau nộp quiz và theo dõi kế hoạch ôn 3 ngày.

#### 2.10.2 Kiến trúc module

Logic AI được **tách khỏi Flask route** để dễ bảo trì và kiểm thử:

- **File:** `services/ai_personalization.py`
- **Gọi từ:** `app.py` — hàm `generate_ai_personalization(user_id)` và route `GET /api/ai/personalization`
- **Dữ liệu đầu vào:** `enrollments`, `lesson_progress`, `courses`, `lessons`, `lesson_study_plans`
- **Đầu ra:** JSON gồm `segment`, `avg_progress`, `risk_score`, `risk_level`, `recommendations`, `next_lessons`, `coach_message`, `coach_source`, `reminder`, `latest_study_plan`

#### 2.10.3 Mô hình AI Hybrid (Cloud + Nội bộ)

| Thành phần | Mô tả | Biến môi trường |
|------------|--------|------------------|
| Cloud — Gemini | Gọi REST `generativelanguage.googleapis.com`, model mặc định `gemini-2.0-flash` | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Cloud — Claude (tùy chọn) | Gọi Anthropic Messages API | `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` |
| Chọn provider | `claude` / `gemini` / `auto` (ưu tiên Claude rồi Gemini) | `AI_CLOUD_PROVIDER` |
| Chế độ coach | `auto`: cloud trước, lỗi thì nội bộ; `internal`: luôn rule engine | `AI_COACH_MODE` |
| AI nội bộ | `generate_internal_coach_message()` — template tiếng Việt theo segment/risk | Không cần API key |

**Caption:** Bảng 2.10. Cấu hình mô hình AI Hybrid trong EduConnect

#### 2.10.4 Luồng xử lý AI (6 bước)

1. **B1 — Thu thập dữ liệu:** Đọc `enrollments` (progress từng khóa), `lesson_progress` (bài đã hoàn thành), thời gian `completed_at` / `enrolled_at`.
2. **B2 — Phân loại segment:** `new` (chưa enroll), `steady`, `at_risk` (nhiều khóa progress = 0), `fast_track` (avg_progress ≥ 70% và ≥ 2 khóa hoàn thành).
3. **B3 — Risk scoring:** `risk_score` 0–100 từ tiến độ trung bình, tỷ lệ khóa bị bỏ dở (`stalled_ratio`), số ngày không học (`inactivity_days`); phân `risk_level`: low / medium / high.
4. **B4 — Gợi ý:** `next_lessons` (bài kế tiếp theo `order_num`), `recommendations` (tối đa 6 khóa chưa enroll, ưu tiên cùng category/level).
5. **B5 — AI Coach:** Sinh `coach_message` — cloud (Gemini/Claude) hoặc rule engine; gán `coach_source`: `gemini` | `claude` | `rule_engine`.
6. **B6 — Phục vụ client:** `GET /api/ai/personalization` (cần đăng nhập); tab AI và `static/js/tai-khoan-cua-toi.js` gọi API làm mới.

**Caption:** Hình 2.8. Sơ đồ luồng AI cá nhân hóa EduConnect *(chèn hình flowchart: User → app.py → ai_personalization.py → DB / Cloud API → JSON)*

#### 2.10.5 Công thức risk score (tóm tắt)

```
risk_score = clamp(0, 100,
    (60 - avg_progress) × 0.6
  + stalled_ratio × 35
  + penalty_inactivity
  - bonus_nếu_hoàn_thành_tốt
)
```

- `stalled_ratio` = số khóa progress = 0 / tổng khóa đã enroll  
- Penalty khi `inactivity_days > 3`  
- Giảm 15 điểm nếu `completed_count ≥ 2` và `avg_progress ≥ 70`

#### 2.10.6 Nhắc học (reminder)

| Điều kiện | Mức | Tiêu đề gợi ý |
|-----------|-----|----------------|
| `inactivity_days ≥ 7` hoặc `risk_level = high` | high | Nhắc học khẩn |
| `inactivity_days ≥ 3` hoặc `risk_level = medium` | medium | Nhắc học |
| Còn lại | low | Duy trì nhịp học tốt |

---

### D. Bảng công nghệ AI (bổ sung vào Bảng 1.4 / 2.x)

| Công nghệ | Phiên bản | Vai trò | Lý do lựa chọn |
|-----------|-----------|---------|----------------|
| Gemini API | REST v1beta | Sinh AI Coach cloud | Tích hợp nhanh, hỗ trợ tiếng Việt |
| Rule engine nội bộ | Python thuần | Fallback miễn phí | Ổn định demo, không phụ thuộc quota |
| sqlite3 + JSON | — | Nguồn dữ liệu hành vi | Đồng bộ với LMS hiện có |

---

### E. Chương 2 / 3 — Bổ sung chức năng (bảng 37 chức năng)

| STT | Tên chức năng | Vai trò | Mô tả | Route |
|-----|---------------|---------|-------|-------|
| 38 | Xem hồ sơ AI | Học viên | Tab AI: segment, risk, coach, gợi ý khóa | GET `/api/ai/personalization` |
| 39 | AI phản hồi quiz | Học viên | Sau nộp quiz: `ai_feedback`, gợi ý từng câu sai | POST `/submit-lesson-quiz` |
| 40 | Kế hoạch ôn 3 ngày | Học viên | Tạo/theo dõi `lesson_study_plans`, đánh dấu từng ngày | POST `/lesson-study-plan/mark-day` |

---

### F. Chương 4 — 4.2.6 Tab AI cá nhân hóa

Trang `/tai-khoan-cua-toi` có tab **「AI Cá Nhân Hóa」** (`templates/tai-khoan-cua-toi.html`), hiển thị:

- **Lưới chỉ số:** phân loại segment, tiến độ trung bình %, số khóa hoàn thành, khóa chậm tiến độ, điểm risk /100, mức rủi ro, số ngày ít hoạt động.
- **Khối AI Coach:** thông điệp động viên; nhãn *Gemini Mode* / *Claude Mode* / *Internal/Free Mode* theo `coach_source`; nút **「Làm mới phản hồi」** gọi lại API.
- **Nhắc học:** card reminder theo mức high/medium/low.
- **Kế hoạch 3 ngày:** thanh tiến độ `completed_days/total_days` từ `latest_study_plan`.
- **Danh sách:** bài học kế tiếp, khóa đề xuất, các bước gợi ý (`next_steps`).

Trang **xem bài học** (`xem-bai-hoc.html`, `static/js/xem-bai-hoc.js`):

- Gọi `/api/ai/personalization` để hiện nhắc học khi gián đoạn ≥ 2 ngày.
- Banner 「học theo kế hoạch AI」 khi URL có `?from=ai-plan`.
- Sau quiz: hiển thị `ai_feedback` và card gợi ý ôn từng câu sai.

**Caption:** Hình 4.16. Giao diện tab AI Cá Nhân Hóa — EduConnect *(chèn screenshot)*

---

### G. Chương 4 — Test case AI (Bảng 4.2 Black-box)

| STT | Chức năng | Hành động kiểm thử | Kết quả mong đợi | Kết quả thực tế |
|-----|-----------|---------------------|------------------|-----------------|
| 19 | Tab AI | Đăng nhập, mở tab AI, bấm Làm mới | Hiển thị segment, risk, coach_message | Đúng |
| 20 | API AI | GET `/api/ai/personalization` có session | HTTP 200, JSON `success`, có `coach_source` | Đúng |
| 21 | AI fallback | Không đặt `GEMINI_API_KEY`, `AI_COACH_MODE=auto` | `coach_source = rule_engine`, app không lỗi | Đúng |

---

### H. Chương 5 — Kết luận & hướng phát triển (đoạn gợi ý)

**Kết luận (bổ sung):** Đề tài đã triển khai thành công module AI cá nhân hóa trên nền Python Flask, chứng minh khả năng kết hợp phân tích hành vi học tập (rule-based) với cloud LLM (Gemini) trong môi trường đồ án. Cơ chế Hybrid giúp hệ thống vẫn demo được khi không có API trả phí.

**Hướng phát triển AI:**

- Ngắn hạn: fine-tune prompt theo ngành học; logging đánh giá chất lượng coach message.
- Trung hạn: gợi ý khóa học bằng embedding; tự động sinh câu hỏi quiz từ nội dung bài học.
- Dài hạn: dashboard AI cho giảng viên (nhóm at_risk); A/B test chiến lược nhắc học.

---

### I. Mục tiêu nghiên cứu (1 dòng — Mở đầu)

- **Bổ sung mục tiêu:** Tích hợp AI cá nhân hóa: phân tích tiến độ, risk score, AI Coach hybrid và gợi ý lộ trình học phù hợp hành vi người dùng.

---

### J. Sơ đồ Mermaid (Claude có thể chuyển thành hình)

```mermaid
flowchart TD
    A[Học viên mở Tab AI / Bài học] --> B[GET /api/ai/personalization]
    B --> C[app.py]
    C --> D[services/ai_personalization.py]
    D --> E[(SQLite: enrollments, lesson_progress)]
    D --> F{Risk + Segment + Gợi ý}
    F --> G{AI_COACH_MODE}
    G -->|auto + có API key| H[Gemini / Claude API]
    G -->|lỗi hoặc internal| I[Rule engine nội bộ]
    H --> J[coach_message + coach_source]
    I --> J
    J --> K[JSON → Frontend hiển thị]
```

---

## GHI CHÚ CHO CLAUDE KHI SỬA WORD

1. Giữ thuật ngữ tiếng Anh trong ngoặc lần đầu: segment, risk_score, rule_engine, coach_source.
2. Không xóa phần so sánh Flask vs Node.js nếu đã có — chỉ thêm ghi chú *EduConnect triển khai bằng Flask*.
3. Đánh số bảng/hình liên tục với tài liệu hiện có (xem Danh mục bảng/hình).
4. Sau khi chèn, nhắc người dùng **Cập nhật trường** (F9) cho Mục lục.

---

*Tài liệu sinh từ mã nguồn EduConnect: `services/ai_personalization.py`, `app.py`, `templates/tai-khoan-cua-toi.html`, `static/js/tai-khoan-cua-toi.js`, `static/js/xem-bai-hoc.js`.*
