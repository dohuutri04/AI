# Giai thich nhanh cac file chinh

Tai lieu nay tom tat 3 file ban dang mo: `app.py`, `database.sql`, `README.md`.

## 1) `app.py` co gi?

`app.py` la file backend trung tam (Flask entrypoint), xu ly hau het logic cua he thong:

- Khoi tao app Flask, ket noi SQLite, helper cho DB.
- Kiem tra quyen (`login_required`, `admin_required`) va context nguoi dung.
- Toan bo route cho:
  - Public: trang chu, danh sach khoa hoc, tim kiem, lien he, auth.
  - User: tai khoan, dang ky khoa hoc, hoc bai, nop quiz, AI profile.
  - Instructor: tao/sua/xoa khoa hoc, bai hoc, tai lieu, bai tap.
  - Admin: quan ly user/course/category/yeu cau rut-nap/xoa tai khoan.
  - Mobile API: cac endpoint bat dau bang `/api/mobile/...`.
- Tich hop AI personalization qua service `services/ai_personalization.py`.
- Co them cac nghiep vu mo rong:
  - teacher recruitment (dang tin, ung tuyen, moi giang vien),
  - quan ly file dinh kem theo khoa hoc (`/them-file-khoa-hoc`, `/xoa-file-khoa-hoc`),
  - luong vi (nap/rut) voi admin duyet.

Noi ngan gon: neu can sua hanh vi he thong, thuong se sua o `app.py` truoc.

---

## 2) `database.sql` co gi?

`database.sql` la file schema + seed du lieu khoi tao cho SQLite.

### Phan schema (cau truc bang)

Bao gom cac nhom bang chinh:

- Nguoi dung va quyen: `users`
- Khoa hoc: `categories`, `courses`, `lessons`
- Noi dung hoc: `lesson_materials`, `lesson_exercises`
- Tien do/tuong tac: `enrollments`, `reviews`
- He thong ho tro: `contacts`, `password_resets`, `wallet_transactions`
- Mo rong giang vien: `course_teachers`, `course_teacher_invitations`
- Tuyen giang vien: `teacher_job_posts`, `teacher_applications`, `teacher_application_attachments`

### Phan seed data

- Chen danh muc mau.
- Chen user/khoa hoc/bai hoc mau.
- Chen tai lieu, bai tap quiz, review, giao dich vi.
- Chen admin mac dinh neu chua co.

Noi ngan gon: `database.sql` dinh nghia "du lieu duoc luu nhu the nao" va "du lieu mau ban dau".

---

## 3) `README.md` co gi?

`README.md` la tai lieu tong quan du an:

- Gioi thieu EduConnect va cong nghe su dung.
- Cau truc thu muc.
- Cach cai dat/chay (`pip install`, `python app.py`).
- Mo ta cac trang va API chinh.
- Thong tin design system va tai khoan demo.
- Cac huong mo rong de phat trien them.

Noi ngan gon: README dung de onboard nhanh nguoi moi vao du an.

---

## Nen doc file nao khi can lam viec gi?

- Sua logic route, loi API, quyen truy cap -> doc `app.py`.
- Sua bang/cot du lieu, them table moi -> doc `database.sql`.
- Muon hieu tong quan, cach chay du an -> doc `README.md`.

---

## 4) Cac folder chinh co gi?

### `templates/`

Chua cac file HTML (Jinja2) render giao dien web:
- Trang public (`trang-chu`, `khoa-hoc`, `lien-he`, ...)
- Trang tai khoan nguoi dung
- Trang chinh sua khoa hoc/bai hoc
- Trang admin (`templates/admin/...`)

Neu can sua bo cuc/noi dung giao dien server-rendered, sua o day.

### `static/`

Tai nguyen tinh frontend:
- `static/css/`: style
- `static/js/`: logic giao dien (fetch API, tabs, form submit, ...)
- `static/images/`: anh giao dien
- `static/files/`: file upload (vi du file dinh kem khoa hoc, ho so ung tuyen)

Neu can sua UI/UX tren browser, thuong sua `static/css` va `static/js`.

### `services/`

Chua cac module nghiep vu tach rieng khoi `app.py`, vi du:
- `ai_personalization.py`: logic AI profile/coaching/recommendation
- `upload_service.py`: ho tro upload

Folder nay dung de giam do lon cua `app.py`, de test va bao tri de hon.

### `scripts/`

Chua script phu tro van hanh/bao cao/test nhanh:
- script tao docx, format report
- smoke test

Khong phai luong runtime chinh cua web app, chu yeu de ho tro.

### `tests/`

Chua test tu dong cho mot so nghiep vu.
Khi can verify nhanh sau khi sua backend, nen chay test trong folder nay.

### `docs/`

Chua tai lieu du an (huong dan, mo ta, ghi chu).
File ban dang xem (`giai-thich-cac-file-chinh.md`) nam trong folder nay.

### `mobile/`

Phan ung dung mobile (tach biet voi web Flask), gom:
- code React Native/Expo (screens, context, navigation)
- API client goi backend Flask

Neu ban dang lam web thi co the bo qua folder nay; neu lam app mobile thi day la codebase chinh.

### `admin` (nam trong `templates/admin/`)

Khong phai folder goc rieng, nhung la khu vuc giao dien quan tri:
- quan ly users/courses/categories
- duyet nap-rut
- duyet yeu cau xoa tai khoan

---

## Tom tat nhanh theo muc dich

- Muon sua backend/API/quyen: `app.py` + `services/`
- Muon sua giao dien web: `templates/` + `static/`
- Muon sua DB: `database.sql`
- Muon sua mobile app: `mobile/`
- Muon doc tai lieu du an: `docs/` + `README.md`

