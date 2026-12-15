# 🎓 EduConnect — Hệ Thống Quản Lý Học Tập Trực Tuyến Tích Hợp AI & Ứng Dụng Di Động

> **Hệ thống quản lý học tập trực tuyến sử dụng AI để cá nhân hóa lộ trình, giám sát tiến độ học viên và ứng dụng di động đa nền tảng**

EduConnect là nền tảng học tập trực tuyến hoàn chỉnh gồm **Web Portal (Học viên / Giảng viên / Trợ giảng / Admin)**, lõi **AI Hybrid (Google Gemini + Rule-Based Engine)**, cơ sở dữ liệu **Microsoft SQL Server (SSMS 21 — 36 bảng)** và **Ứng dụng di động React Native (Expo SDK 58)** đóng gói độc lập thành tệp **Android `.apk`**.

---

## ✨ Tính Năng Nổi Bật

- **Lộ trình học tập cá nhân hóa (DAG Topo Sort):** Đề xuất môn học theo quan hệ tiên quyết (`course_prerequisites`), ưu tiên theo độ quan tâm/số lượng học viên và tự động gợi ý **chương trình đào tạo kế tiếp** khi học xong 100% chương trình hiện tại.
- **Cổng học tập bắt buộc (Study Gate) & Quiz 3 ngày:** Học viên phải xem tài liệu Markdown / bài giảng mới mở khóa làm bài tập & trắc nghiệm (tự động chấm điểm và lập kế hoạch ôn 3 ngày).
- **Xếp hạng 5 cấp & Đánh giá Tin cậy – Chất lượng:** Tính điểm XP, `Rank` 5 cấp bậc, `Trust Score` (0–100), `Quality Score` (0–100) và **Bảng xếp hạng** công khai (`/bang-xep-hang`).
- **AI Giám sát 3 lần – Học bù – Hủy kết quả môn học & Xem xét:**
  - Tính **Risk Score** \(R = f_1 + f_2 + f_3\) và gửi cảnh báo lần 1 → 2 → 3 khi học viên gián đoạn.
  - Học viên có thể thực hiện **Học bù** để gỡ cảnh báo và phục hồi độ tin cậy.
  - Nếu vi phạm quá 3 lần, AI **chỉ hủy kết quả môn học vi phạm** *(không khóa tài khoản đăng nhập)*; học viên xem rõ **Lý do bị hủy + Lịch sử nhắc nhở** và gửi **Đơn xem xét** cho giảng viên **Duyệt cho học lại** hoặc **Không duyệt (buộc đăng ký lại từ đầu)**.
- **Trung tâm Thông báo (`/thong-bao`):** Cập nhật cảnh báo AI, thông báo đơn xem xét gửi trực tiếp cho giảng viên phụ trách để duyệt tại chỗ, tự động đánh dấu đã đọc khi mở xem.
- **AI Hybrid & Công tắc chuyển đổi tại Admin:** Kết hợp **Google Gemini (`gemini-3.5-flash-lite`)** với **AI Nội bộ (`rule_engine_v1`)** fallback tức thì; Admin có công tắc bật/tắt và nhập API Key trực tiếp ngay trên `/admin`.
- **Quản lý hồ sơ cá nhân tự do (`/tai-khoan#profile`):** Học viên tự do chỉnh sửa Họ tên, Email, Số điện thoại, Giới thiệu và Thông tin ngân hàng rút tiền.
- **Mobile App (Expo SDK 58 / Android `.apk`):** Đồng bộ REST API qua Bearer Token với Web & SQL Server.

---

## 📁 Cấu Trúc Thư Mục

```text
educonnect/
├── app.py                        # Flask backend (127 routes Web & Mobile REST API)
├── database_mssql.sql            # Script khởi tạo 36 bảng trên Microsoft SQL Server (SSMS 21)
├── database.sql                  # Schema nền SQLite
├── mssql_config.json             # Cấu hình kết nối SQL Server (pyodbc / ODBC Driver 17)
├── .env.example                  # Mẫu biến môi trường (GEMINI_API_KEY, GEMINI_MODEL, AI_COACH_MODE)
│
├── services/
│   ├── ai_personalization.py     # Risk Score, Topo DAG, Hybrid AI (Gemini / Claude / Rule Fallback)
│   ├── learning_ecosystem.py     # Study Gate, Rank, Evaluation, Giám sát 3 lần, Học bù, Appeals
│   ├── db_adapter.py             # Lớp tương thích kép SQL Server (pyodbc) & SQLite
│   ├── curriculum_seed.py        # Dữ liệu 19 khóa, 73 bài, 138 tài liệu, 208 bài tập, 6 CTĐT
│   └── upload_service.py         # Xử lý tải lên học liệu & minh chứng
│
├── scripts/
│   ├── migrate_sqlite_to_mssql.py
│   ├── seed_rich_curriculum.py
│   ├── seed_demo_accounts.py     # Khởi tạo Demo1@gmail.com & Demo2@gmail.com
│   ├── generate_datn_diagrams.py # Sinh sơ đồ/biểu đồ tiếng Việt (220 DPI)
│   └── generate_datn_educonnect.py # Sinh file báo cáo DATN_DoHuuTri_2205010.docx
│
├── templates/ & static/          # Giao diện Web Student, Instructor Studio, Admin Portal
├── mobile/                       # Ứng dụng di động React Native 0.88.2 + Expo SDK 58
│   ├── App.tsx
│   ├── app.json                  # Config Android (usesCleartextTraffic: true) & iOS
│   ├── eas.json                  # Cấu hình EAS Cloud Build (.apk)
│   ├── package.json
│   └── src/
│       ├── context/              # AuthContext, ThemeContext, ToastContext
│       ├── navigation/           # AppNavigator
│       ├── services/api.ts       # Gọi REST API từ thiết bị di động
│       └── screens/              # Auth, Dashboard, Courses, CourseDetail, Learning, Leaderboard, Recruitment, Settings
│
├── tests/                        # Bộ kiểm thử tự động (unittest)
├── docs/datn_figures/            # 56 hình ảnh/biểu đồ phục vụ ĐATN
└── DATN_DoHuuTri_2205010.docx    # Báo cáo Đồ án Tốt nghiệp hoàn chỉnh
```

---

## 🖥️ Hướng Dẫn Cài Đặt Backend Web & SQL Server

### 1. Yêu cầu hệ thống
- Python **3.10+**
- **Microsoft SQL Server** + **SQL Server Management Studio 21 (SSMS 21)** + **ODBC Driver 17 for SQL Server**
- *(Tùy chọn)* API Key Google Gemini từ https://aistudio.google.com/apikey

### 2. Cài đặt thư viện Python
```powershell
pip install flask werkzeug pyodbc
```
*(Nếu muốn chạy lại script sinh file Word báo cáo & biểu đồ: `pip install python-docx matplotlib pillow`.)*

### 3. Cấu hình cơ sở dữ liệu SQL Server
1. Tạo database tên `EduConnect` trong SSMS 21 và chạy script [database_mssql.sql](database_mssql.sql) (hoặc chạy `python scripts/migrate_sqlite_to_mssql.py`).
2. Kiểm tra file [mssql_config.json](mssql_config.json) khớp với instance SQL Server trên máy bạn (mặc định `.\SQLEXPRESS`, `EduConnect`, `trusted_connection: true`).
3. Khởi tạo kho học liệu & 2 tài khoản demo:
   ```powershell
   python scripts/seed_rich_curriculum.py
   python scripts/seed_demo_accounts.py
   ```

### 4. Cấu hình AI Gemini *(tùy chọn)*
Sao chép `.env.example` thành `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
AI_CLOUD_PROVIDER=gemini
AI_COACH_MODE=gemini
```
*(Hoặc bỏ qua bước này và dán trực tiếp key ngay trên giao diện Admin `/admin`.)*

### 5. Khởi chạy Backend Flask
```powershell
python app.py
```
- Truy cập Web trên máy tính: `http://127.0.0.1:5000`
- Máy chủ lắng nghe `0.0.0.0:5000` để thiết bị di động trong cùng mạng LAN kết nối được.

---

## 📱 Hướng Dẫn Cài Đặt & Chạy Mobile App (`mobile/`)

Ứng dụng di động được phát triển bằng **React Native `0.88.2`**, **Expo SDK `58`** (`expo ^58.1.2`), cấu hình sẵn `usesCleartextTraffic: true` trong [mobile/app.json](mobile/app.json) để kết nối API Flask qua mạng LAN.

### Cách 1: Cài đặt trực tiếp file Android `.apk` (Không cần Expo Go)
1. Tải tệp `.apk` được đóng gói từ **EAS Build** (`profile: preview`, ví dụ Build ID `0b5012ad-9622-4d02-a65d-55a14eb65152`) hoặc tự build bản mới:
   ```powershell
   cd mobile
   npm install
   npm install -g eas-cli
   eas login
   eas build -p android --profile preview
   ```
2. Chép tệp `.apk` vào điện thoại Android, bật **Cho phép cài đặt ứng dụng từ nguồn này** và tiến hành cài đặt (`vn.educonnect.app`).
3. Đảm bảo điện thoại Android và máy tính chạy `python app.py` đang kết nối **cùng một mạng Wi-Fi**.
4. Lấy IP LAN của máy tính (chạy `ipconfig` trên Windows để lấy địa chỉ IPv4, ví dụ `192.168.1.25`).
5. Mở app **EduConnect** trên điện thoại → vào tab **Cài đặt (Settings)** → nhập API URL dạng `http://192.168.1.25:5000` → bấm **Lưu API URL** → bấm **Kiểm tra kết nối backend** để xác nhận kết nối thành công.

### Cách 2: Chạy & phát triển trực tiếp từ mã nguồn (`mobile/`)
1. Yêu cầu **Node.js 20+ (LTS)** và npm.
2. Cài đặt gói phụ thuộc & kiểm tra TypeScript:
   ```powershell
   cd mobile
   npm install
   npx tsc --noEmit
   ```
3. Khởi chạy Expo Dev Server:
   ```powershell
   npx expo start --lan
   ```
   - Để build bản chạy nội bộ Android/iOS trên simulator hoặc thiết bị thật:
     ```powershell
     eas build -p android --profile preview
     # Hoặc iOS (yêu cầu tài khoản Apple Developer):
     eas build -p ios --profile preview
     ```

---

## 🔑 Tài Khoản Demo & Kiểm Thử Nhanh

| Vai trò | Email | Mật khẩu | Trạng thái / Kịch bản |
|---------|-------|----------|------------------------|
| **Quản trị viên (Admin)** | `admin@educonnect.vn` | `admin123` | Quản lý toàn hệ thống, công tắc AI Nội bộ ⇄ Gemini (`/admin`) |
| **Giảng viên khóa Web** | `an.nguyen@educonnect.vn` | `123456` | Nhận thông báo & duyệt/từ chối đơn xem xét học lại (`/thong-bao`, `/chinh-sua-khoa-hoc/1`) |
| **Học viên hoàn thành CT** | `Demo1@gmail.com` | `123456` | Đã xong CT Web & UI/UX, AI đề xuất chương trình tiếp theo |
| **Học viên bị hủy môn** | `Demo2@gmail.com` | `123456` | Khóa 1 bị hủy sau 3 lần nhắc (vẫn đăng nhập được để xem lý do, lịch sử nhắc & gửi đơn xem xét) |

---

## 🧪 Kiểm Thử Tự Động

```powershell
# Kiểm thử toàn bộ Backend, Study Gate, Giám sát AI & Mobile API
python -m unittest discover -s tests -v

# Kiểm tra biên dịch TypeScript của Mobile App
cd mobile
npx tsc --noEmit
```
