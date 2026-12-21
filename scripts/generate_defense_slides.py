# -*- coding: utf-8 -*-
"""Tạo bộ slide PowerPoint 12 trang Bảo vệ Đồ án Tốt nghiệp EduConnect."""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "datn_figures"
OUT_PPTX = ROOT / "BaoVe_DATN_EduConnect_DoHuuTri_22050010.pptx"

NAVY = RGBColor(15, 23, 42)       # #0F172A
BLUE = RGBColor(37, 99, 235)      # #2563EB
DARK_BLUE = RGBColor(30, 58, 138) # #1E3A8A
TEAL = RGBColor(15, 118, 110)     # #0F766E
AMBER = RGBColor(180, 83, 9)      # #B45309
RED = RGBColor(185, 28, 28)       # #B91C1C
SLATE = RGBColor(71, 85, 105)     # #475569
LIGHT_BG = RGBColor(248, 250, 252)# #F8FAFC
CARD_BG = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)  # #CBD5E1
SOFT_BLUE = RGBColor(239, 246, 255)
WHITE = RGBColor(255, 255, 255)

FONT = "Segoe UI"


def _add_header(slide, title: str, subtitle: str, slide_num: int):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(11.4), Inches(0.58))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # Subtitle
    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.76), Inches(11.8), Inches(0.36))
        stf = sb.text_frame
        stf.word_wrap = True
        sp = stf.paragraphs[0]
        sr = sp.add_run()
        sr.text = subtitle
        sr.font.name = FONT
        sr.font.size = Pt(13)
        sr.font.color.rgb = SLATE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(10.5), Inches(0.32))
    fp = ft.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = "ĐATN EduConnect · Đỗ Hữu Trí (22050010) · Khoa CNTT, Robot & TTNT – ĐH Bình Dương"
    fr.font.name = FONT
    fr.font.size = Pt(10)
    fr.font.color.rgb = SLATE

    pg = slide.shapes.add_textbox(Inches(12.1), Inches(7.08), Inches(0.75), Inches(0.32))
    pp = pg.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pr = pp.add_run()
    pr.text = f"{slide_num}/12"
    pr.font.name = FONT
    pr.font.size = Pt(10)
    pr.font.bold = True
    pr.font.color.rgb = BLUE


def _add_card(slide, x, y, w, h, title, bullets, accent=BLUE, fill=CARD_BG, title_size=15, body_size=13):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    # Left accent strip
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.12), Inches(0.08), Inches(h - 0.24))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.14), Inches(w - 0.36), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(6)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = accent

    for b in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = f"• {b}"
        r.font.name = FONT
        r.font.size = Pt(body_size)
        r.font.color.rgb = NAVY


def _add_pic_fit(slide, img_path: Path, x, y, max_w, max_h):
    w_px, h_px = Image.open(img_path).size
    ratio = w_px / h_px
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    dx = x + (max_w - w) / 2
    dy = y + (max_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(dx), Inches(dy), width=Inches(w), height=Inches(h))


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TRANG BÌA
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK_BLUE
    bg.line.fill.background()

    panel = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.65), Inches(11.83), Inches(6.2))
    panel.adjustments[0] = 0.03
    panel.fill.solid()
    panel.fill.fore_color.rgb = WHITE
    panel.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(1.0), Inches(10.9), Inches(5.5))
    tf = tb.text_frame
    tf.word_wrap = True

    for txt, sz, bold, col, sp in [
        ("TRƯỜNG ĐẠI HỌC BÌNH DƯƠNG\nVIỆN TRÍ TUỆ NHÂN TẠO VÀ CHUYỂN ĐỔI SỐ\nKHOA CÔNG NGHỆ THÔNG TIN, ROBOT VÀ TRÍ TUỆ NHÂN TẠO", 14, True, SLATE, 22),
        ("BÁO CÁO BẢO VỆ ĐỒ ÁN TỐT NGHIỆP", 26, True, BLUE, 14),
        ("HỆ THỐNG QUẢN LÝ HỌC TẬP TRỰC TUYẾN SỬ DỤNG AI ĐỂ CÁ NHÂN HÓA VÀ THEO DÕI TIẾN ĐỘ HỌC TẬP CHO SINH VIÊN (EDUCONNECT)", 21, True, NAVY, 26),
        ("Sinh viên thực hiện: Đỗ Hữu Trí   |   MSSV: 22050010   |   Lớp: 25TH01", 15, True, TEAL, 8),
        ("Nền tảng: Python Flask (MVCS) · SQL Server (SSMS 21) · React Native Expo SDK 58 (Android APK) · AI Hybrid", 13, False, SLATE, 18),
        ("Thành phố Hồ Chí Minh, tháng 12 năm 2026", 13, True, SLATE, 0),
    ]:
        p = tf.paragraphs[0] if len(tf.paragraphs) == 1 and not tf.paragraphs[0].text else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(sp)
        r = p.add_run()
        r.text = txt
        r.font.name = FONT
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = col

    # =========================================================================
    # SLIDE 2: 1. LÝ DO THỰC HIỆN & Ý NGHĨA CHÍNH
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "1. Lý do thực hiện đề tài & Ý nghĩa chính", "Giải quyết hai khoảng trống thực tế của các hệ thống LMS truyền thống", 2)
    _add_card(s2, 0.55, 1.35, 6.0, 2.7, "Thực trạng & Vấn đề tồn tại", [
        "Nội dung khóa học rời rạc, thiếu kiểm soát điều kiện tiên quyết khiến sinh viên dễ học nhảy cóc và hổng kiến thức nền.",
        "Thiếu cơ chế giám sát chủ động: giảng viên chỉ biết khi sinh viên đã bỏ học quá lâu.",
        "Khóa tài khoản cứng nhắc khi vi phạm làm gián đoạn cả những môn học đang tiến triển tốt.",
    ], accent=RED, fill=LIGHT_BG)
    _add_card(s2, 6.78, 1.35, 6.0, 2.7, "Giải pháp & Tính mới của EduConnect", [
        "Sắp xếp Topo (Kahn) trên đồ thị DAG + điểm ưu tiên mở khóa đúng lộ trình từng học viên.",
        "Cơ chế Study Gate khóa bài kiểm tra nếu chưa đọc tài liệu & xem video bài giảng.",
        "Máy trạng thái nhắc học 3 lần (3/5/7 ngày), hỗ trợ Học bù hoặc Hủy kết quả môn + Đơn xem xét.",
    ], accent=BLUE, fill=SOFT_BLUE)
    _add_card(s2, 0.55, 4.25, 12.23, 2.55, "Ý nghĩa khoa học & Ý nghĩa thực tiễn", [
        "Khoa học: Kết hợp minh bạch giữa thuật toán đồ thị (Kahn), chấm điểm rủi ro đa nhân tố có kiểm soát biên (f1+f2+f3) và AI Hybrid (Gemini/Claude + Rule Fallback).",
        "Thực tiễn: Chuẩn hóa quy trình sư phạm khép kín từ gợi ý lộ trình → giám sát chuyên cần → học bù/giải trình trên cả Web Portal và Mobile Android APK.",
        "Tối ưu chi phí vận hành: Có lớp Cache TTL 300s và cơ chế chuyển đổi tức thì sang AI nội bộ miễn phí khi mất kết nối Cloud LLM.",
    ], accent=TEAL, fill=CARD_BG)

    # =========================================================================
    # SLIDE 3: 2. MỤC TIÊU CHÍNH & PHẠM VI SẢN PHẨM
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "2. Mục tiêu chính & Phạm vi sản phẩm hoàn thiện", "Ba trụ cột đồng bộ giữa Backend, CSDL SQL Server và ứng dụng đa nền tảng", 3)
    _add_card(s3, 0.55, 1.35, 5.9, 5.45, "4 Mục tiêu cốt lõi của đề tài", [
        "Xây dựng nền tảng LMS đa vai trò (Khách, Sinh viên, Giảng viên, Trợ giảng, Quản trị viên) với phân quyền RBAC chặt chẽ.",
        "Chuẩn hóa CSDL Microsoft SQL Server (SSMS 21) gồm 36 bảng quan hệ, lớp tương thích kép SQLite/SQL Server (db_adapter.py).",
        "Tích hợp phân hệ AI Hybrid cá nhân hóa lộ trình tiên quyết, dự báo rủi ro bỏ học, nhắc học 3 lần và xếp hạng 5 cấp.",
        "Phát triển đồng bộ Web Portal (129 routes) và Mobile App (React Native Expo SDK 58) đóng gói thành file Android APK độc lập.",
    ], accent=DARK_BLUE, fill=LIGHT_BG, body_size=13.5)
    _add_card(s3, 6.75, 1.35, 6.0, 2.55, "Quy mô học liệu & Dữ liệu thực nghiệm", [
        "14 khóa học hoàn chỉnh (ID 1–5, 15–23), 70 bài giảng, 137 tài liệu Markdown, 208 câu hỏi trắc nghiệm.",
        "6 chương trình đào tạo và 16 liên kết môn tiên quyết (DAG).",
        "Tài khoản đối chứng chuẩn hóa: Demo1 (hoàn thành 100%) & Demo2 (hủy môn chờ xem xét).",
    ], accent=TEAL, fill=CARD_BG)
    _add_card(s3, 6.75, 4.10, 6.0, 2.70, "Chỉ tiêu chất lượng & Kiểm thử đạt được", [
        "Backend Python 3.10.11 / Flask 3.1.3: 10/10 Integration Tests PASS.",
        "Mobile TypeScript (tsc --noEmit): 0 lỗi biên dịch; Build EAS Android APK thành công.",
        "Bảo mật mật khẩu PBKDF2-SHA256, truy vấn tham số hóa, xác thực kép Session + Bearer Token.",
    ], accent=BLUE, fill=SOFT_BLUE)

    # =========================================================================
    # SLIDE 4: 3. CƠ SỞ LÝ THUYẾT & KIẾN TRÚC CÔNG NGHỆ
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "3. Cơ sở lý thuyết & Kiến trúc tổng thể 4 tầng", "Nền tảng thuật toán, phân quyền RBAC và kiến trúc hệ thống EduConnect", 4)
    _add_card(s4, 0.55, 1.35, 4.55, 5.45, "Nền tảng lý thuyết áp dụng", [
        "RBAC 4 vai trò: Phân tách quyền chặt chẽ theo ngữ cảnh khóa học và hệ thống.",
        "Đồ thị có hướng không chu trình (DAG) & Thuật toán Kahn: Sắp xếp thứ tự môn học thỏa mãn điều kiện tiên quyết.",
        "Mô hình chấm điểm Risk Score tuyến tính chặn biên [0, 100] dựa trên tiến độ, số môn đình trệ và ngày nghỉ.",
        "AI Hybrid: Kết hợp tầng xác định (Rule/Graph) với Cloud LLM (Gemini/Claude) qua Cache TTL 300s.",
    ], accent=DARK_BLUE, fill=LIGHT_BG, body_size=12.5)
    _add_pic_fit(s4, FIG_DIR / "fig_system_arch_4tier.png", 5.3, 1.30, 7.5, 5.55)

    # =========================================================================
    # SLIDE 5: 4. PHÂN TÍCH USE CASE TỔNG QUÁT & CHỨC NĂNG CHÍNH
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "4. Phân tích Use Case tổng quát & Các chức năng chính", "6 phân hệ nghiệp vụ với 30 Use Case và 5 nhóm tác nhân tương tác", 5)
    _add_card(s5, 0.55, 1.35, 4.85, 5.45, "Các tác nhân & Chức năng chính", [
        "Khách: Xem khóa học, đăng ký tài khoản, đăng nhập.",
        "Người dùng (Sinh viên): Học bài giảng (Study Gate), làm quiz tự động, xem lộ trình AI, học ở nhà, ứng tuyển trợ giảng.",
        "Giảng viên & Trợ giảng: Mở/quản lý khóa học, soạn bài tập, xét duyệt đơn trợ giảng, duyệt đơn xem xét hủy môn.",
        "Quản trị viên: Duyệt mở khóa học, quản lý tài khoản/vai trò, điều khiển công tắc AI.",
        "Mô-đun AI: Đề xuất lộ trình, cảnh báo 3 lần, sinh nhận xét Hybrid.",
    ], accent=BLUE, fill=LIGHT_BG, body_size=12.5)
    _add_pic_fit(s5, FIG_DIR / "weekly_tuan3_1.png", 5.55, 1.25, 7.25, 5.65)

    # =========================================================================
    # SLIDE 6: 5. PHÂN TÍCH CHI TIẾT MỐI QUAN HỆ «include» & «extend»
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "5. Phân tích Use Case: Mối quan hệ «include» và «extend»", "Làm rõ luồng bắt buộc («include») và luồng mở rộng có điều kiện («extend»)", 6)
    _add_card(s6, 0.55, 1.35, 5.35, 2.65, "Mối quan hệ «include» (Bắt buộc thực thi)", [
        "UC08. Học bài giảng ──«include»──▶ UC09. Ghi nhận tiến độ học tập (mỗi lần hoàn thành tài liệu/video đều bắt buộc cập nhật tiến độ & Study Gate).",
        "UC11. Làm bài tập / trắc nghiệm ──«include»──▶ UC12. Chấm điểm tự động (mỗi lượt nộp bài bắt buộc chạy chấm điểm & cập nhật Quality Score).",
    ], accent=BLUE, fill=SOFT_BLUE, body_size=12.5)
    _add_card(s6, 0.55, 4.18, 5.35, 2.62, "Mối quan hệ «extend» (Mở rộng có điều kiện)", [
        "UC10. Đặt câu hỏi trong bài học ──«extend»──▶ UC08. Học bài giảng (chỉ kích hoạt khi sinh viên có nhu cầu hỏi đáp trong lúc học).",
        "UC25. Theo dõi trạng thái đơn ──«extend»──▶ UC24. Ứng tuyển làm trợ giảng (mở rộng sau khi đã nộp hồ sơ ứng tuyển).",
    ], accent=AMBER, fill=LIGHT_BG, body_size=12.5)
    _add_pic_fit(s6, FIG_DIR / "weekly_tuan3_3.png", 6.1, 1.25, 6.75, 5.65)

    # =========================================================================
    # SLIDE 7: 6. CHƯƠNG 3 — KIẾN TRÚC MVCS & CSDL SQL SERVER (36 BẢNG)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "6. Thiết kế hệ thống: Mô hình MVCS & CSDL SQL Server (36 bảng)", "Phân tầng rõ ràng và mở rộng lược đồ dữ liệu cho hệ sinh thái học tập AI", 7)
    _add_card(s7, 0.55, 1.35, 4.55, 5.45, "Các bảng cốt lõi mở rộng trên SSMS 21", [
        "course_prerequisites: Lưu đồ thị tiên quyết (bắt buộc / khuyến nghị).",
        "lesson_study_tracking: Lưu trạng thái Study Gate (đã xem tài liệu, video, thời gian học).",
        "learner_monitoring_logs: Nhật ký tập trung (heartbeat 20s, chuyển tab, học bù).",
        "course_review_requests: Lưu quy trình hủy môn (awaiting_appeal → pending → approved/rejected).",
        "student_rank_history & home_study_*: Xếp hạng 5 cấp & góc học ở nhà.",
    ], accent=TEAL, fill=LIGHT_BG, body_size=12.2)
    _add_pic_fit(s7, FIG_DIR / "fig_sqlserver_erd_new.png", 5.25, 1.28, 7.6, 5.6)

    # =========================================================================
    # SLIDE 8: CHƯƠNG 3 — THUẬT TOÁN SẮP XẾP TOPO (KAHN) & PRIORITY_SCORE
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "7. Thiết kế thuật toán: Sắp xếp Topo (Kahn) & Priority_Score", "Xây dựng lộ trình học tập cá nhân hóa và xử lý chu trình tiên quyết", 8)
    _add_card(s8, 0.55, 1.35, 4.65, 5.45, "Nguyên lý hoạt động thuật toán", [
        "Tính Priority_Score(c) từ độ phổ biến, lượt quan tâm, mức tương đồng danh mục, số môn mở khóa (unlock_bonus) và trạng thái đang học.",
        "Lọc tập ứng viên Ready: mọi môn tiên quyết bắt buộc đều thuộc tập đã xong (placed).",
        "Sắp xếp giảm dần theo (đang học → Priority_Score → tổng học viên), gán roadmap_order và thêm vào placed.",
        "Phòng chống treo khi có chu trình ẩn: khi remaining còn nhưng ready rỗng, tự động phá thế bế tắc trong O(V²).",
    ], accent=BLUE, fill=LIGHT_BG, body_size=12.5)
    _add_pic_fit(s8, FIG_DIR / "fig_algo_topo_roadmap.png", 5.35, 1.28, 7.5, 5.6)

    # =========================================================================
    # SLIDE 9: CHƯƠNG 3 — RISK SCORE, GIÁM SÁT 3 LẦN & AI HYBRID
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "8. Thiết kế thuật toán: Risk Score, Máy trạng thái & AI Hybrid", "Phát hiện sớm nguy cơ bỏ học, hỗ trợ học bù và tối ưu chi phí LLM", 9)
    _add_pic_fit(s9, FIG_DIR / "fig_ai_monitoring_state.png", 0.5, 1.30, 6.2, 5.55)
    _add_pic_fit(s9, FIG_DIR / "fig_hybrid_ai_flow.png", 6.85, 1.30, 6.0, 5.55)

    # =========================================================================
    # SLIDE 10: CHƯƠNG 3 — LUỒNG XỬ LÝ (SEQUENCE) & GIAO DIỆN ĐA NỀN TẢNG
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _add_header(s10, "9. Thiết kế tương tác: Sequence & Kiến trúc Mobile App", "Luồng hủy môn – xem xét (Demo2) và điều hướng 6 màn hình Android APK", 10)
    _add_pic_fit(s10, FIG_DIR / "fig_seq_cancel_review.png", 0.5, 1.30, 6.3, 5.55)
    _add_pic_fit(s10, FIG_DIR / "fig_mobile_nav_apk.png", 6.95, 1.30, 5.9, 5.55)

    # =========================================================================
    # SLIDE 11: KẾT QUẢ THỰC NGHIỆM & CHUẨN BỊ DEMO TRỰC TIẾP (1 SLIDE TRƯỚC DEMO)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _add_header(s11, "10. Kết quả thực nghiệm & Kịch bản Demo trực tiếp", "Dữ liệu sạch trên SQL Server, 10/10 tests PASS, sẵn sàng Demo Web + Android APK", 11)
    _add_card(s11, 0.55, 1.32, 5.55, 5.50, "Dữ liệu & Kịch bản Demo chuẩn bị sẵn", [
        "CSDL sạch: 14 khóa học, 70 bài, 137 tài liệu, 208 bài tập; 10/10 unittest PASS; 0 lỗi TypeScript.",
        "Demo 1 (Demo1@gmail.com / 123456): Lộ trình Topo DAG, hoàn thành 100% CTĐT, Study Gate, Học bù gỡ cảnh báo.",
        "Demo 2 (Demo2@gmail.com / 123456): Môn bị hủy sau 3 lần nhắc & gửi đơn xem xét cho Giảng viên.",
        "Admin Portal: Công tắc chuyển AI Nội bộ ↔ AI Gemini + duyệt khóa học.",
        "Android APK (Build f07df3d1): Khóa học có Bộ lọc, Học tập, Xếp hạng & Hồ sơ cá nhân đầy đủ.",
    ], accent=TEAL, fill=SOFT_BLUE, body_size=12.2)
    _add_pic_fit(s11, FIG_DIR / "fig_4_17_dag_roadmap.jpg", 6.25, 1.32, 4.1, 5.50)
    _add_pic_fit(s11, FIG_DIR / "fig_4_22_android_dashboard.jpg", 10.45, 1.32, 2.4, 5.50)

    # =========================================================================
    # SLIDE 12: KẾT LUẬN, HẠN CHẾ & HƯỚNG PHÁT TRIỂN
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _add_header(s12, "11. Kết luận, Hạn chế & Hướng phát triển", "Tổng kết đồ án tốt nghiệp EduConnect và định hướng mở rộng", 12)
    _add_card(s12, 0.55, 1.35, 5.95, 2.65, "Kết luận đạt được", [
        "Hoàn thiện hệ thống LMS đa nền tảng (Web Flask MVCS + SQL Server 36 bảng + Android APK).",
        "Giải quyết triệt để bài toán gợi ý lộ trình tiên quyết (Topo Kahn) và giám sát chuyên cần nhân văn (Study Gate, Học bù, Xem xét hủy môn).",
    ], accent=TEAL, fill=SOFT_BLUE, body_size=12.5)
    _add_card(s12, 0.55, 4.18, 5.95, 2.62, "Hạn chế nhìn nhận trung thực", [
        "Dữ liệu kiểm chứng AI chủ yếu từ 600 hồ sơ mô phỏng và kịch bản Demo1/Demo2; trọng số 45/35/20 gán theo kinh nghiệm.",
        "Chưa phân phối bản iOS (.ipa) do yêu cầu Apple Developer; bản Web LAN cần bổ sung CSRF, Rate Limiting, Refresh Token & HTTPS khi lên Production.",
    ], accent=AMBER, fill=LIGHT_BG, body_size=12.0)
    _add_card(s12, 6.75, 1.35, 6.0, 3.85, "Hướng phát triển tiếp theo", [
        "Thu thập dữ liệu học kỳ thực tế để huấn luyện mô hình ML (XGBoost / Logistic Regression) tự động hóa trọng số dự báo bỏ học.",
        "Chuyển lớp db_adapter.py sang SQLAlchemy ORM khi vận hành dài hạn trên SQL Server.",
        "Triển khai Production trên HTTPS (Waitress/Gunicorn + Nginx), gửi OTP qua Email/SMS thực tế.",
        "Phát hành bản iOS & mở rộng phân hệ thanh toán cổng VNPAY/MoMo.",
    ], accent=BLUE, fill=CARD_BG, body_size=12.5)

    thanks = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.75), Inches(5.38), Inches(6.0), Inches(1.42))
    thanks.adjustments[0] = 0.08
    thanks.fill.solid()
    thanks.fill.fore_color.rgb = DARK_BLUE
    thanks.line.fill.background()
    ttf = thanks.text_frame
    ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tp = ttf.paragraphs[0]
    tp.alignment = PP_ALIGN.CENTER
    tr = tp.add_run()
    tr.text = "TRÂN TRỌNG CẢM ƠN QUÝ THẦY CÔ HỘI ĐỒNG!\nXin mời chuyển sang phần Demo trực tiếp hệ thống."
    tr.font.name = FONT
    tr.font.size = Pt(15)
    tr.font.bold = True
    tr.font.color.rgb = WHITE

    prs.save(str(OUT_PPTX))
    print(f"Generated 12-slide presentation: {OUT_PPTX}")


if __name__ == "__main__":
    build()
