"""
Seed dữ liệu khóa học phong phú gồm:
- Bổ sung tài liệu học (Markdown) & bài tập trắc nghiệm có giải thích cho các khóa học hiện có
- Tạo thêm 9 khóa học mới theo 3 cấp độ (beginner -> intermediate -> advanced)
- Thiết lập cây môn học tiên quyết & 6 chương trình đào tạo rõ ràng cho lộ trình AI giám sát
"""

EXISTING_COURSE_LESSON_CONTENT = {
    1: {
        "HTML Nâng Cao - Semantic & Form": {
            "materials": [
                (
                    "Thẻ Semantic HTML5 & Chuẩn SEO",
                    "document",
                    "# Semantic HTML5\n\n## Vì sao cần Semantic HTML?\nThẻ ngữ nghĩa giúp **trình duyệt**, **trình đọc màn hình (Accessibility)** và **công cụ tìm kiếm (SEO)** hiểu chính xác vai trò từng vùng nội dung.\n\n- `<header>`: Phần đầu trang hoặc đầu bài viết\n- `<nav>`: Thanh điều hướng chính\n- `<main>`: Nội dung trọng tâm duy nhất của trang\n- `<article>`: Khối nội dung độc lập (bài viết, sản phẩm)\n- `<section>`: Phân đoạn nội dung theo chủ đề\n- `<footer>`: Chân trang chứa bản quyền, liên hệ",
                ),
                (
                    "Thiết kế Form & Validation trong HTML5",
                    "document",
                    "# Form HTML5 Chuẩn Thực Tế\n\n```html\n<form action=\"/register\" method=\"POST\">\n  <label for=\"email\">Email</label>\n  <input id=\"email\" type=\"email\" required placeholder=\"hocvien@educonnect.vn\">\n  <input type=\"password\" minlength=\"6\" required>\n  <button type=\"submit\">Đăng ký</button>\n</form>\n```\n\n## Thuộc tính Validation hay dùng\n- `required`: Bắt buộc nhập\n- `minlength` / `maxlength`: Giới hạn độ dài\n- `pattern`: Kiểm tra bằng biểu thức chính quy (Regex)\n- `type=\"email\" | \"number\" | \"date\"`: Ràng buộc định dạng tự động",
                ),
            ],
            "exercises": [
                (
                    "Thẻ HTML5 nào đại diện cho phần nội dung chính duy nhất của trang?",
                    "<section>",
                    "<main>",
                    "<article>",
                    "<aside>",
                    "B",
                    "<main> dùng để bọc nội dung trọng tâm duy nhất trên trang web, giúp AI và trình đọc màn hình định vị nhanh.",
                ),
                (
                    "Thuộc tính nào bắt buộc người dùng phải điền ô input trước khi submit form?",
                    "validate",
                    "mandatory",
                    "required",
                    "checked",
                    "C",
                    "Thuộc tính `required` kích hoạt kiểm tra rỗng mặc định của trình duyệt khi gửi form.",
                ),
                (
                    "Cặp thẻ nào liên kết nhãn mô tả với ô nhập liệu để tăng Accessibility?",
                    "<label for='id'> và <input id='id'>",
                    "<span> và <input name>",
                    "<title> và <input>",
                    "<p> và <input type>",
                    "A",
                    "Thuộc tính `for` của `<label>` trùng với `id` của `<input>` giúp người dùng click vào nhãn để focus ô nhập.",
                ),
            ],
        },
        "CSS Căn Bản - Selector & Box Model": {
            "materials": [
                (
                    "Hệ thống CSS Selector & Độ ưu tiên (Specificity)",
                    "document",
                    "# CSS Selectors & Specificity\n\n## Thứ tự ưu tiên từ cao xuống thấp\n1. Inline style (`style=\"...\"`) — 1000 điểm\n2. ID selector (`#header`) — 100 điểm\n3. Class / Attribute / Pseudo-class (`.btn`, `:hover`) — 10 điểm\n4. Element / Pseudo-element (`p`, `::before`) — 1 điểm\n\n> Mẹo thực chiến: Hạn chế dùng `!important` để tránh xung đột CSS khi dự án lớn dần.",
                ),
                (
                    "Làm chủ CSS Box Model",
                    "document",
                    "# CSS Box Model\n\nMỗi phần tử HTML là một hình hộp gồm 4 lớp từ trong ra ngoài:\n1. **Content**: Vùng chứa chữ/ảnh (`width`, `height`)\n2. **Padding**: Khoảng đệm bên trong viền\n3. **Border**: Đường viền bao quanh\n4. **Margin**: Khoảng cách bên ngoài tới phần tử khác\n\n```css\n* {\n  box-sizing: border-box;\n}\n```\n`box-sizing: border-box` giúp `width` đã bao gồm cả `padding` và `border`, tránh vỡ layout.",
                ),
            ],
            "exercises": [
                (
                    "Trong CSS Box Model, lớp nằm giữa Content và Border là gì?",
                    "Margin",
                    "Padding",
                    "Outline",
                    "Spacing",
                    "B",
                    "Thứ tự từ trong ra ngoài là Content -> Padding -> Border -> Margin.",
                ),
                (
                    "Thuộc tính nào giúp tổng chiều rộng phần tử không bị phình to khi thêm padding và border?",
                    "box-sizing: border-box;",
                    "box-sizing: content-box;",
                    "display: inline-block;",
                    "overflow: hidden;",
                    "A",
                    "`border-box` tính `padding` và `border` nằm gọn trong kích thước `width`/`height` đã khai báo.",
                ),
                (
                    "Selector nào có độ ưu tiên (Specificity) cao hơn?",
                    "div p",
                    ".card-title",
                    "#main-header",
                    "*",
                    "C",
                    "ID selector (`#main-header`) có trọng số 100, cao hơn class (10) và thẻ (1).",
                ),
            ],
        },
        "CSS Flexbox - Layout hiện đại": {
            "materials": [
                (
                    "Trục chính & Trục phụ trong Flexbox",
                    "document",
                    "# CSS Flexbox Căn Bản Đến Thành Thạo\n\nKhi đặt `display: flex;` trên container:\n- `flex-direction`: `row` (ngang) hoặc `column` (dọc)\n- `justify-content`: Căn chỉnh theo **trục chính** (`center`, `space-between`, `flex-end`)\n- `align-items`: Căn chỉnh theo **trục phụ** (`center`, `stretch`, `flex-start`)\n- `gap`: Khoảng cách đều giữa các phần tử con",
                ),
                (
                    "Co giãn phần tử con với flex-grow, flex-shrink, flex-basis",
                    "document",
                    "# Thuộc tính Flex Item\n\n```css\n.sidebar { flex: 0 0 260px; }\n.content { flex: 1; }\n```\n- `flex-wrap: wrap`: Cho phép xuống dòng khi thiếu chỗ trên màn hình nhỏ.\n- `flex: 1`: Cho phép phần tử tự động chiếm phần không gian còn lại.",
                ),
            ],
            "exercises": [
                (
                    "Thuộc tính nào căn giữa các phần tử theo trục chính (mặc định ngang) trong Flexbox?",
                    "align-items: center;",
                    "justify-content: center;",
                    "place-content: start;",
                    "text-align: center;",
                    "B",
                    "`justify-content` điều khiển căn lề dọc theo trục chính (`main axis`).",
                ),
                (
                    "Để các thẻ card tự xuống hàng khi chiều rộng màn hình hẹp lại, cần dùng thuộc tính nào?",
                    "flex-direction: row-reverse;",
                    "flex-grow: 1;",
                    "flex-wrap: wrap;",
                    "align-self: stretch;",
                    "C",
                    "`flex-wrap: wrap` cho phép các item tự xuống dòng thay vì bị nén ép trên 1 hàng.",
                ),
                (
                    "Thuộc tính nào tạo khoảng cách đều giữa các flex item mà không cần margin thừa ở mép ngoài?",
                    "gap",
                    "padding",
                    "border-spacing",
                    "margin-inline",
                    "A",
                    "`gap` chỉ tạo khoảng trống giữa các item liền kề, rất gọn và sạch cho layout.",
                ),
            ],
        },
        "CSS Grid - Bố cục 2 chiều": {
            "materials": [
                (
                    "Khởi tạo lưới Responsive với CSS Grid",
                    "document",
                    "# CSS Grid 2 Chiều\n\n```css\n.course-grid {\n  display: grid;\n  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));\n  gap: 20px;\n}\n```\nĐoạn code trên tự động chia 1, 2, 3 hoặc 4 cột tùy màn hình mà không cần viết nhiều media query!",
                ),
                (
                    "Định vị vùng giao diện với grid-area",
                    "document",
                    "# Grid Template Areas\nDễ dàng dựng layout Dashboard gồm Header, Sidebar, Main và Footer:\n- `grid-column: span 2`: Cho phép thẻ chiếm 2 cột.\n- Đơn vị `fr` (fraction) chia phần không gian khả dụng theo tỷ lệ.",
                ),
            ],
            "exercises": [
                (
                    "Đơn vị `1fr` trong CSS Grid có ý nghĩa gì?",
                    "1 pixel cố định",
                    "1 phần không gian còn lại có thể chia",
                    "1% chiều cao màn hình",
                    "1rem của font chữ gốc",
                    "B",
                    "`fr` (fractional unit) chia tỷ lệ không gian còn trống trong Grid container.",
                ),
                (
                    "Công thức `repeat(auto-fit, minmax(260px, 1fr))` mang lại lợi ích gì?",
                    "Ép tất cả cột luôn rộng đúng 260px",
                    "Tự động co giãn số cột theo kích thước màn hình (Responsive)",
                    "Ẩn bớt các cột thừa",
                    "Chỉ chạy trên màn hình dọc",
                    "B",
                    "Kết hợp `auto-fit` và `minmax` giúp danh sách khóa học tự chia cột mượt mà trên cả Mobile và Desktop.",
                ),
                (
                    "Thuộc tính nào làm 1 ô trong Grid gộp ngang qua 2 cột?",
                    "grid-column: span 2;",
                    "grid-row: 2;",
                    "flex: 2;",
                    "colspan: 2;",
                    "A",
                    "`grid-column: span 2` cho phép phần tử trải dài qua 2 cột lưới.",
                ),
            ],
        },
        "JavaScript Nhập Môn - Biến & Hàm": {
            "materials": [
                (
                    "Biến let/const & Kiểu dữ liệu trong JavaScript",
                    "document",
                    "# Biến & Kiểu Dữ Liệu ES6+\n\n- `const`: Khai báo hằng số hoặc tham chiếu không gán lại (nên ưu tiên mặc định).\n- `let`: Biến có thể thay đổi giá trị trong block scope.\n- Tránh dùng `var` vì dễ gây lỗi hoisting/scope.\n\n## So sánh nghiêm ngặt\nLuôn dùng `===` và `!==` để so sánh cả giá trị lẫn kiểu dữ liệu.",
                ),
                (
                    "Hàm thông thường & Arrow Function",
                    "document",
                    "# Hàm & Arrow Function\n\n```javascript\nconst tinhDiemTB = (diem1, diem2) => (diem1 + diem2) / 2;\nconsole.log(tinhDiemTB(8, 9)); // 8.5\n```\nKết hợp các phương thức mảng hiện đại: `.map()`, `.filter()`, `.reduce()` để xử lý danh sách dữ liệu sạch và ngắn gọn.",
                ),
            ],
            "exercises": [
                (
                    "Từ khóa nào nên dùng mặc định khi khai báo biến không cần gán lại giá trị?",
                    "var",
                    "const",
                    "static",
                    "global",
                    "B",
                    "`const` giúp tránh việc vô tình gán đè biến, giúp code an toàn và dễ đọc hơn.",
                ),
                (
                    "Biểu thức `5 === '5'` trong JavaScript trả về kết quả nào?",
                    "true",
                    "false",
                    "undefined",
                    "NaN",
                    "B",
                    "Toán tử `===` kiểm tra cả kiểu dữ liệu (`number` khác `string`), nên trả về `false`.",
                ),
                (
                    "Phương thức mảng nào tạo ra mảng mới chỉ chứa các phần tử thỏa điều kiện lọc?",
                    ".forEach()",
                    ".filter()",
                    ".push()",
                    ".sort()",
                    "B",
                    "`.filter()` trả về một mảng mới gồm các phần tử có callback trả về `true`.",
                ),
            ],
        },
        "JavaScript DOM - Tương tác giao diện": {
            "materials": [
                (
                    "Truy vấn phần tử & Thay đổi nội dung DOM",
                    "document",
                    "# Thao tác DOM với JavaScript\n\n```javascript\nconst titleEl = document.querySelector('#course-title');\ntitleEl.textContent = 'Học Web Thực Chiến';\ntitleEl.classList.toggle('active');\n```\n> Bảo mật XSS: Ưu tiên dùng `.textContent` khi hiển thị dữ liệu người dùng nhập thay vì `.innerHTML`.",
                ),
                (
                    "Lắng nghe sự kiện & Gọi API bằng Fetch",
                    "document",
                    "# Event Listener & Fetch API\n\n```javascript\nbtn.addEventListener('click', async () => {\n  const res = await fetch('/api/courses');\n  const data = await res.json();\n});\n```\nLuôn bọc `try / catch` để xử lý lỗi mạng mượt mà.",
                ),
            ],
            "exercises": [
                (
                    "Phương thức nào chọn phần tử đầu tiên khớp với CSS selector?",
                    "document.getElementsByClass()",
                    "document.querySelector()",
                    "document.find()",
                    "document.selectOne()",
                    "B",
                    "`document.querySelector()` nhận mọi CSS selector và trả về phần tử khớp đầu tiên.",
                ),
                (
                    "Thuộc tính nào an toàn hơn để chèn văn bản thuần túy và tránh lỗi bảo mật XSS?",
                    "innerHTML",
                    "outerHTML",
                    "textContent",
                    "document.write",
                    "C",
                    "`textContent` không phân tích chuỗi thành thẻ HTML nên ngăn ngừa thực thi mã độc XSS.",
                ),
                (
                    "API chuẩn nào của trình duyệt dùng để gọi HTTP request bất đồng bộ?",
                    "fetch()",
                    "socket()",
                    "render()",
                    "query()",
                    "A",
                    "`fetch()` trả về Promise cho phép gọi API RESTful kết hợp `async/await`.",
                ),
            ],
        },
    },
    2: {
        "Nghiên cứu từ khóa với Google Keyword Planner": {
            "materials": [
                (
                    "Phân loại Ý định tìm kiếm (Search Intent)",
                    "document",
                    "# Search Intent Trong SEO\n\n1. **Informational**: Người dùng tìm kiến thức (*\"học SEO là gì\"*)\n2. **Navigational**: Tìm thương hiệu cụ thể (*\"EduConnect đăng nhập\"*)\n3. **Commercial**: So sánh trước khi mua (*\"khóa học SEO nào tốt\"*)\n4. **Transactional**: Sẵn sàng đăng ký/mua (*\"mua khóa học SEO\"*)\n\n## Bộ lọc từ khóa vàng\nƯu tiên **Long-tail keywords** (3-5 từ) có độ cạnh tranh vừa phải và tỷ lệ chuyển đổi cao.",
                ),
                (
                    "Quy trình lọc bộ từ khóa bằng Keyword Planner",
                    "document",
                    "# Quy trình 4 bước chọn từ khóa\n\n1. Liệt kê từ khóa hạt giống (Seed keywords)\n2. Mở rộng danh sách trên Google Keyword Planner\n3. Đánh giá Volume (lượt tìm/tháng) vs KD (độ khó)\n4. Gom nhóm từ khóa cùng chủ đề vào 1 bài viết Pillar.",
                ),
            ],
            "exercises": [
                (
                    "Từ khóa nào có xu hướng mang lại tỷ lệ chuyển đổi mua hàng cao và dễ SEO hơn cho site mới?",
                    "Từ khóa ngắn 1 từ",
                    "Từ khóa dài (Long-tail keyword)",
                    "Từ khóa tên đối thủ",
                    "Từ khóa không có lượt tìm",
                    "B",
                    "Long-tail keywords cụ thể hóa đúng nhu cầu người mua và có độ cạnh tranh thấp hơn.",
                ),
                (
                    "Cụm từ 'so sánh khóa học lập trình web và thiết kế UI/UX' thuộc Search Intent nào?",
                    "Navigational",
                    "Commercial Investigation",
                    "Error Intent",
                    "Local Intent",
                    "B",
                    "Người dùng đang cân nhắc, so sánh trước khi ra quyết định đăng ký.",
                ),
                (
                    "Vì sao cần gom nhóm từ khóa cùng chủ đề vào một bài viết?",
                    "Để giảm dung lượng ảnh",
                    "Tránh tình trạng các bài viết tự cạnh tranh thứ hạng với nhau (Keyword Cannibalization)",
                    "Để tăng số lượng trang rác",
                    "Để Google bỏ qua bài viết",
                    "B",
                    "Gom nhóm hợp lý giúp một URL gom đủ sức mạnh thay vì nhiều bài tự ăn thịt lẫn nhau.",
                ),
            ],
        },
        "On-page SEO - Tối ưu nội dung": {
            "materials": [
                (
                    "Checklist On-page SEO Chuẩn Google",
                    "document",
                    "# Checklist On-page SEO\n\n- **Title Tag** (< 60 ký tự): Chứa từ khóa chính ở đầu tiêu đề\n- **Meta Description** (< 155 ký tự): Kêu gọi hành động tăng CTR\n- **URL thân thiện**: Ngắn gọn, không dấu, dùng dấu gạch nối `-`\n- **Heading Hierarchy**: Duy nhất 1 thẻ `<h1>`, phân cấp rõ `<h2>`, `<h3>`\n- **Internal Link**: Liên kết giữa các bài cùng cụm chủ đề (Topic Cluster)",
                ),
                (
                    "Tối ưu E-E-A-T cho nội dung giáo dục",
                    "document",
                    "# Tiêu chuẩn E-E-A-T của Google\n- **Experience**: Trải nghiệm thực tế\n- **Expertise**: Chuyên môn sâu\n- **Authoritativeness**: Uy tín thương hiệu\n- **Trustworthiness**: Độ tin cậy, trích nguồn minh bạch",
                ),
            ],
            "exercises": [
                (
                    "Một trang web chuẩn SEO nên có bao nhiêu thẻ H1?",
                    "Không cần thẻ H1",
                    "Duy nhất 1 thẻ H1 chứa chủ đề chính",
                    "Ít nhất 5 thẻ H1",
                    "Mỗi đoạn văn 1 thẻ H1",
                    "B",
                    "Mỗi trang chỉ nên có 1 thẻ `<h1>` xác định tiêu đề chính, các mục con dùng `<h2>`, `<h3>`.",
                ),
                (
                    "Độ dài lý tưởng của thẻ Title để không bị cắt bớt trên kết quả tìm kiếm Google?",
                    "Khoảng 50 - 60 ký tự",
                    "120 - 150 ký tự",
                    "Dưới 10 ký tự",
                    "Trên 200 ký tự",
                    "A",
                    "Tiêu đề 50-60 ký tự hiển thị trọn vẹn trên kết quả tìm kiếm Desktop và Mobile.",
                ),
                (
                    "Liên kết nội bộ (Internal Link) có tác dụng chính nào?",
                    "Đẩy người dùng thoát trang",
                    "Giúp Googlebot thu thập dữ liệu tốt hơn và phân bổ sức mạnh giữa các bài",
                    "Làm chậm tốc độ tải trang",
                    "Thay thế hoàn toàn Backlink",
                    "B",
                    "Internal link điều hướng người đọc và truyền PageRank nội bộ hiệu quả.",
                ),
            ],
        },
        "Technical SEO - Tốc độ & Cấu trúc": {
            "materials": [
                (
                    "Core Web Vitals & Tối ưu tốc độ",
                    "document",
                    "# Core Web Vitals\n\n- **LCP (Largest Contentful Paint)** <= 2.5s: Tốc độ hiển thị nội dung chính\n- **INP (Interaction to Next Paint)** <= 200ms: Độ mượt phản hồi tương tác\n- **CLS (Cumulative Layout Shift)** <= 0.1: Không bị nhảy bố cục khi tải\n\n## Công cụ kiểm tra\nDùng **Google PageSpeed Insights** và **Google Search Console**.",
                ),
                (
                    "Sitemap.xml, Robots.txt & Canonical",
                    "document",
                    "# Hạ tầng Crawl & Index\n- `sitemap.xml`: Bản đồ liệt kê các URL quan trọng cho Googlebot\n- `robots.txt`: Quy định khu vực được phép hoặc chặn thu thập\n- `rel=\"canonical\"`: Khai báo URL gốc tránh lỗi trùng lặp nội dung.",
                ),
            ],
            "exercises": [
                (
                    "Chỉ số LCP trong Core Web Vitals đo lường điều gì?",
                    "Số lượng backlink",
                    "Thời gian hiển thị phần tử nội dung lớn nhất trên màn hình",
                    "Số lần click chuột",
                    "Độ dài bài viết",
                    "B",
                    "LCP (Largest Contentful Paint) phản ánh tốc độ tải nội dung chính, chuẩn tốt là <= 2.5 giây.",
                ),
                (
                    "Thẻ `rel='canonical'` được dùng để xử lý vấn đề gì?",
                    "Tăng kích thước ảnh",
                    "Xác định phiên bản URL gốc khi có nội dung trùng lặp",
                    "Chặn toàn bộ công cụ tìm kiếm",
                    "Đổi tên miền tự động",
                    "B",
                    "Canonical tránh việc Google chia điểm xếp hạng cho nhiều URL giống nhau.",
                ),
                (
                    "Tệp tin nào hướng dẫn Googlebot không thu thập các trang quản trị như `/admin`?",
                    "sitemap.xml",
                    "robots.txt",
                    "manifest.json",
                    "package.json",
                    "B",
                    "`robots.txt` dùng chỉ thị `Disallow` để chặn bot thu thập các đường dẫn nội bộ.",
                ),
            ],
        },
        "Link Building - Xây dựng backlink chất lượng": {
            "materials": [
                (
                    "Backlink Dofollow vs Nofollow & Anchor Text",
                    "document",
                    "# Chiến lược Off-page SEO\n\n- **Dofollow**: Truyền tín hiệu uy tín (Link Juice) sang trang đích\n- **Nofollow / Sponsored / UGC**: Đánh dấu liên kết tự nhiên, tài trợ hoặc do người dùng tạo\n- Đa dạng hóa **Anchor Text**: Thương hiệu, URL trần, từ khóa tự nhiên — tránh spam nhồi từ khóa chính.",
                ),
                (
                    "Phương pháp kiếm Backlink bền vững (White-hat)",
                    "document",
                    "# Xây dựng liên kết sạch\n1. Tạo nội dung nghiên cứu gốc, infographic, công cụ miễn phí để báo chí/blog tự trích dẫn\n2. Guest Post trên trang chuyên ngành uy tín\n3. Digital PR & hợp tác đối tác giáo dục.",
                ),
            ],
            "exercises": [
                (
                    "Yếu tố nào quan trọng nhất khi đánh giá chất lượng một Backlink?",
                    "Giá tiền mua link rẻ",
                    "Độ liên quan chủ đề và uy tín của trang nguồn",
                    "Số lượng link càng nhiều càng tốt trong 1 ngày",
                    "Mọi link đều phải dùng cùng 1 anchor text chính xác",
                    "B",
                    "Backlink từ trang uy tín, đúng lĩnh vực mang lại giá trị SEO cao và an toàn trước thuật toán Google.",
                ),
                (
                    "Thuộc tính nào báo cho Google biết liên kết thuộc bài tài trợ / quảng cáo?",
                    "rel='sponsored'",
                    "rel='canonical'",
                    "rel='preload'",
                    "rel='icon'",
                    "A",
                    "`rel='sponsored'` giúp minh bạch liên kết quảng cáo theo chuẩn Google.",
                ),
                (
                    "Việc đặt hàng nghìn backlink từ các trang rác không liên quan dễ dẫn đến điều gì?",
                    "Lên top ngay lập tức và bền vững",
                    "Bị Google phạt giảm thứ hạng (Spam Penalty)",
                    "Tăng tốc độ máy chủ",
                    "Miễn phí tên miền",
                    "B",
                    "Thuật toán Google SpamBrain phát hiện và xử phạt các hệ thống backlink thao túng.",
                ),
            ],
        },
    },
    3: {
        "Chọn sản phẩm & nền tảng Affiliate": {
            "materials": [
                (
                    "Tiêu chí chọn ngách & sản phẩm Affiliate",
                    "document",
                    "# Chọn Ngách & Sản Phẩm Win\n\n- Nhu cầu lặp lại hoặc giá trị đơn hàng cao (giáo dục, công nghệ, phần mềm SaaS, gia dụng)\n- Hoa hồng rõ ràng, thời gian lưu **Cookie** dài (15-30 ngày)\n- Sản phẩm thật sự giải quyết vấn đề để giữ uy tín người làm tiếp thị.",
                ),
                (
                    "Các mạng lưới Affiliate phổ biến",
                    "document",
                    "# Mạng lưới Affiliate\n- Sàn TMĐT: Shopee Affiliate, TikTok Shop Affiliate\n- Network tổng hợp: Accesstrade, MasOffer\n- SaaS / Khóa học số: Hoa hồng 20%-50% định kỳ mỗi tháng.",
                ),
            ],
            "exercises": [
                (
                    "Thời gian lưu Cookie trong Affiliate Marketing có ý nghĩa gì?",
                    "Thời gian tải trang web",
                    "Khoảng thời gian sau khi khách click link mà đơn hàng vẫn được tính hoa hồng cho bạn",
                    "Dung lượng ảnh sản phẩm",
                    "Phí rút tiền ngân hàng",
                    "B",
                    "Cookie ghi nhận nguồn giới thiệu; thời gian cookie càng dài thì cơ hội nhận hoa hồng càng cao.",
                ),
                (
                    "Vì sao 'Tiếp Thị Liên Kết Tử Tế' nhấn mạnh việc trải nghiệm thật sản phẩm?",
                    "Để giảm số lượt xem video",
                    "Giữ niềm tin lâu dài với khán giả, tránh tỷ lệ hoàn đơn cao",
                    "Không cần tạo nội dung",
                    "Để tăng chi phí quảng cáo",
                    "B",
                    "Đánh giá trung thực xây dựng cộng đồng bền vững và tỷ lệ chuyển đổi ổn định.",
                ),
                (
                    "Loại sản phẩm số (khóa học, phần mềm) thường có ưu điểm gì khi làm Affiliate?",
                    "Chi phí vận chuyển cao",
                    "Tỷ lệ hoa hồng cao hơn sản phẩm vật lý và không lo hết kho",
                    "Không cần link giới thiệu",
                    "Chỉ bán được 1 lần duy nhất toàn hệ thống",
                    "B",
                    "Sản phẩm số không tốn chi phí kho vận nên biên hoa hồng thường từ 20% đến 50%.",
                ),
            ],
        },
        "Xây dựng kênh traffic miễn phí": {
            "materials": [
                (
                    "Traffic Bền Vững Từ SEO Blog & YouTube",
                    "document",
                    "# Kênh Traffic Organic\n\n- **Bài viết Review & So sánh**: Bắt đúng từ khóa có ý định mua hàng cao\n- **Short Video (Reels/Shorts/TikTok)**: Hook thu hút trong 3 giây đầu + demo thực tế + CTA gọn.",
                ),
                (
                    "Xây dựng Phễu Email / Cộng đồng",
                    "document",
                    "# Sở hữu Tệp Khán Giả\nTặng tài liệu miễn phí (Lead Magnet) để thu thập danh sách học viên quan tâm, chăm sóc giá trị đều đặn trước khi giới thiệu khóa học phù hợp.",
                ),
            ],
            "exercises": [
                (
                    "3 giây đầu tiên trong video ngắn Affiliate cần làm gì để giữ chân người xem?",
                    "Chạy chữ giới thiệu bản thân thật dài",
                    "Đưa ra vấn đề hoặc kết quả gây tò mò ngay lập tức (Hook)",
                    "Để màn hình đen 5 giây",
                    "Chỉ đọc điều khoản sử dụng",
                    "B",
                    "Hook mạnh trong 3 giây đầu giúp giảm tỷ lệ lướt qua và tăng phân phối tự nhiên.",
                ),
                (
                    "Lead Magnet là gì trong phễu Affiliate?",
                    "Công cụ chặn quảng cáo",
                    "Tài nguyên miễn phí giá trị tặng người dùng để đổi lấy thông tin liên hệ/theo dõi",
                    "Phí phạt tài khoản",
                    "Một loại mã giảm giá giả",
                    "B",
                    "Lead Magnet giúp xây dựng tệp người quan tâm chủ động và tăng tỷ lệ chuyển đổi dài hạn.",
                ),
                (
                    "Dạng bài viết nào thường chuyển đổi tốt nhất trên Blog Affiliate?",
                    "Tin tức thời sự ngẫu nhiên",
                    "Đánh giá chi tiết, hướng dẫn sử dụng và so sánh A vs B",
                    "Trang trắng chỉ chứa link",
                    "Sao chép mô tả nhà sản xuất",
                    "B",
                    "Người mua tìm bài review và so sánh để chốt quyết định mua hàng.",
                ),
            ],
        },
        "Chạy quảng cáo cho Affiliate": {
            "materials": [
                (
                    "Hiểu Đúng Chỉ Số Quảng Cáo: CPC, CTR, CPA, ROAS",
                    "document",
                    "# Chỉ Số Đo Lường Ads\n- **CTR**: Tỷ lệ nhấp chuột trên số lượt hiển thị\n- **CPC**: Chi phí cho 1 lần nhấp\n- **CPA**: Chi phí để có 1 đơn chuyển đổi\n- **ROAS**: Doanh thu/hoa hồng thu về trên mỗi đồng quảng cáo.\n\n> Nguyên tắc sống còn: **Hoa hồng ròng phải lớn hơn CPA**.",
                ),
                (
                    "Landing Page Trung Gian (Pre-sell Page)",
                    "document",
                    "# Tại sao cần Pre-sell Page?\nKhông trỏ thẳng quảng cáo thô vào link sàn. Tạo trang câu chuyện trải nghiệm giúp làm ấm nhu cầu và tăng gấp đôi tỷ lệ bấm mua.",
                ),
            ],
            "exercises": [
                (
                    "Nếu hoa hồng mỗi đơn là 200.000đ, để có lãi thì CPA tối đa phải như thế nào?",
                    "Lớn hơn 200.000đ",
                    "Nhỏ hơn 200.000đ",
                    "Bằng 500.000đ",
                    "Không liên quan đến hoa hồng",
                    "B",
                    "CPA (Cost Per Acquisition) nhỏ hơn hoa hồng nhận về mới đảm bảo có lợi nhuận.",
                ),
                (
                    "Mục đích chính của Pre-sell Page (trang cầu nối) khi chạy quảng cáo Affiliate là gì?",
                    "Làm chậm thời gian truy cập",
                    "Cung cấp thông tin thuyết phục và làm ấm khách hàng trước khi chuyển sang trang bán",
                    "Giấu hoàn toàn tên sản phẩm",
                    "Thu thập mật khẩu người dùng",
                    "B",
                    "Pre-sell Page nâng cao niềm tin và giúp nền tảng quảng cáo dễ duyệt chiến dịch hơn.",
                ),
                (
                    "Chỉ số CTR thấp bất thường thường báo hiệu vấn đề ở đâu?",
                    "Tài khoản ngân hàng bị khóa",
                    "Mẫu quảng cáo (hình ảnh, tiêu đề) chưa thu hút hoặc sai tệp đối tượng",
                    "Trang web có quá nhiều đơn hàng",
                    "Màu nút đặt hàng quá đẹp",
                    "B",
                    "CTR đo độ hấp dẫn của nội dung quảng cáo đối với tệp khách hàng mục tiêu.",
                ),
            ],
        },
        "Tối ưu tỉ lệ chuyển đổi (CRO)": {
            "materials": [
                (
                    "A/B Testing & Phân tích hành vi rơi rụng",
                    "document",
                    "# Conversion Rate Optimization (CRO)\n\nKiểm thử lần lượt từng yếu tố (Tiêu đề, CTA, bằng chứng xã hội) để tăng tỷ lệ chuyển đổi từ 1% lên 3% — nghĩa là **gấp 3 doanh thu với cùng lượng traffic**.",
                ),
                (
                    "Tâm lý học hành vi & Minh bạch",
                    "document",
                    "# 3 Đòn Bẩy Tin Cậy\n1. Social Proof (Review thật, kết quả học viên)\n2. Risk Reversal (Cam kết hoàn tiền, học thử miễn phí)\n3. CTA rõ ràng hành động tiếp theo.",
                ),
            ],
            "exercises": [
                (
                    "Khi tối ưu CRO tăng từ 1% lên 2% với cùng lượng truy cập, doanh thu thay đổi ra sao?",
                    "Giảm một nửa",
                    "Tăng gấp đôi mà không cần tốn thêm tiền mua traffic",
                    "Không đổi",
                    "Tăng chi phí quảng cáo gấp đôi",
                    "B",
                    "CRO tối đa hóa giá trị từ lượng người xem sẵn có.",
                ),
                (
                    "Nguyên tắc vàng khi chạy A/B Testing là gì?",
                    "Thay đổi đồng thời 10 yếu tố cùng lúc",
                    "Chỉ thay đổi 1 biến số tại một thời điểm để đo chính xác tác động",
                    "Dừng test sau 5 lượt xem",
                    "Không cần đo kết quả",
                    "B",
                    "Đổi 1 biến mỗi lần giúp biết chính xác yếu tố nào tạo ra cải thiện.",
                ),
                (
                    "Yếu tố nào giúp giảm bớt rào cản lo ngại của người học trước khi đăng ký?",
                    "Ẩn toàn bộ học phí",
                    "Cho phép học thử bài đầu miễn phí và hiển thị đánh giá thật",
                    "Bắt buộc đóng tiền trước khi xem tên khóa học",
                    "Xóa phần mô tả khóa học",
                    "B",
                    "Học thử miễn phí + đánh giá minh bạch giảm rủi ro cảm nhận cho học viên.",
                ),
            ],
        },
    },
}

COURSE_4_LESSONS = [
    {
        "title": "Tổng Quan Funnel Marketing & Hành Trình Khách Hàng",
        "duration_minutes": 20,
        "is_free": 1,
        "materials": [
            (
                "Mô hình Phễu AIDA & See-Think-Do-Care",
                "document",
                "# Phễu Digital Marketing Toàn Diện\n\n- **TOFU (Awareness)**: Nhận biết vấn đề qua Blog, Video ngắn, Social\n- **MOFU (Consideration)**: Cân nhắc giải pháp qua Webinar, Case Study, Email\n- **BOFU (Conversion)**: Ra quyết định qua Ưu đãi, Học thử, Tư vấn 1-1\n- **Retention**: Chăm sóc sau bán để quay lại và giới thiệu thêm.",
            ),
            (
                "Xây dựng Chân Dung Khách Hàng (Buyer Persona)",
                "document",
                "# Buyer Persona Chuẩn Thực Chiến\nXác định rõ: Độ tuổi, nghề nghiệp, nỗi đau (Pain Points), mục tiêu nghề nghiệp và kênh họ hay online mỗi ngày.",
            ),
        ],
        "exercises": [
            (
                "Giai đoạn TOFU (Top of Funnel) tập trung vào mục tiêu nào?",
                "Chốt đơn ngay lập tức bằng mọi giá",
                "Mở rộng độ phủ và thu hút người dùng mới nhận biết thương hiệu",
                "Xuất hóa đơn thanh toán",
                "Thu hồi công nợ",
                "B",
                "TOFU giúp tiếp cận khách hàng tiềm năng ở tầng nhận biết trước khi nuôi dưỡng.",
            ),
            (
                "Trong mô hình AIDA, chữ 'D' đại diện cho bước nào?",
                "Design",
                "Desire (Khơi gợi mong muốn)",
                "Database",
                "Discount",
                "B",
                "AIDA viết tắt của Attention - Interest - Desire - Action.",
            ),
            (
                "Vì sao cần xây dựng Buyer Persona trước khi chạy chiến dịch?",
                "Để viết thông điệp và chọn kênh truyền thông đúng tệp mục tiêu",
                "Để tăng dung lượng file thiết kế",
                "Để bỏ qua bước đo lường",
                "Chỉ dùng cho công ty lớn trên 1000 người",
                "A",
                "Hiểu rõ nỗi đau và thói quen của khách hàng giúp tối ưu chi phí quảng cáo.",
            ),
        ],
    },
    {
        "title": "Content Marketing Đa Kênh & Kể Chuyện Thương Hiệu",
        "duration_minutes": 25,
        "is_free": 1,
        "materials": [
            (
                "Công thức Viết Bài PAS & BAB",
                "document",
                "# Công Thức Viết Nội Dung Chuyển Đổi\n\n- **PAS**: Problem (Nỗi đau) -> Agitate (Khoét sâu hệ quả) -> Solve (Giải pháp khóa học)\n- **BAB**: Before (Hiện trạng) -> After (Kết quả sau khi học) -> Bridge (Lộ trình cầu nối)",
            ),
            (
                "Tái sử dụng nội dung (Content Repurposing)",
                "document",
                "# 1 Nội Dung Gốc -> 5 Định Dạng\nTừ 1 bài giảng 20 phút, tách thành: Bài blog SEO, 3 clip ngắn Reels, 1 bộ ảnh Carousel và 1 bản tin Email.",
            ),
        ],
        "exercises": [
            (
                "Công thức PAS trong viết bài marketing gồm 3 bước nào?",
                "Plan - Act - Share",
                "Problem - Agitate - Solve",
                "Price - Ads - Sale",
                "Post - Ask - Stop",
                "B",
                "PAS dẫn dắt từ vấn đề người đọc đang gặp đến giải pháp cụ thể.",
            ),
            (
                "Content Repurposing giúp đội marketing đạt lợi ích gì?",
                "Giảm chất lượng bài viết",
                "Tiết kiệm thời gian sản xuất và phủ đều nhiều nền tảng",
                "Xóa sạch bài viết cũ",
                "Chỉ đăng được trên 1 kênh",
                "B",
                "Chuyển thể một nội dung cốt lõi sang nhiều định dạng giúp tối đa hóa hiệu suất.",
            ),
            (
                "Nội dung thuộc tầng giữa phễu (MOFU) thường là dạng nào?",
                "Case Study học viên thành công và hướng dẫn chi tiết",
                "Meme giải trí không liên quan sản phẩm",
                "Trang lỗi 404",
                "Hợp đồng nội bộ",
                "A",
                "Case study và hướng dẫn chuyên sâu củng cố niềm tin cho người đang cân nhắc.",
            ),
        ],
    },
    {
        "title": "Quảng Cáo Social: Facebook & TikTok Ads",
        "duration_minutes": 30,
        "is_free": 0,
        "materials": [
            (
                "Cấu trúc Chiến Dịch 3 Tầng Trên Meta & TikTok",
                "document",
                "# Cấu Trúc Chiến Dịch Quảng Cáo\n1. **Campaign**: Chọn mục tiêu (Chuyển đổi, Tin nhắn, Lưu lượng)\n2. **Ad Set**: Thiết lập ngân sách, đối tượng, vị trí hiển thị\n3. **Ad**: Hình ảnh/Video, tiêu đề, CTA",
            ),
            (
                "Pixel & Remarketing Đa Chạm",
                "document",
                "# Theo Dõi Chuyển Đổi Bằng Pixel\nGắn Pixel để máy học nhận diện người đã xem trang khóa học nhưng chưa đăng ký, sau đó chạy quảng cáo bám đuổi với ưu đãi phù hợp.",
            ),
        ],
        "exercises": [
            (
                "Ở cấp độ nào trong cấu trúc quảng cáo bạn chọn mục tiêu chiến dịch (như Leads, Conversions)?",
                "Ad (Mẫu quảng cáo)",
                "Campaign (Chiến dịch)",
                "Footer",
                "Domain",
                "B",
                "Mục tiêu tối ưu được thiết lập ở cấp Campaign.",
            ),
            (
                "Công cụ nào giúp ghi nhận hành vi khách hàng trên website để chạy Remarketing?",
                "CSS Grid",
                "Meta Pixel / TikTok Pixel",
                "SQLite",
                "Markdown",
                "B",
                "Pixel theo dõi sự kiện xem trang, thêm giỏ hàng, hoàn tất đăng ký để tối ưu phân phối.",
            ),
            (
                "Chiến dịch Remarketing hiệu quả nhất khi nhắm tới nhóm nào?",
                "Người chưa từng biết đến thương hiệu",
                "Người đã vào xem chi tiết khóa học nhưng chưa thanh toán",
                "Tài khoản không hoạt động 5 năm",
                "Nhân viên nội bộ",
                "B",
                "Tệp đã có quan tâm cao mang lại tỷ lệ chuyển đổi vượt trội và CPA thấp.",
            ),
        ],
    },
    {
        "title": "Google Ads Tìm Kiếm & Hiển Thị",
        "duration_minutes": 25,
        "is_free": 0,
        "materials": [
            (
                "Điểm Chất Lượng (Quality Score) Trong Google Search Ads",
                "document",
                "# Công Thức Xếp Hạng Quảng Cáo Google\n`Ad Rank = Max CPC x Quality Score`\n\nQuality Score (1-10) phụ thuộc vào:\n1. Tỷ lệ CTR dự kiến\n2. Mức độ liên quan của mẫu quảng cáo\n3. Trải nghiệm trang đích (Landing Page).",
            ),
            (
                "Đối Sánh Từ Khóa & Từ Khóa Phủ Định",
                "document",
                "# Kiểm Soát Ngân Sách Tìm Kiếm\n- `[exact match]`: Khớp chính xác\n- `\"phrase match\"`: Khớp cụm từ\n- **Negative Keywords**: Loại bỏ từ khóa không liên quan như *\"crack\", \"tải lậu\", \"miễn phí 100%\"* khi bán khóa cao cấp.",
            ),
        ],
        "exercises": [
            (
                "Vì sao quảng cáo có giá thầu thấp hơn đối thủ vẫn có thể đứng vị trí cao hơn?",
                "Do may mắn ngẫu nhiên",
                "Nhờ có Điểm Chất Lượng (Quality Score) cao hơn",
                "Do chạy vào ban đêm",
                "Do không có trang đích",
                "B",
                "Ad Rank = Giá thầu x Điểm chất lượng; tối ưu trang đích và mẫu QC giúp tiết kiệm chi phí.",
            ),
            (
                "Từ khóa phủ định (Negative Keyword) dùng để làm gì?",
                "Tăng giá thầu tự động",
                "Ngăn quảng cáo hiển thị với các truy vấn tìm kiếm không đúng mục tiêu",
                "Xóa lịch sử tìm kiếm",
                "Thay đổi tên miền",
                "B",
                "Giảm tối đa lượt click lãng phí ngân sách.",
            ),
            (
                "Trang đích (Landing Page) tải chậm hơn 5 giây sẽ ảnh hưởng trực tiếp tới yếu tố nào?",
                "Tăng điểm chất lượng",
                "Giảm điểm trải nghiệm trang đích và tăng tỷ lệ thoát",
                "Tăng CTR tự nhiên",
                "Không ảnh hưởng gì",
                "B",
                "Tốc độ tải trang là thành phần quan trọng của Quality Score và CRO.",
            ),
        ],
    },
    {
        "title": "Đo Lường ROI & Phân Tích Google Analytics 4",
        "duration_minutes": 25,
        "is_free": 0,
        "materials": [
            (
                "Gắn UTM Tracking Chuẩn Cho Mọi Kênh",
                "document",
                "# Quy Ước Đặt Tham Số UTM\n- `utm_source`: facebook, google, tiktok\n- `utm_medium`: cpc, social, email\n- `utm_campaign`: khai-giang-t12\n\nGiúp GA4 biết chính xác từng đơn đăng ký đến từ bài viết hay chiến dịch nào.",
            ),
            (
                "Chỉ Số CAC, LTV & ROI",
                "document",
                "# Bài Toán Tài Chính Marketing\n- **CAC**: Chi phí để có 1 học viên mới\n- **LTV**: Tổng giá trị vòng đời của 1 học viên\n- Tỷ lệ lý tưởng cho giáo dục trực tuyến: `LTV >= 3 x CAC`.",
            ),
        ],
        "exercises": [
            (
                "Tham số UTM nào xác định nguồn truy cập như `facebook` hoặc `google`?",
                "utm_campaign",
                "utm_source",
                "utm_term",
                "utm_content",
                "B",
                "`utm_source` ghi nhận nền tảng/nguồn gửi traffic về website.",
            ),
            (
                "Nếu CAC là 300.000đ và LTV của một học viên là 1.200.000đ, tỷ lệ LTV/CAC bằng bao nhiêu?",
                "0.25",
                "4.0",
                "3.0",
                "1.5",
                "B",
                "1.200.000 / 300.000 = 4.0 — mức tăng trưởng rất khỏe mạnh.",
            ),
            (
                "Chỉ số ROI (Return On Investment) được tính như thế nào?",
                "(Lợi nhuận ròng / Chi phí đầu tư) x 100%",
                "Tổng chi phí / Số bài đăng",
                "Số lượt thích x 10",
                "Tốc độ tải trang x 100",
                "A",
                "ROI đo hiệu suất sinh lời thực tế trên vốn đã bỏ ra.",
            ),
        ],
    },
]

COURSE_5_LESSONS = [
    {
        "title": "Tư Duy UX & Nghiên Cứu Người Dùng (User Research)",
        "duration_minutes": 20,
        "is_free": 1,
        "materials": [
            (
                "Phân biệt UI và UX trong Sản Phẩm Số",
                "document",
                "# UI vs UX\n- **UX (User Experience)**: Trải nghiệm tổng thể, luồng đi, cấu trúc thông tin, cảm giác dễ hiểu khi sử dụng.\n- **UI (User Interface)**: Giao diện trực quan — màu sắc, font chữ, nút bấm, khoảng cách.\n\n> UI đẹp mà UX rối thì người dùng vẫn rời bỏ ứng dụng.",
            ),
            (
                "Quy trình Design Thinking 5 Bước",
                "document",
                "# Design Thinking\n1. **Empathize** (Thấu cảm người dùng)\n2. **Define** (Xác định vấn đề cốt lõi)\n3. **Ideate** (Lên ý tưởng)\n4. **Prototype** (Dựng mẫu thử)\n5. **Test** (Kiểm thử thực tế)",
            ),
        ],
        "exercises": [
            (
                "Bước đầu tiên trong quy trình Design Thinking là gì?",
                "Code ngay giao diện",
                "Empathize (Thấu cảm & nghiên cứu người dùng)",
                "Chọn màu nút bấm",
                "Đăng lên App Store",
                "B",
                "Hiểu đúng nhu cầu người học là nền tảng mọi thiết kế tốt.",
            ),
            (
                "Điều nào phản ánh đúng nhất sự khác nhau giữa UI và UX?",
                "UI lo cảm giác và luồng xử lý, UX chỉ lo chọn ảnh",
                "UX tập trung cấu trúc & trải nghiệm tổng thể; UI tập trung hình thức hiển thị trực quan",
                "UI và UX giống nhau hoàn toàn",
                "UX chỉ dùng cho phần cứng",
                "B",
                "UX là kiến trúc trải nghiệm, UI là lớp giao diện tương tác trực tiếp.",
            ),
            (
                "Phương pháp nào giúp tìm ra điểm nghẽn khi học viên sử dụng app lần đầu?",
                "Phỏng vấn và quan sát Usability Testing",
                "Đoán theo sở thích cá nhân",
                "Bỏ qua phản hồi người dùng",
                "Tăng độ sáng màn hình",
                "A",
                "Quan sát người dùng thật thao tác giúp phát hiện vấn đề mà designer thường bỏ sót.",
            ),
        ],
    },
    {
        "title": "Kiến Trúc Thông Tin & Wireframe Luồng Học Tập",
        "duration_minutes": 25,
        "is_free": 1,
        "materials": [
            (
                "User Flow & Information Architecture",
                "document",
                "# Sơ Đồ Luồng Người Dùng (User Flow)\nThiết kế đường đi rõ ràng từ: Mở app -> Xem lộ trình AI -> Mở khóa bài học -> Đọc tài liệu -> Làm bài kiểm tra -> Nhận điểm XP & Nâng hạng.",
            ),
            (
                "Low-fidelity Wireframe Trước Khi Tô Màu",
                "document",
                "# Tại Sao Vẽ Wireframe Đen Trắng?\nGiúp tập trung vào bố cục, thứ bậc thông tin và hành động chính mà không bị phân tâm bởi màu sắc hay hiệu ứng.",
            ),
        ],
        "exercises": [
            (
                "Wireframe mức độ thấp (Low-fidelity) nên tập trung vào điều gì?",
                "Hiệu ứng chuyển động phức tạp",
                "Cấu trúc bố cục, vị trí nội dung và luồng thao tác",
                "Phối gradient 5 màu",
                "Chọn icon 3D",
                "B",
                "Wireframe giúp kiểm chứng bố cục nhanh và tiết kiệm thời gian sửa đổi.",
            ),
            (
                "Luồng User Flow tốt cần đảm bảo tiêu chí nào?",
                "Số bước hợp lý, ít ma sát và rõ hành động tiếp theo",
                "Bắt người dùng bấm tối thiểu 10 bước mới vào được bài học",
                "Giấu nút quay lại",
                "Không có phản hồi trạng thái",
                "A",
                "Giảm ma sát giúp học viên tập trung vào việc học.",
            ),
            (
                "Information Architecture (IA) giải quyết câu hỏi nào?",
                "Làm sao sắp xếp và phân nhóm nội dung để người dùng tìm thấy ngay",
                "Chọn chip CPU cho điện thoại",
                "Nén file ảnh PNG",
                "Tính tiền điện máy chủ",
                "A",
                "IA tổ chức menu, danh mục và phân cấp thông tin trực quan.",
            ),
        ],
    },
    {
        "title": "Hệ Thống Màu Sắc, Typography & Độ Tương Phản",
        "duration_minutes": 25,
        "is_free": 0,
        "materials": [
            (
                "Quy Tắc Phối Màu 60-30-10 & WCAG Contrast",
                "document",
                "# Phối Màu Giao Diện Hiện Đại\n- **60%**: Màu nền chủ đạo (Trắng/Xám nhạt)\n- **30%**: Màu phụ trợ (Card, Header)\n- **10%**: Màu nhấn CTA (Xanh dương `#2563EB`, Cam)\n- Đảm bảo tỷ lệ tương phản chữ/nền đạt chuẩn **WCAG AA (>= 4.5:1)**.",
            ),
            (
                "Thang Cỡ Chữ (Type Scale) & Khoảng Thở (Whitespace)",
                "document",
                "# Hierarchy Chữ Trên Mobile & Web\nDùng tối đa 1-2 họ font (ví dụ `Inter`), phân tách rõ Heading, Body (14-16px), Caption (12px) và `line-height` 1.4-1.6 để đọc tài liệu dài không mỏi mắt.",
            ),
        ],
        "exercises": [
            (
                "Trong quy tắc phối màu 60-30-10, 10% dùng cho thành phần nào?",
                "Toàn bộ nền trang",
                "Nút hành động chính (CTA), badge quan trọng, điểm nhấn",
                "Toàn bộ chữ nội dung",
                "Đường viền mờ",
                "B",
                "10% màu nhấn tạo điểm tập trung rõ ràng cho mắt người dùng.",
            ),
            (
                "Tỷ lệ tương phản tối thiểu theo chuẩn WCAG AA cho chữ nội dung thông thường là?",
                "1.5 : 1",
                "4.5 : 1",
                "2.0 : 1",
                "1.0 : 1",
                "B",
                "Tỷ lệ 4.5:1 đảm bảo chữ rõ ràng trên nhiều loại màn hình và điều kiện ánh sáng.",
            ),
            (
                "Cỡ chữ tối thiểu khuyến nghị cho đoạn văn đọc chính trên di động/web là?",
                "8px",
                "14px - 16px",
                "32px",
                "6px",
                "B",
                "14-16px giúp đọc thoải mái mà không cần phóng to.",
            ),
        ],
    },
    {
        "title": "Thiết Kế Component & Auto Layout Trong Figma",
        "duration_minutes": 30,
        "is_free": 0,
        "materials": [
            (
                "Tư Duy Design System & Component Tái Sử Dụng",
                "document",
                "# Component & Variants\nXây dựng thư viện Button (Primary, Secondary, Disabled), Input, Course Card với các biến thể (`Variants`) để đồng bộ giữa Web và Mobile App.",
            ),
            (
                "Làm Chủ Auto Layout & Responsive Constraints",
                "document",
                "# Auto Layout\nTương tự Flexbox trong CSS: Kiểm soát `padding`, `gap`, `hug contents`, `fill container` để thẻ tự giãn khi tiêu đề khóa học dài ngắn khác nhau.",
            ),
        ],
        "exercises": [
            (
                "Auto Layout trong Figma có cơ chế tương đồng nhất với công nghệ CSS nào?",
                "CSS Float",
                "CSS Flexbox",
                "CSS Table",
                "CSS Shadow",
                "B",
                "Auto Layout quản lý hướng xếp, căn lề và khoảng cách giống CSS Flexbox.",
            ),
            (
                "Lợi ích lớn nhất của việc tạo Master Component + Variants là gì?",
                "Khi sửa thiết kế gốc, mọi màn hình dùng component đó tự cập nhật đồng bộ",
                "Tăng dung lượng file lên gấp 10 lần",
                "Không cho phép đổi chữ",
                "Chỉ dùng được trên iOS",
                "A",
                "Giúp duy trì tính nhất quán và tăng tốc bàn giao cho lập trình viên.",
            ),
            (
                "Thiết lập 'Fill container' trên text bên trong card Auto Layout có tác dụng gì?",
                "Chữ tự tràn ra ngoài card",
                "Chữ tự động xuống dòng vừa khít chiều rộng card khi màn hình thay đổi",
                "Ẩn văn bản",
                "Khóa cố định 10px",
                "B",
                "`Fill container` giúp thiết kế responsive mượt mà khi co giãn khung.",
            ),
        ],
    },
    {
        "title": "Interactive Prototype & Kiểm Thử Khả Dụng (Usability Test)",
        "duration_minutes": 25,
        "is_free": 0,
        "materials": [
            (
                "Tạo Prototype Tương Tác Mượt Mà",
                "document",
                "# Prototyping Trong Figma\nKết nối màn hình Đăng nhập -> Dashboard -> Khóa học -> Làm bài Quiz với hiệu ứng Smart Animate để trình diễn giống app thật trước khi viết code.",
            ),
            (
                "Kịch Bản Usability Testing Với 5 Người Dùng",
                "document",
                "# Quy Tắc Jakob Nielsen\nChỉ cần kiểm thử với **5 người dùng đại diện** đã phát hiện được khoảng 85% lỗi trải nghiệm phổ biến. Ghi nhận thời gian hoàn thành tác vụ và điểm gây bối rối.",
            ),
        ],
        "exercises": [
            (
                "Theo nghiên cứu của Jakob Nielsen, kiểm thử với bao nhiêu người dùng đại diện giúp phát hiện phần lớn lỗi UX?",
                "Khoảng 5 người",
                "Tối thiểu 5.000 người",
                "1 người duy nhất là tác giả",
                "Không cần kiểm thử",
                "A",
                "5 người dùng đại diện đã chỉ ra tới ~85% vấn đề khả dụng trọng yếu.",
            ),
            (
                "Mục tiêu chính của việc làm Prototype tương tác trước khi lập trình là gì?",
                "Kiểm chứng luồng dùng thực tế và sửa lỗi sớm với chi phí thấp",
                "Thay thế hoàn toàn cơ sở dữ liệu",
                "Biên dịch trực tiếp thành file .apk",
                "Tăng giá bán phần mềm",
                "A",
                "Sửa thiết kế trên prototype nhanh và rẻ hơn nhiều so với sửa sau khi đã code xong.",
            ),
            (
                "Khi bàn giao thiết kế cho đội Dev (Developer Handoff), cần cung cấp thông tin gì?",
                "Chỉ gửi 1 ảnh chụp màn hình mờ",
                "Hệ thống màu sắc, font, spacing, trạng thái lỗi/trống và luồng tương tác",
                "Chỉ gửi mật khẩu Wi-Fi",
                "Không cần chú thích gì",
                "B",
                "Tài liệu thiết kế đầy đủ trạng thái giúp Dev code chuẩn xác không phải đoán.",
            ),
        ],
    },
]


NEW_CATEGORIES = [
    ("Lập Trình Python & AI", "lap-trinh-python-ai"),
    ("Cơ Sở Dữ Liệu & Backend", "co-so-du-lieu-backend"),
    ("Phát Triển Ứng Dụng Mobile", "phat-trien-ung-dung-mobile"),
]


NEW_COURSES = [
    {
        "title": "Git, GitHub & Tư Duy Lập Trình Cơ Bản",
        "slug": "git-github-tu-duy-lap-trinh",
        "description": "Khóa học nền tảng miễn phí giúp bạn làm chủ tư duy thuật toán, quản lý mã nguồn với Git/GitHub và quy trình làm việc nhóm chuyên nghiệp trước khi bước vào Web, Python hay Mobile.",
        "price": 0.0,
        "original_price": 499000.0,
        "category_slug": "lap-trinh-web",
        "level": "beginner",
        "duration": "6 giờ",
        "instructor_id": 1,
        "total_students": 2850,
        "rating": 4.9,
        "interest_count": 94,
        "is_featured": 1,
        "lessons": [
            {
                "title": "Tư Duy Thuật Toán & Giải Quyết Vấn Đề",
                "duration_minutes": 20,
                "is_free": 1,
                "materials": [
                    (
                        "Biểu Diễn Bài Toán Bằng Lưu Đồ (Flowchart) & Pseudocode",
                        "document",
                        "# Tư Duy Lập Trình Từ Gốc\n\nMọi chương trình đều đi qua mô hình **Input -> Process -> Output**.\n\n## Kỹ năng chia nhỏ bài toán\n1. Đọc kỹ yêu cầu đầu vào/đầu ra\n2. Chia bài toán lớn thành các hàm nhỏ\n3. Xử lý các trường hợp biên (Edge Cases): danh sách rỗng, số âm, chia cho 0.",
                    ),
                    (
                        "Cấu Trúc Điều Khiển: Rẽ Nhánh & Vòng Lặp",
                        "document",
                        "# 3 Cấu Trúc Nền Tảng\n- **Tuần tự**: Chạy từ trên xuống dưới\n- **Rẽ nhánh (`if / else`)**: Ra quyết định theo điều kiện\n- **Vòng lặp (`for / while`)**: Tự động hóa thao tác lặp lại.",
                    ),
                ],
                "exercises": [
                    (
                        "Trong mô hình xử lý dữ liệu cơ bản của mọi chương trình, 3 thành phần chính là gì?",
                        "Input - Process - Output",
                        "Color - Font - Margin",
                        "Click - Scroll - Close",
                        "Buy - Sell - Save",
                        "A",
                        "Chương trình nhận dữ liệu đầu vào (Input), xử lý (Process) và trả kết quả (Output).",
                    ),
                    (
                        "Khi viết thuật toán chia hai số `a / b`, trường hợp biên (edge case) nào cần kiểm tra trước?",
                        "b bằng 0",
                        "a lớn hơn 10",
                        "a là số chẵn",
                        "b lớn hơn 1",
                        "A",
                        "Chia cho 0 gây lỗi runtime nên phải luôn kiểm tra `b == 0`.",
                    ),
                    (
                        "Mục đích của việc chia bài toán lớn thành nhiều hàm nhỏ là gì?",
                        "Để dễ bảo trì, tái sử dụng và kiểm thử độc lập",
                        "Để file code dài hơn",
                        "Để chương trình chạy chậm hơn",
                        "Để không thể đọc lại",
                        "A",
                        "Chia nhỏ (Modularization) là nguyên tắc cốt lõi của lập trình sạch.",
                    ),
                ],
            },
            {
                "title": "Khởi Tạo Kho Mã Nguồn Với Git",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "3 Vùng Trạng Thái Trong Git: Working, Staging, Repository",
                        "document",
                        "# Vòng Đời Tập Tin Trong Git\n\n```bash\ngit init\ngit status\ngit add .\ngit commit -m \"Khoi tao du an EduConnect\"\n```\n- **Working Directory**: Nơi bạn sửa code\n- **Staging Area (`git add`)**: Khu vực chuẩn bị đóng gói\n- **Local Repo (`git commit`)**: Lưu mốc lịch sử an toàn.",
                    ),
                    (
                        "Quy Tắc Viết Commit Message Rõ Nghĩa",
                        "document",
                        "# Conventional Commits\n- `feat: ...` thêm tính năng mới\n- `fix: ...` sửa lỗi\n- `docs: ...` cập nhật tài liệu\nViết ngắn gọn giúp đồng đội và AI dễ theo dõi lịch sử thay đổi.",
                    ),
                ],
                "exercises": [
                    (
                        "Lệnh Git nào đưa các file đã chỉnh sửa vào vùng Staging Area trước khi commit?",
                        "git push",
                        "git add",
                        "git clone",
                        "git branch",
                        "B",
                        "`git add` đánh dấu thay đổi sẵn sàng cho lần `git commit` tiếp theo.",
                    ),
                    (
                        "Lệnh nào dùng để kiểm tra trạng thái các file đang sửa hoặc chưa được theo dõi?",
                        "git status",
                        "git init",
                        "git merge",
                        "git remote",
                        "A",
                        "`git status` hiển thị nhánh hiện tại và danh sách file đã sửa/staged/untracked.",
                    ),
                    (
                        "File `.gitignore` dùng để làm gì trong dự án?",
                        "Xóa toàn bộ dự án",
                        "Khai báo các file/thư mục nhạy cảm hoặc nặng (như `.env`, `node_modules`) để Git không đưa lên repo",
                        "Đổi mật khẩu tài khoản GitHub",
                        "Tăng tốc độ CPU",
                        "B",
                        "`.gitignore` ngăn lộ khóa bí mật và giữ kho mã nguồn gọn nhẹ.",
                    ),
                ],
            },
            {
                "title": "Làm Việc Với Nhánh (Branch) & Giải Quyết Xung Đột",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Tạo Nhánh Mới & Gộp Nhánh (Branch & Merge)",
                        "document",
                        "# Quy Trình Phân Nhánh An Toàn\n```bash\ngit checkout -b feature/login-screen\n# code & commit...\ngit checkout main\ngit merge feature/login-screen\n```\nLuôn phát triển tính năng trên nhánh riêng để nhánh `main` luôn chạy ổn định.",
                    ),
                    (
                        "Xử Lý Merge Conflict Bình Tĩnh",
                        "document",
                        "# Hiểu Dấu Hiệu Conflict\nKhi hai người sửa cùng 1 dòng code, Git đánh dấu `<<<<<<< HEAD`, `=======`, `>>>>>>>`. Bạn chỉ cần đọc cả 2 phần, giữ phiên bản đúng, lưu file rồi `git add` + `git commit`.",
                    ),
                ],
                "exercises": [
                    (
                        "Lệnh nào vừa tạo mới một nhánh vừa chuyển sang nhánh đó ngay lập tức?",
                        "git checkout -b ten-nhanh",
                        "git status -b",
                        "git pull ten-nhanh",
                        "git rm ten-nhanh",
                        "A",
                        "`git checkout -b` (hoặc `git switch -c`) tạo nhánh mới và chuyển sang làm việc trên nhánh đó.",
                    ),
                    (
                        "Khi nào xảy ra Merge Conflict trong Git?",
                        "Khi 2 nhánh cùng chỉnh sửa trên cùng một dòng code của một file",
                        "Khi mạng Wi-Fi bị yếu",
                        "Khi tạo nhánh mới lần đầu",
                        "Khi gõ `git log`",
                        "A",
                        "Git yêu cầu lập trình viên xác nhận giữ phần code nào khi 2 nhánh sửa chồng lên nhau.",
                    ),
                    (
                        "Vì sao không nên code trực tiếp mọi thứ lên nhánh `main` trong dự án nhóm?",
                        "Vì dễ gây lỗi bản chạy chính thức và khó review code",
                        "Vì Git không cho phép commit lên main",
                        "Vì main không lưu được file Python",
                        "Vì nhánh main chạy chậm hơn",
                        "A",
                        "Dùng feature branch + Pull Request giúp kiểm soát chất lượng code tốt hơn.",
                    ),
                ],
            },
            {
                "title": "Đẩy Mã Nguồn Lên GitHub & Pull Request",
                "duration_minutes": 20,
                "is_free": 1,
                "materials": [
                    (
                        "Đồng Bộ Remote Repository (Push & Pull)",
                        "document",
                        "# Kết Nối Với GitHub\n```bash\ngit remote add origin https://github.com/user/educonnect.git\ngit push -u origin main\ngit pull origin main\n```\nLuôn `git pull` trước khi bắt đầu buổi làm việc mới để lấy code mới nhất.",
                    ),
                    (
                        "Quy Trình Pull Request & Review Code",
                        "document",
                        "# Pull Request (PR) Chuẩn Đội Ngũ\nMô tả rõ: Bài toán cần giải quyết, các file đã thay đổi và ảnh/kết quả kiểm thử đi kèm.",
                    ),
                ],
                "exercises": [
                    (
                        "Lệnh nào tải các thay đổi mới nhất từ GitHub về và gộp vào nhánh hiện tại?",
                        "git pull",
                        "git push",
                        "git init",
                        "git tag",
                        "A",
                        "`git pull` thực hiện fetch và merge thay đổi từ remote repo về máy.",
                    ),
                    (
                        "Pull Request trên GitHub dùng để làm gì?",
                        "Đề xuất gộp code từ nhánh tính năng vào nhánh chính kèm bước review",
                        "Xóa tài khoản GitHub",
                        "Nén video bài giảng",
                        "Tăng dung lượng RAM",
                        "A",
                        "PR là nơi thảo luận, review code và chạy kiểm tra tự động trước khi merge.",
                    ),
                    (
                        "Trước khi đẩy code lên GitHub (`git push`), thói quen tốt nhất là gì?",
                        "Chạy test kiểm tra code không lỗi và rà soát không lộ mật khẩu/API key",
                        "Tắt hết comment giải thích",
                        "Xóa file README.md",
                        "Commit cả thư mục node_modules",
                        "A",
                        "Đảm bảo code chạy tốt và an toàn bảo mật trước khi chia sẻ.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "JavaScript Hiện Đại & TypeScript Thực Chiến",
        "slug": "javascript-typescript-thuc-chien",
        "description": "Nâng cấp từ JavaScript cơ bản lên ES6+, lập trình bất đồng bộ Async/Await và TypeScript chuẩn công nghiệp giúp bắt lỗi ngay khi viết code.",
        "price": 649000.0,
        "original_price": 990000.0,
        "category_slug": "lap-trinh-web",
        "level": "intermediate",
        "duration": "12 giờ",
        "instructor_id": 1,
        "total_students": 1940,
        "rating": 4.8,
        "interest_count": 82,
        "is_featured": 1,
        "lessons": [
            {
                "title": "ES6+ Destructuring, Spread & Module",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Destructuring & Spread Operator",
                        "document",
                        "# Cú Pháp ES6+ Gọn Sạch\n```ts\nconst user = { name: 'An', rank: 'gold' };\nconst { name, rank } = user;\nconst updated = { ...user, xp: 1200 };\n```",
                    ),
                    (
                        "ES Modules (import / export)",
                        "document",
                        "# Tổ Chức Mã Nguồn Theo Module\nTách API service, Types và UI helpers thành từng file độc lập bằng `export const` và `import { ... } from './api'`.",
                    ),
                ],
                "exercises": [
                    (
                        "Toán tử `...` trong `{ ...user, xp: 1200 }` được gọi là gì?",
                        "Spread operator",
                        "Nullish operator",
                        "Bitwise operator",
                        "Ternary operator",
                        "A",
                        "Spread operator sao chép các thuộc tính có sẵn sang object mới mà không làm biến đổi object gốc.",
                    ),
                    (
                        "Biểu thức `const { title } = course` dùng kỹ thuật gì?",
                        "Object Destructuring",
                        "Recursion",
                        "Polymorphism",
                        "Inheritance",
                        "A",
                        "Destructuring trích xuất trực tiếp thuộc tính thành biến cùng tên.",
                    ),
                    (
                        "Lợi ích của việc chia code thành các ES Modules nhỏ là gì?",
                        "Dễ quản lý, tái sử dụng và hỗ trợ tree-shaking giảm dung lượng bundle",
                        "Bắt buộc viết toàn bộ app trong 1 file 10.000 dòng",
                        "Không thể dùng lại biến",
                        "Làm trình duyệt treo",
                        "A",
                        "Module hóa giúp codebase mở rộng sạch sẽ và tối ưu bundle.",
                    ),
                ],
            },
            {
                "title": "Promise & Async/Await Gọi API Mượt Mà",
                "duration_minutes": 30,
                "is_free": 1,
                "materials": [
                    (
                        "Event Loop & Promise Trong JavaScript",
                        "document",
                        "# Lập Trình Bất Đồng Bộ\nPromise có 3 trạng thái: **Pending** -> **Fulfilled** hoặc **Rejected**. Dùng `Promise.all([req1, req2])` để tải song song dữ liệu Dashboard giúp nhanh gấp đôi.",
                    ),
                    (
                        "Async/Await & Xử Lý Lỗi Try-Catch",
                        "document",
                        "# Mẫu Gọi API Chuẩn\n```ts\ntry {\n  const res = await fetch('/api/me');\n  if (!res.ok) throw new Error('Lỗi kết nối');\n} catch (err) {\n  showAlert(err.message);\n}\n```",
                    ),
                ],
                "exercises": [
                    (
                        "Khi cần gọi 3 API độc lập cùng lúc để giảm thời gian chờ, nên dùng phương thức nào?",
                        "Promise.all()",
                        "setTimeout()",
                        "while(true)",
                        "JSON.parse()",
                        "A",
                        "`Promise.all` thực thi đồng thời nhiều Promise và trả kết quả khi tất cả hoàn thành.",
                    ),
                    (
                        "Từ khóa `await` chỉ có thể dùng hợp lệ ở đâu?",
                        "Bên trong hàm `async` (hoặc top-level module)",
                        "Trong mọi file CSS",
                        "Bên trong câu lệnh SQL",
                        "Không cần khai báo hàm",
                        "A",
                        "`await` tạm dừng thực thi trong hàm `async` để chờ Promise hoàn tất.",
                    ),
                    (
                        "3 trạng thái chuẩn của một Promise là gì?",
                        "Pending, Fulfilled, Rejected",
                        "Start, Pause, Stop",
                        "Open, Close, Delete",
                        "True, False, Null",
                        "A",
                        "Một Promise luôn ở trạng thái chờ (Pending) rồi chuyển thành thành công (Fulfilled) hoặc thất bại (Rejected).",
                    ),
                ],
            },
            {
                "title": "TypeScript Cơ Bản: Type, Interface & Union",
                "duration_minutes": 30,
                "is_free": 0,
                "materials": [
                    (
                        "Khai Báo Kiểu Dữ Liệu Với Interface & Type",
                        "document",
                        "# TypeScript An Toàn Kiểu\n```ts\nexport interface Course {\n  id: number;\n  title: string;\n  price: number;\n  level: 'beginner' | 'intermediate' | 'advanced';\n}\n```",
                    ),
                    (
                        "Tránh Lạm Dụng `any` Và Dùng Optional Chaining",
                        "document",
                        "# Bảo Vệ Runtime\nDùng `user?.profile?.name ?? 'Học viên'` để không bao giờ bị lỗi `Cannot read properties of undefined`.",
                    ),
                ],
                "exercises": [
                    (
                        "Tại sao nên tránh lạm dụng kiểu `any` trong TypeScript?",
                        "Vì nó vô hiệu hóa cơ chế kiểm tra kiểu, làm mất tác dụng phát hiện lỗi sớm của TypeScript",
                        "Vì `any` làm code chạy chậm hơn 100 lần",
                        "Vì `any` không chạy được trên Chrome",
                        "Vì `any` tự xóa biến",
                        "A",
                        "Dùng kiểu rõ ràng hoặc `unknown` giúp TypeScript bắt lỗi ngay lúc gõ code.",
                    ),
                    (
                        "Kiểu `level: 'beginner' | 'intermediate' | 'advanced'` gọi là gì?",
                        "Union Literal Type",
                        "Array Tuple",
                        "Decorator",
                        "Namespace",
                        "A",
                        "Union type giới hạn giá trị chỉ được phép thuộc một trong các lựa chọn đã khai báo.",
                    ),
                    (
                        "Biểu thức `score ?? 0` trả về `0` khi nào?",
                        "Khi `score` là `null` hoặc `undefined`",
                        "Khi `score` là số 10",
                        "Khi `score` là số 1",
                        "Khi `score` là chuỗi `'10'`",
                        "A",
                        "Toán tử Nullish Coalescing (`??`) chỉ lấy giá trị dự phòng khi vế trái là `null` hoặc `undefined`.",
                    ),
                ],
            },
            {
                "title": "Generics & API Client Chuẩn Type-Safe",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Viết Hàm Generic Dùng Chung Cho Mọi API",
                        "document",
                        "# Generics Trong TypeScript\n```ts\ninterface ApiResponse<T> {\n  success: boolean;\n  data: T;\n  message?: string;\n}\n```",
                    ),
                    (
                        "Utility Types: Partial, Pick, Omit",
                        "document",
                        "# Utility Types Tiện Lợi\n- `Partial<Course>`: Khi cập nhật một vài trường\n- `Pick<Course, 'id' | 'title'>`: Chỉ lấy các trường cần thiết.",
                    ),
                ],
                "exercises": [
                    (
                        "Kiểu `ApiResponse<T>` trong TypeScript sử dụng tính năng nào?",
                        "Generics",
                        "Hoisting",
                        "Prototype",
                        "Closures",
                        "A",
                        "Generics cho phép truyền tham số kiểu `T` linh hoạt mà vẫn giữ chặt chẽ type-safety.",
                    ),
                    (
                        "`Partial<User>` biến đổi các thuộc tính của `User` thành gì?",
                        "Tất cả trở thành tùy chọn (optional)",
                        "Tất cả bị xóa",
                        "Tất cả chuyển thành number",
                        "Tất cả thành chỉ đọc",
                        "A",
                        "`Partial<T>` rất hữu ích cho form cập nhật dữ liệu từng phần.",
                    ),
                    (
                        "Lệnh `tsc --noEmit` thường dùng để làm gì trong quy trình kiểm tra?",
                        "Kiểm tra lỗi kiểu TypeScript mà không sinh ra file JS thừa",
                        "Tắt máy tính",
                        "Cài thêm thư viện npm",
                        "Khởi động server Flask",
                        "A",
                        "`tsc --noEmit` xác minh toàn bộ dự án sạch lỗi kiểu trước khi build.",
                    ),
                ],
            },
            {
                "title": "Clean Code & Kiểm Thử Unit Với Jest/Vitest",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Nguyên Tắc Đặt Tên & Hàm Thuần Khiết (Pure Function)",
                        "document",
                        "# Pure Function\nCùng một đầu vào luôn trả về đúng một đầu ra và không gây tác dụng phụ ngoài ý muốn — cực dễ viết Unit Test.",
                    ),
                    (
                        "Viết Test Case Với Arrange - Act - Assert",
                        "document",
                        "# Mô Hình AAA\n1. **Arrange**: Chuẩn bị dữ liệu đầu vào\n2. **Act**: Gọi hàm cần kiểm thử\n3. **Assert**: Đối chiếu kết quả kỳ vọng.",
                    ),
                ],
                "exercises": [
                    (
                        "Đặc điểm của một Pure Function là gì?",
                        "Cùng đầu vào luôn cho cùng đầu ra và không làm thay đổi biến trạng thái bên ngoài",
                        "Luôn gọi database mỗi lần chạy",
                        "Trả về số ngẫu nhiên mỗi lần",
                        "Không nhận tham số nào",
                        "A",
                        "Pure function giúp code dự đoán được và kiểm thử tự động dễ dàng.",
                    ),
                    (
                        "Trong cấu trúc Unit Test 'AAA', chữ 'Assert' nghĩa là gì?",
                        "Khẳng định/kiểm tra kết quả thực tế khớp với kỳ vọng",
                        "Xóa cơ sở dữ liệu",
                        "Tạo giao diện HTML",
                        "Gửi email thông báo",
                        "A",
                        "Assert xác nhận hàm đã trả về kết quả đúng hay sai.",
                    ),
                    (
                        "Khi nào nên chạy bộ kiểm thử tự động?",
                        "Sau mỗi lần chỉnh sửa code quan trọng hoặc trước khi merge PR",
                        "Chỉ 1 lần mỗi năm",
                        "Khi khách hàng đã rời bỏ app",
                        "Không bao giờ cần chạy",
                        "A",
                        "Chạy test thường xuyên giúp phát hiện lỗi hồi quy (regression) ngay lập tức.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "React.js & Xây Dựng Ứng Dụng Web SPA",
        "slug": "reactjs-xay-dung-ung-dung-web",
        "description": "Xây dựng ứng dụng web hiện đại tốc độ cao với React, Component, Hooks, React Router và kết nối API thực tế như hệ thống EduConnect.",
        "price": 899000.0,
        "original_price": 1350000.0,
        "category_slug": "lap-trinh-web",
        "level": "intermediate",
        "duration": "15 giờ",
        "instructor_id": 1,
        "total_students": 1720,
        "rating": 4.9,
        "interest_count": 76,
        "is_featured": 1,
        "lessons": [
            {
                "title": "JSX, Component & Truyền Dữ Liệu Qua Props",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Tư Duy Chia Nhỏ Giao Diện Thành Component",
                        "document",
                        "# Component Trong React\nMột trang khóa học có thể tách thành: `Navbar`, `FilterBar`, `CourseCard`, `Pagination`. Mỗi component nhận `props` để hiển thị linh hoạt.",
                    ),
                    (
                        "Render Danh Sách Với `.map()` Và `key`",
                        "document",
                        "# Thuộc Tính `key` Duy Nhất\nLuôn gán `key={course.id}` (tránh dùng `index` nếu danh sách có thêm/xóa/lọc) để React cập nhật DOM chính xác.",
                    ),
                ],
                "exercises": [
                    (
                        "Props trong React có tính chất nào sau đây?",
                        "Chỉ đọc (Read-only) từ component cha truyền xuống con",
                        "Component con tự sửa trực tiếp props",
                        "Chỉ truyền được kiểu số",
                        "Không thể truyền hàm",
                        "A",
                        "Dữ liệu trong React chảy một chiều (one-way data flow) từ cha xuống con qua props.",
                    ),
                    (
                        "Tại sao mỗi phần tử khi render bằng `.map()` cần thuộc tính `key` duy nhất?",
                        "Giúp React nhận diện phần tử nào thay đổi, thêm mới hay bị xóa để cập nhật hiệu quả",
                        "Để đổi màu chữ tự động",
                        "Để lưu vào LocalStorage",
                        "Để ẩn phần tử",
                        "A",
                        "`key` giúp thuật toán đối chiếu Virtual DOM hoạt động chính xác.",
                    ),
                    (
                        "Component React hợp lệ viết bằng hàm phải bắt đầu tên bằng gì?",
                        "Chữ cái viết hoa (PascalCase), ví dụ `CourseCard`",
                        "Chữ số",
                        "Dấu gạch dưới",
                        "Chữ thường hoàn toàn",
                        "A",
                        "React phân biệt component tự định nghĩa và thẻ HTML gốc thông qua chữ cái đầu viết hoa.",
                    ),
                ],
            },
            {
                "title": "Quản Lý Trạng Thái Với useState & Form",
                "duration_minutes": 30,
                "is_free": 1,
                "materials": [
                    (
                        "Hook `useState` & Cập Nhật Bất Biến (Immutability)",
                        "document",
                        "# State Trong React\n```tsx\nconst [count, setCount] = useState(0);\nsetCount((prev) => prev + 1);\n```\nKhông sửa trực tiếp mảng/object state; luôn tạo bản sao mới để kích hoạt re-render.",
                    ),
                    (
                        "Controlled Components Cho Form",
                        "document",
                        "# Controlled Input\nGắn `value={email}` và `onChange={(e) => setEmail(e.target.value)}` giúp kiểm soát giá trị và validate ngay lập tức.",
                    ),
                ],
                "exercises": [
                    (
                        "Khi cập nhật state mới phụ thuộc vào giá trị state cũ, cách nào an toàn nhất?",
                        "Dùng callback: `setCount(prev => prev + 1)`",
                        "Gán trực tiếp `count = count + 1`",
                        "Dùng `document.write`",
                        "Tải lại cả trang",
                        "A",
                        "Functional update đảm bảo luôn lấy giá trị state mới nhất kể cả khi batch nhiều cập nhật.",
                    ),
                    (
                        "Thao tác nào đúng khi thêm một khóa học vào state mảng `courses`?",
                        "`setCourses(prev => [...prev, newCourse])`",
                        "`courses.push(newCourse); setCourses(courses);`",
                        "`courses[0] = newCourse`",
                        "`delete courses[0]`",
                        "A",
                        "Tạo mảng mới giúp React phát hiện tham chiếu thay đổi và render lại giao diện.",
                    ),
                    (
                        "Controlled Input là gì?",
                        "Input có giá trị được điều khiển hoàn toàn bởi React state",
                        "Input không thể gõ chữ",
                        "Input ẩn khỏi giao diện",
                        "Input chỉ dùng cho mật khẩu",
                        "A",
                        "Controlled component đồng bộ nguồn dữ liệu duy nhất tại React state.",
                    ),
                ],
            },
            {
                "title": "Vòng Đời & Đồng Bộ Dữ Liệu Với useEffect",
                "duration_minutes": 30,
                "is_free": 0,
                "materials": [
                    (
                        "Dependency Array & Cleanup Function",
                        "document",
                        "# Sử Dụng useEffect Đúng Cách\n- `[]`: Chạy 1 lần khi component mount (gọi API ban đầu)\n- `[courseId]`: Chạy lại mỗi khi `courseId` đổi\n- Trả về hàm cleanup `() => clearInterval(timer)` để tránh rò rỉ bộ nhớ!",
                    ),
                    (
                        "Xử Lý Loading & Error State",
                        "document",
                        "# Trải Nghiệm Người Dùng Tốt\nLuôn hiển thị 3 trạng thái rõ ràng: Đang tải (`loading`), Lỗi (`error` + nút Thử lại), và Dữ liệu rỗng (`EmptyState`).",
                    ),
                ],
                "exercises": [
                    (
                        "Truyền dependency array rỗng `[]` cho `useEffect` có ý nghĩa gì?",
                        "Effect chỉ chạy một lần sau lần render đầu tiên (mount)",
                        "Effect chạy liên tục vô tận",
                        "Effect không bao giờ chạy",
                        "Effect chỉ chạy khi tắt trình duyệt",
                        "A",
                        "Mảng rỗng `[]` báo cho React không có biến phụ thuộc nào cần chạy lại effect.",
                    ),
                    (
                        "Vì sao cần hàm cleanup trong `useEffect` khi tạo `setInterval` (ví dụ bộ đếm học tập)?",
                        "Để hủy bộ đếm khi người dùng rời màn hình, tránh rò rỉ bộ nhớ",
                        "Để chạy nhanh gấp đôi",
                        "Để xóa state toàn cục",
                        "Không cần thiết vì trình duyệt tự xóa",
                        "A",
                        "Cleanup ngăn interval chạy ngầm gây lỗi cập nhật state trên component đã unmount.",
                    ),
                    (
                        "Nếu quên truyền dependency array trong `useEffect` có gọi `setState`, điều gì có thể xảy ra?",
                        "Vòng lặp re-render vô tận",
                        "Ứng dụng tự đóng gói file APK",
                        "CSS mất màu",
                        "Database tự sao lưu",
                        "A",
                        "Effect chạy sau mỗi render -> gọi setState -> lại render -> lặp vô hạn.",
                    ),
                ],
            },
            {
                "title": "Context API & Điều Hướng Nhiều Màn Hình",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Chia Sẻ Auth State Với React Context",
                        "document",
                        "# AuthContext\nGiúp mọi màn hình (Dashboard, Learning, Profile) đọc thông tin học viên đang đăng nhập, hạng hiện tại và token mà không cần truyền props qua nhiều tầng (Prop Drilling).",
                    ),
                    (
                        "Protected Routes Cho Học Viên & Admin",
                        "document",
                        "# Bảo Vệ Đường Dẫn\nChặn truy cập trang quản trị nếu `user.is_admin !== 1`, hoặc hiển thị thông báo khóa tài khoản nếu `is_blocked === true`.",
                    ),
                ],
                "exercises": [
                    (
                        "React Context giải quyết trực tiếp vấn đề gì?",
                        "Prop drilling — truyền props thủ công qua nhiều cấp component trung gian",
                        "Nén hình ảnh JPEG",
                        "Tạo bảng SQL Server",
                        "Biên dịch mã C++",
                        "A",
                        "Context cho phép truyền dữ liệu toàn cục như User, Theme xuống mọi component cần dùng.",
                    ),
                    (
                        "Protected Route trong ứng dụng SPA dùng để làm gì?",
                        "Kiểm tra quyền đăng nhập/vai trò trước khi cho vào màn hình riêng tư",
                        "Tăng độ phân giải màn hình",
                        "Ẩn toàn bộ website khỏi Google",
                        "Xóa cookie trình duyệt",
                        "A",
                        "Bảo vệ trải nghiệm và điều hướng người dùng chưa đăng nhập về trang Login.",
                    ),
                    (
                        "Khi người dùng bị AI khóa tài khoản (`is_blocked = true`), giao diện cần xử lý thế nào?",
                        "Hiển thị thông báo rõ lý do khóa và hướng dẫn liên hệ quản trị viên mở khóa",
                        "Để màn hình trắng không báo gì",
                        "Tự xóa toàn bộ lịch sử học",
                        "Tự cộng 1000 điểm",
                        "A",
                        "Phản hồi minh bạch giúp học viên hiểu nguyên nhân và cách khắc phục.",
                    ),
                ],
            },
            {
                "title": "Tối Ưu Hiệu Năng & Triển Khai Production",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Code Splitting & Lazy Loading",
                        "document",
                        "# Tối Ưu Tải Trang\nDùng `React.lazy()` cho các màn hình ít mở để gói JS ban đầu tải cực nhanh trên mạng di động 4G.",
                    ),
                    (
                        "Build Production & Kiểm Tra Môi Trường",
                        "document",
                        "# Deploy Lên Server\nKiểm tra biến môi trường API URL, cấu hình CORS trên backend và theo dõi log lỗi runtime.",
                    ),
                ],
                "exercises": [
                    (
                        "Kỹ thuật Lazy Loading / Code Splitting mang lại lợi ích gì?",
                        "Giảm kích thước gói JS tải ban đầu, giúp trang mở nhanh hơn",
                        "Tăng thời gian chờ tải trang",
                        "Tăng số lượng request lỗi",
                        "Vô hiệu hóa CSS",
                        "A",
                        "Chỉ tải mã của màn hình khi người dùng thực sự điều hướng tới.",
                    ),
                    (
                        "Khi Frontend React (cổng 3000) gọi API Flask (cổng 5000), lỗi trình duyệt hay chặn là gì nếu chưa cấu hình?",
                        "CORS (Cross-Origin Resource Sharing)",
                        "DNS Server Not Found",
                        "Out Of Disk Space",
                        "SyntaxError HTML",
                        "A",
                        "Backend cần trả header CORS hợp lệ cho phép origin của frontend gọi API.",
                    ),
                    (
                        "Hook nào ghi nhớ giá trị tính toán nặng giữa các lần render?",
                        "`useMemo`",
                        "`useAlert`",
                        "`useLoop`",
                        "`useFetch`",
                        "A",
                        "`useMemo` chỉ tính lại khi dependency thay đổi, tránh tính dư thừa.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "Python Nền Tảng Cho Người Mới Bắt Đầu",
        "slug": "python-nen-tang-cho-nguoi-moi",
        "description": "Khóa học Python miễn phí bài bản từ con số 0: cú pháp sạch, cấu trúc dữ liệu List/Dict, hàm, xử lý file và OOP — bước đệm bắt buộc cho Backend Flask và AI.",
        "price": 0.0,
        "original_price": 699000.0,
        "category_slug": "lap-trinh-python-ai",
        "level": "beginner",
        "duration": "10 giờ",
        "instructor_id": 2,
        "total_students": 3410,
        "rating": 4.9,
        "interest_count": 128,
        "is_featured": 1,
        "lessons": [
            {
                "title": "Làm Quen Python: Biến, Kiểu Dữ Liệu & Nhập Xuất",
                "duration_minutes": 20,
                "is_free": 1,
                "materials": [
                    (
                        "Cú Pháp Thụt Lề (Indentation) & f-string",
                        "document",
                        "# Python Cơ Bản\nPython dùng **thụt lề (4 dấu cách)** để phân chia khối lệnh.\n```python\nhoc_vien = 'Minh'\ndiem = 9.5\nprint(f'Học viên {hoc_vien} đạt {diem} điểm')\n```",
                    ),
                    (
                        "Ép Kiểu & Nhập Dữ Liệu An Toàn",
                        "document",
                        "# Kiểu Dữ Liệu Chính\n`int`, `float`, `str`, `bool`. Chú ý `input()` luôn trả về `str`, cần `int(...)` khi tính toán.",
                    ),
                ],
                "exercises": [
                    (
                        "Python dùng gì để xác định phạm vi khối lệnh (bên trong if, for, def)?",
                        "Thụt lề (Indentation)",
                        "Cặp dấu ngoặc nhọn `{ }`",
                        "Từ khóa `end`",
                        "Dấu chấm phẩy `;`",
                        "A",
                        "Thụt lề đồng nhất (khuyến nghị 4 space) là bắt buộc trong cú pháp Python.",
                    ),
                    (
                        "Hàm `input()` trong Python luôn trả về giá trị thuộc kiểu nào?",
                        "`str` (Chuỗi)",
                        "`int` (Số nguyên)",
                        "`bool`",
                        "`list`",
                        "A",
                        "Cần ép kiểu bằng `int()` hoặc `float()` nếu muốn thực hiện phép toán số học.",
                    ),
                    (
                        "Cách định dạng chuỗi hiện đại và nhanh nhất trong Python 3.6+ là gì?",
                        "f-string (`f'Xin chào {name}'`)",
                        "Nối bằng dấu `-`",
                        "Dùng thẻ `<span>`",
                        "Không hỗ trợ định dạng",
                        "A",
                        "f-string ngắn gọn, dễ đọc và hiệu năng cao.",
                    ),
                ],
            },
            {
                "title": "Cấu Trúc Dữ Liệu List, Tuple, Set & Dictionary",
                "duration_minutes": 30,
                "is_free": 1,
                "materials": [
                    (
                        "List & Dictionary — Xương Sống Của Xử Lý Dữ Liệu",
                        "document",
                        "# List & Dict Trong Thực Tế\n```python\ncourse = {'id': 1, 'title': 'Python', 'xp': 150}\nscores = [85, 92, 78]\nprint(course.get('title', 'N/A'))\n```\nDùng `.get()` để tránh lỗi `KeyError` khi khóa không tồn tại.",
                    ),
                    (
                        "List Comprehension Ngắn Gọn",
                        "document",
                        "# List Comprehension\n```python\npassed = [s for s in scores if s >= 80]\n```",
                    ),
                ],
                "exercises": [
                    (
                        "Cấu trúc dữ liệu nào lưu dữ liệu dạng cặp khóa-giá trị (key-value) giống JSON?",
                        "`dict` (Dictionary)",
                        "`tuple`",
                        "`int`",
                        "`set`",
                        "A",
                        "`dict` ánh xạ key -> value và là cấu trúc phổ biến nhất khi xử lý JSON API.",
                    ),
                    (
                        "Tại sao nên dùng `user.get('rank', 'bronze')` thay vì `user['rank']`?",
                        "Vì `.get()` trả về giá trị mặc định nếu key không tồn tại, tránh crash `KeyError`",
                        "Vì `.get()` xóa key khỏi dict",
                        "Vì `user['rank']` không đọc được chuỗi",
                        "Vì `.get()` chỉ chạy trong Java",
                        "A",
                        "`.get()` giúp đọc dict an toàn với dữ liệu có thể thiếu trường.",
                    ),
                    (
                        "Sự khác biệt chính giữa `list` và `tuple` là gì?",
                        "`list` có thể chỉnh sửa phần tử (mutable), `tuple` không thể thay đổi sau khi tạo (immutable)",
                        "`tuple` chỉ chứa số âm",
                        "`list` không chứa được chuỗi",
                        "Giống nhau hoàn toàn",
                        "A",
                        "`tuple` bất biến thường dùng cho tọa độ hoặc bộ giá trị cố định.",
                    ),
                ],
            },
            {
                "title": "Hàm, Tham Số Mặc Định & Module Chuẩn",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Định Nghĩa Hàm Sạch & Docstring",
                        "document",
                        "# Viết Hàm Tái Sử Dụng\n```python\ndef tinh_tien_do(done: int, total: int) -> int:\n    \"\"\"Tính phần trăm hoàn thành khóa học.\"\"\"\n    return round((done / total) * 100) if total > 0 else 0\n```",
                    ),
                    (
                        "Thư Viện Chuẩn Hữu Ích: `json`, `datetime`, `os`",
                        "document",
                        "# Standard Library\nPython có sẵn `json` để đọc/ghi JSON, `datetime` để tính số ngày không hoạt động của học viên trong hệ thống giám sát AI.",
                    ),
                ],
                "exercises": [
                    (
                        "Từ khóa nào dùng để khai báo hàm trong Python?",
                        "`def`",
                        "`function`",
                        "`func`",
                        "`fn`",
                        "A",
                        "Python dùng từ khóa `def` theo sau là tên hàm và danh sách tham số.",
                    ),
                    (
                        "Module chuẩn nào của Python dùng để chuyển đổi giữa `dict` và chuỗi JSON?",
                        "`json`",
                        "`math`",
                        "`random`",
                        "`turtle`",
                        "A",
                        "`json.dumps()` và `json.loads()` xử lý JSON nhanh chóng.",
                    ),
                    (
                        "Điều gì giúp tránh lỗi chia cho 0 trong hàm `tinh_tien_do(done, total)`?",
                        "Kiểm tra `if total > 0 else 0`",
                        "Tăng `done` lên 100",
                        "Bỏ qua `return`",
                        "Đổi tên biến",
                        "A",
                        "Kiểm tra điều kiện `total > 0` bảo vệ hàm khi khóa học chưa có bài nào.",
                    ),
                ],
            },
            {
                "title": "Xử Lý Ngoại Lệ (Try/Except) & Đọc Ghi File",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Context Manager `with open(...)`",
                        "document",
                        "# Đọc Ghi File An Toàn\n```python\nwith open('report.txt', 'r', encoding='utf-8') as f:\n    content = f.read()\n```\nTừ khóa `with` tự động đóng file ngay cả khi có lỗi xảy ra.",
                    ),
                    (
                        "Bắt Lỗi Cụ Thể Với Try / Except",
                        "document",
                        "# Xử Lý Ngoại Lệ\nLuôn bắt đúng loại lỗi (`ValueError`, `FileNotFoundError`) và ghi log rõ ràng thay vì `except: pass` im lặng.",
                    ),
                ],
                "exercises": [
                    (
                        "Lợi ích của cú pháp `with open(...) as f:` là gì?",
                        "Tự động đóng file sau khi thoát khối lệnh, kể cả khi phát sinh ngoại lệ",
                        "Tăng dung lượng file gấp đôi",
                        "Mã hóa file thành ảnh",
                        "Chỉ đọc được dòng đầu tiên",
                        "A",
                        "Context manager đảm bảo giải phóng tài nguyên hệ thống an toàn.",
                    ),
                    (
                        "Tại sao cần chỉ định `encoding='utf-8'` khi mở file văn bản tiếng Việt trên Windows?",
                        "Để tránh lỗi font hoặc `UnicodeDecodeError` do encoding mặc định hệ điều hành khác UTF-8",
                        "Để file tự dịch sang tiếng Anh",
                        "Để tăng độ sáng màn hình",
                        "Không có tác dụng gì",
                        "A",
                        "UTF-8 bảo toàn đầy đủ ký tự tiếng Việt có dấu trên mọi hệ điều hành.",
                    ),
                    (
                        "Vì sao không nên viết `except: pass` nuốt lỗi im lặng?",
                        "Làm ẩn nguyên nhân thực sự khi hệ thống gặp sự cố, rất khó debug",
                        "Làm Python chạy nhanh hơn",
                        "Giúp bảo mật dữ liệu",
                        "Tự sửa lỗi database",
                        "A",
                        "Cần log hoặc xử lý rõ ràng khi ngoại lệ xảy ra.",
                    ),
                ],
            },
            {
                "title": "Lập Trình Hướng Đối Tượng (OOP) Thực Tế",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Class, Object, `__init__` & Method",
                        "document",
                        "# OOP Trong Mô Hình Hóa Học Viên\n```python\nclass Student:\n    def __init__(self, name, rank='bronze'):\n        self.name = name\n        self.rank = rank\n        self.xp = 0\n\n    def add_xp(self, amount):\n        self.xp += amount\n```",
                    ),
                    (
                        "Kế Thừa (Inheritance) & Đóng Gói",
                        "document",
                        "# Tái Sử Dụng Lớp\nVí dụ lớp `DBConnection` đóng gói chung giao diện cho cả `sqlite` và `mssql` trong EduConnect!",
                    ),
                ],
                "exercises": [
                    (
                        "Phương thức đặc biệt nào tự động chạy khi khởi tạo một đối tượng mới từ Class?",
                        "`__init__`",
                        "`__close__`",
                        "`__main__`",
                        "`__list__`",
                        "A",
                        "`__init__` là hàm khởi tạo thuộc tính ban đầu của đối tượng.",
                    ),
                    (
                        "Tham số đầu tiên `self` trong phương thức của class đại diện cho gì?",
                        "Chính thể hiện (instance) đối tượng đang gọi phương thức",
                        "Thư mục chứa code",
                        "Phiên bản Python",
                        "Tệp CSS",
                        "A",
                        "`self` giúp truy cập và cập nhật các thuộc tính riêng của đối tượng đó.",
                    ),
                    (
                        "Tính chất Đóng gói (Encapsulation) trong OOP mang lại lợi ích gì?",
                        "Gom dữ liệu và phương thức xử lý vào cùng lớp, che giấu chi tiết nội bộ",
                        "Xóa hết hàm cũ",
                        "Không cho tạo đối tượng thứ hai",
                        "Chuyển Python thành HTML",
                        "A",
                        "Giống `DBConnection` che giấu khác biệt SQLite/MSSQL bên dưới một API thống nhất.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "SQL Server & Thiết Kế Cơ Sở Dữ Liệu Quan Hệ",
        "slug": "sql-server-thiet-ke-csdl",
        "description": "Thiết kế bảng chuẩn hóa, khóa chính/khóa ngoại, truy vấn T-SQL nâng cao, JOIN nhiều bảng, Index tối ưu tốc độ trên SQL Server (SSMS 21).",
        "price": 599000.0,
        "original_price": 890000.0,
        "category_slug": "co-so-du-lieu-backend",
        "level": "intermediate",
        "duration": "12 giờ",
        "instructor_id": 2,
        "total_students": 1680,
        "rating": 4.8,
        "interest_count": 69,
        "is_featured": 0,
        "lessons": [
            {
                "title": "Mô Hình Quan Hệ, Primary Key & Foreign Key",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Thiết Kế Bảng Chuẩn Hóa (1NF, 2NF, 3NF)",
                        "document",
                        "# Chuẩn Hóa Dữ Liệu\nTách thực thể rõ ràng: `users`, `courses`, `lessons`, `enrollments` nối nhau qua khóa ngoại (`FOREIGN KEY`) để không trùng lặp dữ liệu.",
                    ),
                    (
                        "Kiểu Dữ Liệu T-SQL Cho Tiếng Việt: NVARCHAR",
                        "document",
                        "# Lưu Tiếng Việt Trên SQL Server\nLuôn dùng `NVARCHAR` (Unicode) với tiền tố `N'...'` khi chèn chuỗi tiếng Việt có dấu vào SQL Server, tránh lỗi mất dấu `?`.",
                    ),
                ],
                "exercises": [
                    (
                        "Vì sao trên SQL Server nên dùng `NVARCHAR` thay vì `VARCHAR` cho tên khóa học tiếng Việt?",
                        "`NVARCHAR` hỗ trợ Unicode đầy đủ giúp lưu tiếng Việt có dấu không bị lỗi ký tự",
                        "`VARCHAR` không lưu được chữ cái",
                        "`NVARCHAR` chỉ lưu số",
                        "Tiết kiệm 100% dung lượng ổ cứng",
                        "A",
                        "`NVARCHAR` lưu Unicode (UTF-16), đảm bảo hiển thị chuẩn tiếng Việt trong SSMS 21.",
                    ),
                    (
                        "Khóa ngoại (`FOREIGN KEY`) có vai trò gì giữa bảng `lessons` và `courses`?",
                        "Đảm bảo toàn vẹn tham chiếu — mỗi bài học phải gắn với một khóa học hợp lệ",
                        "Tự động tạo giao diện web",
                        "Sắp xếp chữ cái A-Z",
                        "Mã hóa mật khẩu",
                        "A",
                        "Foreign Key ngăn tạo dữ liệu mồ côi không thuộc khóa học nào.",
                    ),
                    (
                        "Ràng buộc `UNIQUE(user_id, course_id)` trong bảng `enrollments` giúp gì?",
                        "Ngăn một học viên đăng ký trùng lặp 2 lần cùng một khóa học",
                        "Cho phép đăng ký 100 lần cùng 1 khóa",
                        "Xóa học viên sau 1 ngày",
                        "Đổi tên bảng tự động",
                        "A",
                        "Đảm bảo mỗi cặp `(user_id, course_id)` chỉ xuất hiện tối đa 1 dòng.",
                    ),
                ],
            },
            {
                "title": "Truy Vấn Dữ Liệu, Lọc & Sắp Xếp Với T-SQL",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "SELECT, WHERE, TOP N & OFFSET FETCH",
                        "document",
                        "# Phân Trang Chuẩn SQL Server\n```sql\nSELECT id, title, total_students\nFROM dbo.courses\nWHERE is_locked = 0\nORDER BY total_students DESC\nOFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;\n```",
                    ),
                    (
                        "Hàm Tổng Hợp: COUNT, SUM, AVG, COALESCE",
                        "document",
                        "# Thống Kê Học Viên\nDùng `COALESCE(col, 0)` để thay thế giá trị `NULL` bằng `0` khi tính tổng điểm hoặc số lượt quan tâm.",
                    ),
                ],
                "exercises": [
                    (
                        "Từ khóa T-SQL nào trong SQL Server dùng để lấy 5 dòng đầu tiên (tương đương `LIMIT 5`)?",
                        "`SELECT TOP 5 ...`",
                        "`SELECT FIRST 5 ...`",
                        "`SELECT MAX 5 ...`",
                        "`SELECT TAKE 5 ...`",
                        "A",
                        "SQL Server dùng `TOP N` hoặc `OFFSET ... FETCH NEXT N ROWS ONLY`.",
                    ),
                    (
                        "Hàm `COALESCE(interest_count, 0)` trả về giá trị gì nếu `interest_count` đang là `NULL`?",
                        "`0`",
                        "`NULL`",
                        "`-1`",
                        "Lỗi cú pháp",
                        "A",
                        "`COALESCE` trả về biểu thức khác `NULL` đầu tiên trong danh sách.",
                    ),
                    (
                        "Mệnh đề nào lọc kết quả sau khi đã gom nhóm bằng `GROUP BY`?",
                        "`HAVING`",
                        "`ORDER BY`",
                        "`TOP`",
                        "`DISTINCT`",
                        "A",
                        "`WHERE` lọc từng dòng trước khi gom nhóm; `HAVING` lọc trên nhóm sau `GROUP BY`.",
                    ),
                ],
            },
            {
                "title": "JOIN Nhiều Bảng & Subquery Thống Kê Lộ Trình",
                "duration_minutes": 30,
                "is_free": 0,
                "materials": [
                    (
                        "INNER JOIN vs LEFT JOIN",
                        "document",
                        "# Ghép Dữ Liệu Nhiều Bảng\n- `INNER JOIN`: Chỉ lấy dòng khớp ở cả 2 bảng\n- `LEFT JOIN`: Giữ toàn bộ bảng bên trái dù bảng phải chưa có dữ liệu (ví dụ liệt kê khóa học kèm tên danh mục hoặc tiến độ học viên nếu có).",
                    ),
                    (
                        "Truy Vấn Bảng Xếp Hạng & Giám Sát",
                        "document",
                        "# Kết Hợp Dữ Liệu Đa Bảng\nGhép `users` + `enrollments` + `lesson_quiz_attempts` để tính XP và đánh giá độ tin cậy theo thời gian thực.",
                    ),
                ],
                "exercises": [
                    (
                        "Để hiển thị TẤT CẢ khóa học kể cả những khóa chưa có học viên đăng ký nào, nên dùng loại JOIN nào?",
                        "`LEFT JOIN` từ `courses` sang `enrollments`",
                        "`INNER JOIN`",
                        "`CROSS JOIN`",
                        "`DELETE JOIN`",
                        "A",
                        "`LEFT JOIN` giữ lại mọi khóa học bên trái dù số lượt đăng ký bằng 0.",
                    ),
                    (
                        "Trong bảng `course_prerequisites`, tại sao lại có 2 khóa ngoại đều trỏ về `courses(id)`?",
                        "Để biểu diễn quan hệ tự tham chiếu: Khóa học A yêu cầu học xong Khóa học B trước",
                        "Do viết nhầm bảng",
                        "Để nhân đôi dung lượng bảng",
                        "SQL Server không cho phép 1 khóa ngoại",
                        "A",
                        "Đây là cấu trúc đồ thị tiên quyết giữa các môn học trong cùng bảng `courses`.",
                    ),
                    (
                        "Từ khóa `DISTINCT` dùng để làm gì trong `SELECT COUNT(DISTINCT lesson_id)`?",
                        "Đếm số bài học khác nhau không bị trùng nếu học viên làm lại nhiều lần",
                        "Sắp xếp giảm dần",
                        "Xóa các dòng trùng trong bảng",
                        "Đổi tên cột",
                        "A",
                        "`DISTINCT` loại bỏ trùng lặp khi thống kê số bài duy nhất đã vượt qua.",
                    ),
                ],
            },
            {
                "title": "Transaction, An Toàn Dữ Liệu & Chống SQL Injection",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "ACID Transaction Cho Ví Điện Tử & Đăng Ký Khóa Học",
                        "document",
                        "# Giao Dịch An Toàn\nKhi trừ tiền ví và ghi vào `enrollments`, mọi thao tác phải nằm trong một Transaction: thành công hết (`COMMIT`) hoặc hoàn tác hết (`ROLLBACK`) nếu lỗi giữa chừng.",
                    ),
                    (
                        "Parameterized Query Chống SQL Injection",
                        "document",
                        "# Tuyệt Đối Không Cộng Chuỗi SQL\nLuôn dùng placeholder `?`: `conn.execute('SELECT * FROM users WHERE email=?', (email,))`.",
                    ),
                ],
                "exercises": [
                    (
                        "Cách hiệu quả nhất để ngăn chặn lỗ hổng SQL Injection khi truy vấn bằng Python/pyodbc là gì?",
                        "Dùng Parameterized Query (`?`)",
                        "Cộng chuỗi f-string trực tiếp",
                        "Đổi tên bảng thành chữ hoa",
                        "Ẩn đường dẫn URL",
                        "A",
                        "Parameterized Query tách biệt hoàn toàn cấu trúc lệnh SQL và dữ liệu người dùng nhập.",
                    ),
                    (
                        "Nếu bước trừ số dư ví thành công nhưng bước ghi vào `enrollments` gặp lỗi, Transaction cần làm gì?",
                        "Thực hiện `ROLLBACK` để hoàn lại tiền về trạng thái ban đầu",
                        "Thực hiện `COMMIT` luôn",
                        "Tắt máy chủ SQL Server",
                        "Bỏ qua lỗi",
                        "A",
                        "Tính nguyên tử (Atomicity) đảm bảo không xảy ra tình trạng mất tiền mà không có khóa học.",
                    ),
                    (
                        "Chữ 'A' trong chuẩn ACID của giao dịch cơ sở dữ liệu đại diện cho gì?",
                        "Atomicity (Tính nguyên tử)",
                        "Array",
                        "Animation",
                        "Algorithm",
                        "A",
                        "ACID: Atomicity, Consistency, Isolation, Durability.",
                    ),
                ],
            },
            {
                "title": "Index & Tối Ưu Hiệu Năng Truy Vấn Lớn",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Clustered vs Non-Clustered Index",
                        "document",
                        "# Tăng Tốc Truy Vấn\nĐánh Index trên các cột hay dùng trong `WHERE`, `JOIN`, `ORDER BY` như `user_id`, `course_id`, `email` giúp tránh quét toàn bảng (`Table Scan`).",
                    ),
                    (
                        "Đọc Execution Plan Trong SSMS 21",
                        "document",
                        "# Phân Tích Truy Vấn\nDùng `Include Actual Execution Plan` trong SSMS 21 để phát hiện Table Scan tốn chi phí và bổ sung Index kịp thời.",
                    ),
                ],
                "exercises": [
                    (
                        "Lợi ích chính của việc tạo Non-Clustered Index trên cột thường tìm kiếm (như `email`) là gì?",
                        "Tìm dòng dữ liệu cực nhanh mà không cần quét tuần tự toàn bảng",
                        "Giảm số lượng dòng trong bảng",
                        "Tự động sao lưu sang đám mây",
                        "Mã hóa cột đó",
                        "A",
                        "Index hoạt động như mục lục sách giúp nhảy thẳng tới bản ghi cần tìm.",
                    ),
                    (
                        "Nhược điểm nếu tạo quá nhiều Index không cần thiết trên một bảng ghi liên tục là gì?",
                        "Làm chậm các thao tác `INSERT`, `UPDATE`, `DELETE` vì phải cập nhật lại toàn bộ Index",
                        "Làm câu lệnh `SELECT` bị sai kết quả",
                        "Mất khóa chính",
                        "Không lưu được tiếng Việt",
                        "A",
                        "Mỗi Index đều tốn chi phí bảo trì khi dữ liệu thay đổi.",
                    ),
                    (
                        "Mỗi bảng trong SQL Server có thể có tối đa bao nhiêu Clustered Index?",
                        "1",
                        "10",
                        "Không giới hạn",
                        "0",
                        "A",
                        "Clustered Index quy định thứ tự lưu trữ vật lý của dữ liệu bảng nên chỉ có duy nhất 1.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "Backend API Với Python Flask & Bảo Mật JWT",
        "slug": "backend-api-python-flask-jwt",
        "description": "Xây dựng RESTful API chuẩn cho cả Web và Mobile App (Android/iOS): Routing, xác thực Session + Bearer Token, upload tệp, phân quyền Admin và kết nối SQL Server.",
        "price": 949000.0,
        "original_price": 1450000.0,
        "category_slug": "co-so-du-lieu-backend",
        "level": "advanced",
        "duration": "16 giờ",
        "instructor_id": 2,
        "total_students": 1120,
        "rating": 4.8,
        "interest_count": 58,
        "is_featured": 0,
        "lessons": [
            {
                "title": "Kiến Trúc RESTful API & HTTP Status Codes",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Chuẩn Hóa Endpoint & HTTP Methods",
                        "document",
                        "# RESTful API Design\n- `GET /api/courses`: Lấy danh sách\n- `POST /api/enroll`: Tạo mới đăng ký\n- `PUT/PATCH`: Cập nhật\n- `DELETE`: Xóa\n\n## Status Code Quan Trọng\n`200` OK, `201` Created, `400` Bad Request, `401` Unauthorized, `403` Forbidden, `404` Not Found.",
                    ),
                    (
                        "Trả JSON Nhất Quán Cho Mobile & Web",
                        "document",
                        "# Cấu Trúc Response Chuẩn\n`{\"success\": true, \"data\": {...}, \"message\": \"...\"}` giúp client dễ xử lý thống nhất.",
                    ),
                ],
                "exercises": [
                    (
                        "Mã trạng thái HTTP nào biểu thị người dùng chưa đăng nhập hoặc token không hợp lệ?",
                        "401 Unauthorized",
                        "200 OK",
                        "404 Not Found",
                        "500 Internal Server Error",
                        "A",
                        "401 báo hiệu thiếu xác thực; 403 báo đã đăng nhập nhưng bị cấm/chưa đủ quyền.",
                    ),
                    (
                        "Khi bài tập bị khóa do học viên chưa xem xong tài liệu/video, backend nên trả về mã nào?",
                        "403 Forbidden kèm `error_code` rõ ràng",
                        "200 OK",
                        "301 Redirect",
                        "204 No Content",
                        "A",
                        "403 thể hiện rõ yêu cầu bị từ chối do chưa thỏa điều kiện mở khóa.",
                    ),
                    (
                        "Phương thức HTTP nào phù hợp nhất cho thao tác chỉ đọc danh sách bảng xếp hạng?",
                        "GET",
                        "DELETE",
                        "PUT",
                        "PATCH",
                        "A",
                        "`GET` là phương thức an toàn, không làm thay đổi trạng thái server.",
                    ),
                ],
            },
            {
                "title": "Xác Thực Kép: Cookie Session & Mobile Bearer Token",
                "duration_minutes": 30,
                "is_free": 1,
                "materials": [
                    (
                        "Tại Sao Mobile App Cần Bearer Token?",
                        "document",
                        "# Dual Auth Trong EduConnect\nTrình duyệt web dùng Session Cookie, trong khi ứng dụng Mobile (`React Native / Android APK`) gửi header:\n`Authorization: Bearer <token>`\n\nDùng `itsdangerous` (hoặc JWT) ký token có thời hạn để không ai giả mạo được `user_id`.",
                    ),
                    (
                        "Băm Mật Khẩu An Toàn Với PBKDF2 / Bcrypt",
                        "document",
                        "# Tuyệt Đối Không Lưu Mật Khẩu Thô\nLuôn dùng `generate_password_hash` và `check_password_hash` của Werkzeug để bảo vệ tài khoản học viên.",
                    ),
                ],
                "exercises": [
                    (
                        "Header HTTP chuẩn nào dùng để Mobile App gửi token xác thực lên server?",
                        "`Authorization: Bearer <token>`",
                        "`Cookie-Secret: <token>`",
                        "`User-Password: <token>`",
                        "`Accept-Encoding: <token>`",
                        "A",
                        "`Authorization: Bearer` là chuẩn công nghiệp cho API Mobile và SPA.",
                    ),
                    (
                        "Tại sao không bao giờ được lưu mật khẩu dạng chữ thuần (plain text) trong database?",
                        "Nếu database bị lộ, kẻ xấu sẽ đọc được toàn bộ mật khẩu của người dùng",
                        "Vì SQL Server không lưu được chữ",
                        "Vì mật khẩu thô chiếm nhiều gigabyte",
                        "Vì mật khẩu thô không dùng được cho GET",
                        "A",
                        "Băm mật khẩu một chiều kèm muối (salt) bảo vệ người dùng ngay cả khi lộ DB.",
                    ),
                    (
                        "Token được ký (Signed Token) giúp server xác minh điều gì?",
                        "Token do chính server phát hành, chưa bị chỉnh sửa và chưa hết hạn",
                        "Tốc độ mạng của điện thoại",
                        "Dung lượng pin thiết bị",
                        "Hệ điều hành máy khách",
                        "A",
                        "Chữ ký mật mã ngăn chặn việc sửa `user_id` bên trong token.",
                    ),
                ],
            },
            {
                "title": "Bảo Vệ Route, Phân Quyền Admin & Chặn Tài Khoản",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Decorator `@login_required` & `@admin_required`",
                        "document",
                        "# Middleware Kiểm Tra Tập Trung\nMọi API học tập đều kiểm tra thêm trạng thái `is_blocked`: nếu học viên bị AI tự động khóa vì không hoạt động sau 3 lần cảnh báo thì chặn thao tác và trả thông báo mở khóa.",
                    ),
                    (
                        "Kiểm Tra Quyền Sở Hữu Dữ Liệu (IDOR Prevention)",
                        "document",
                        "# Phòng Chống IDOR\nLuôn lấy `user_id` từ `session` / `Bearer token` đã xác thực chứ không tin `user_id` do client tự truyền lên form.",
                    ),
                ],
                "exercises": [
                    (
                        "Lỗ hổng IDOR xảy ra khi nào?",
                        "Khi API tin tưởng `user_id` client gửi lên mà không kiểm tra người đang đăng nhập có quyền truy cập bản ghi đó không",
                        "Khi dùng HTTPS",
                        "Khi dùng SQLite",
                        "Khi đặt tên biến dài",
                        "A",
                        "Luôn lấy danh tính từ token/session đã xác minh và kiểm tra quyền sở hữu.",
                    ),
                    (
                        "Khi học viên bị AI khóa tài khoản (`is_blocked = 1`), backend cần phản hồi thế nào tại các route học tập?",
                        "Từ chối thao tác và trả về thông tin lý do khóa minh bạch",
                        "Cho phép nộp bài bình thường như không có gì",
                        "Xóa luôn tài khoản khỏi database",
                        "Trả về mã 200 kèm dữ liệu rỗng",
                        "A",
                        "Kiểm tra `is_blocked` tập trung bảo đảm kỷ luật hệ thống giám sát.",
                    ),
                    (
                        "Lợi ích của việc viết Decorator `@admin_required` trong Flask là gì?",
                        "Tránh lặp lại code kiểm tra quyền ở hàng chục route quản trị",
                        "Tăng số dòng code lặp",
                        "Biến mọi user thành Admin",
                        "Tắt CORS",
                        "A",
                        "Tập trung logic kiểm tra quyền tại 1 chỗ duy nhất giảm thiểu sai sót.",
                    ),
                ],
            },
            {
                "title": "Xử Lý Upload File An Toàn & Phục Vụ Media",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Kiểm Tra Phần Mở Rộng, Dung Lượng & Secure Filename",
                        "document",
                        "# Bảo Mật Upload Tệp\n- Dùng `secure_filename` loại bỏ ký tự `../` (Path Traversal)\n- Chỉ cho phép danh sách trắng (`.pdf`, `.png`, `.jpg`)\n- Giới hạn `MAX_CONTENT_LENGTH`.",
                    ),
                    (
                        "Tách Lớp Storage Abstraction",
                        "document",
                        "# Lưu Trữ Linh Hoạt\nThiết kế service lưu trữ tách biệt giúp dễ chuyển từ ổ đĩa local sang S3/Cloud Storage sau này.",
                    ),
                ],
                "exercises": [
                    (
                        "Hàm `secure_filename` giúp phòng chống lỗ hổng bảo mật nào khi upload file?",
                        "Path Traversal (ghi đè file hệ thống qua tên file chứa `../`)",
                        "CSS Overflow",
                        "Memory Leak trên trình duyệt",
                        "Font Missing",
                        "A",
                        "Làm sạch tên file ngăn kẻ tấn công điều hướng đường dẫn lưu file ra ngoài thư mục cho phép.",
                    ),
                    (
                        "Cách kiểm soát loại tệp upload an toàn nhất là gì?",
                        "Dùng danh sách trắng (Allowlist) các định dạng hợp lệ và kiểm tra dung lượng tối đa",
                        "Cho phép upload cả file `.exe`, `.py`",
                        "Không kiểm tra gì",
                        "Chỉ đổi màu nút upload",
                        "A",
                        "Allowlist chặt chẽ hơn blocklist và ngăn chạy mã độc trên server.",
                    ),
                    (
                        "Vì sao nên giới hạn `MAX_CONTENT_LENGTH` trong Flask?",
                        "Ngăn người dùng gửi file quá lớn làm tràn ổ đĩa hoặc nghẽn RAM server",
                        "Để tải ảnh nhanh gấp 100 lần",
                        "Để tắt HTTPS",
                        "Để bỏ qua xác thực",
                        "A",
                        "Giới hạn kích thước request bảo vệ tài nguyên máy chủ.",
                    ),
                ],
            },
            {
                "title": "Kiểm Thử API Tự Động & Vận Hành Đa Môi Trường",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Viết Integration Test Với Flask `test_client()`",
                        "document",
                        "# Kiểm Thử API End-to-End\nDùng `unittest` + `app.test_client()` để kiểm tra luồng đăng nhập -> xem tài liệu -> mở khóa làm bài -> chấm điểm -> nâng hạng trên DB cô lập.",
                    ),
                    (
                        "Cấu Hình CORS & Biến Môi Trường",
                        "document",
                        "# Vận Hành Production\nKhông hardcode mật khẩu SQL Server vào code git; dùng biến môi trường hoặc file cấu hình riêng được ignore.",
                    ),
                ],
                "exercises": [
                    (
                        "Công cụ nào có sẵn trong Flask giúp giả lập HTTP request để viết test tự động không cần bật server thật?",
                        "`app.test_client()`",
                        "`app.sleep()`",
                        "`app.shutdown()`",
                        "`flask.css()`",
                        "A",
                        "`test_client()` cho phép test nhanh toàn bộ route và status code trong bộ nhớ.",
                    ),
                    (
                        "Tại sao mỗi test case nên dùng một database tạm riêng (ví dụ `tempfile.TemporaryDirectory`)?",
                        "Để các bài test độc lập hoàn toàn và không làm bẩn dữ liệu thật của người dùng",
                        "Để xóa sạch dữ liệu thật mỗi lần test",
                        "Để không thể chạy lại lần 2",
                        "Để bỏ qua kiểm tra SQL",
                        "A",
                        "Cô lập dữ liệu test giúp kết quả kiểm thử luôn đáng tin cậy.",
                    ),
                    (
                        "Thông tin nhạy cảm như `SECRET_KEY` hoặc chuỗi kết nối DB production nên lưu ở đâu?",
                        "Biến môi trường (`.env`) ngoài kho mã nguồn công khai",
                        "Viết thẳng lên trang chủ HTML",
                        "Gửi vào bình luận khóa học",
                        "Đặt trong tên file ảnh",
                        "A",
                        "Giữ bí mật khóa cấu hình ngăn rò rỉ khi đẩy code lên Git.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "Ứng Dụng AI & Prompt Engineering Trong Học Tập",
        "slug": "ung-dung-ai-prompt-engineering",
        "description": "Làm chủ kỹ thuật viết Prompt chuẩn xác, dùng AI làm gia sư cá nhân hóa kế hoạch ôn tập, tóm tắt tài liệu và sinh bài luyện tập tự động.",
        "price": 399000.0,
        "original_price": 699000.0,
        "category_slug": "lap-trinh-python-ai",
        "level": "beginner",
        "duration": "8 giờ",
        "instructor_id": 3,
        "total_students": 2590,
        "rating": 4.9,
        "interest_count": 115,
        "is_featured": 1,
        "lessons": [
            {
                "title": "Nguyên Lý Hoạt Động LLM & Cấu Trúc Prompt Chuẩn",
                "duration_minutes": 20,
                "is_free": 1,
                "materials": [
                    (
                        "Khung Prompt RTCF (Role - Task - Context - Format)",
                        "document",
                        "# Viết Prompt Chất Lượng Cao\n- **Role**: Đóng vai giảng viên Python kinh nghiệm\n- **Task**: Giải thích khái niệm & tạo 3 câu hỏi kiểm tra\n- **Context**: Học viên mới học, vừa sai phần vòng lặp\n- **Format**: Trả về JSON có giải thích tiếng Việt ngắn gọn.",
                    ),
                    (
                        "Hiểu Hiện Tượng Ảo Giác (Hallucination) & Cách Kiểm Chứng",
                        "document",
                        "# Tư Duy Phản Biện Với AI\nAI có thể tự tin đưa thông tin sai lệch nếu thiếu ngữ cảnh. Luôn cung cấp tài liệu gốc và yêu cầu AI trích dẫn nguồn hoặc chạy kiểm chứng lại.",
                    ),
                ],
                "exercises": [
                    (
                        "4 thành phần trong khung viết Prompt RTCF là gì?",
                        "Role - Task - Context - Format",
                        "Run - Test - Copy - Fix",
                        "Read - Type - Click - Finish",
                        "RAM - CPU - Disk - GPU",
                        "A",
                        "Cung cấp đủ Vai trò, Nhiệm vụ, Ngữ cảnh và Định dạng đầu ra giúp AI trả lời chính xác.",
                    ),
                    (
                        "Hiện tượng AI tự bịa ra thông tin nghe có vẻ hợp lý nhưng sai thực tế gọi là gì?",
                        "Hallucination (Ảo giác)",
                        "Compilation",
                        "Compression",
                        "Pagination",
                        "A",
                        "Luôn đối chiếu kết quả AI với tài liệu chuẩn hoặc thực nghiệm.",
                    ),
                    (
                        "Cách giảm thiểu Hallucination khi nhờ AI giải thích tài liệu khóa học?",
                        "Đưa trực tiếp đoạn tài liệu chuẩn vào ngữ cảnh (Context) và yêu cầu chỉ dựa trên đó",
                        "Viết prompt càng mơ hồ càng tốt",
                        "Yêu cầu AI đoán bừa",
                        "Không đọc lại câu trả lời",
                        "A",
                        "Grounding theo tài liệu nguồn (RAG) nâng cao độ chính xác rõ rệt.",
                    ),
                ],
            },
            {
                "title": "Few-Shot Prompting & Chain-of-Thought",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Few-Shot: Dạy AI Theo Mẫu Ví Dụ",
                        "document",
                        "# Few-Shot Prompting\nCung cấp 2-3 ví dụ mẫu về định dạng câu hỏi trắc nghiệm (Câu hỏi + A/B/C/D + Đáp án + Giải thích) để AI sinh hàng loạt câu hỏi đồng nhất.",
                    ),
                    (
                        "Chain-of-Thought (Suy Luận Từng Bước)",
                        "document",
                        "# Chia Nhỏ Suy Luận\nYêu cầu AI phân tích từng bước với bài toán logic, giúp giảm hẳn sai sót khi giải thích lỗi code cho học viên.",
                    ),
                ],
                "exercises": [
                    (
                        "Kỹ thuật đưa 2-3 ví dụ mẫu đầu vào/đầu ra trong prompt được gọi là gì?",
                        "Few-Shot Prompting",
                        "Zero-Pixel",
                        "Hardcoding",
                        "Overclocking",
                        "A",
                        "Few-shot giúp mô hình học nhanh định dạng và giọng văn mong muốn.",
                    ),
                    (
                        "Chain-of-Thought giúp cải thiện chất lượng câu trả lời ở loại tác vụ nào nhất?",
                        "Suy luận logic, toán học và tìm lỗi code từng bước",
                        "Đổi độ sáng màn hình",
                        "Tăng tốc Wi-Fi",
                        "Nén ảnh PNG",
                        "A",
                        "Phân tích trung gian từng bước giảm nhảy cóc sai lầm.",
                    ),
                    (
                        "Zero-Shot Prompting khác gì với Few-Shot?",
                        "Zero-Shot không cung cấp ví dụ mẫu mà chỉ mô tả trực tiếp yêu cầu",
                        "Zero-Shot chạy không cần chữ nào",
                        "Zero-Shot luôn chính xác 100% hơn Few-Shot",
                        "Few-Shot chỉ chạy khi mất mạng",
                        "A",
                        "Zero-shot dùng cho tác vụ đơn giản; Few-shot dùng khi cần chuẩn đầu ra chặt chẽ.",
                    ),
                ],
            },
            {
                "title": "Xây Dựng Kế Hoạch Ôn Tập Cá Nhân Hóa Bằng AI",
                "duration_minutes": 20,
                "is_free": 0,
                "materials": [
                    (
                        "Phân Tích Điểm Yếu Sau Bài Quiz",
                        "document",
                        "# AI Gia Sư Thông Minh\nKhi học viên làm bài dưới 70%, hệ thống ghi nhận danh sách câu sai (`weak_points`) để sinh kế hoạch học bù theo từng bước cụ thể tại nhà.",
                    ),
                    (
                        "Kỹ Thuật Lặp Ngắt Quãng (Spaced Repetition)",
                        "document",
                        "# Ôn Tập Ghi Nhớ Dài Hạn\nKết hợp bài tập về nhà sau 1 ngày, 3 ngày và 7 ngày để kiến thức chuyển từ trí nhớ ngắn hạn sang dài hạn.",
                    ),
                ],
                "exercises": [
                    (
                        "Dữ liệu đầu vào quan trọng nhất giúp AI lập kế hoạch học bù trúng đích là gì?",
                        "Danh sách điểm yếu (`weak_points`) từ những câu học viên vừa làm sai",
                        "Màu ảnh đại diện",
                        "Kích thước màn hình",
                        "Tên nhà mạng",
                        "A",
                        "Phân tích đúng lỗ hổng kiến thức giúp tiết kiệm thời gian ôn tập.",
                    ),
                    (
                        "Phương pháp Spaced Repetition khuyên người học làm gì?",
                        "Ôn tập lại kiến thức theo các khoảng thời gian giãn cách tăng dần",
                        "Học dồn 12 tiếng liên tục rồi bỏ 1 tháng",
                        "Không bao giờ ôn lại bài cũ",
                        "Chỉ đọc tiêu đề bài học",
                        "A",
                        "Ôn ngắt quãng chống quên tự nhiên hiệu quả gấp nhiều lần học nhồi.",
                    ),
                    (
                        "Vai trò của mục tiêu học hàng ngày (`daily_goal_minutes`) ở chế độ Học Tại Nhà là gì?",
                        "Duy trì chuỗi ngày học đều đặn và tránh cảnh báo gián đoạn từ AI",
                        "Khóa nút làm bài tập",
                        "Xóa hết khóa học đã mua",
                        "Giảm điểm xếp hạng",
                        "A",
                        "Mục tiêu nhỏ hàng ngày tạo thói quen học tập bền vững.",
                    ),
                ],
            },
            {
                "title": "Structured Output (JSON) & Tích Hợp Vào Ứng Dụng",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Ép Định Dạng JSON Cho Hệ Thống Backend",
                        "document",
                        "# Kết Nối AI Vào Code Python\nYêu cầu LLM trả JSON khớp schema để backend lưu thẳng vào bảng `lesson_study_plans` hoặc chấm điểm tự động.",
                    ),
                    (
                        "Cơ Chế Fallback Khi AI Ngoài Gặp Sự Cố",
                        "document",
                        "# Thiết Kế Hệ Thống Tin Cậy\nLuôn có bộ quy tắc fallback nội bộ (Rule-based / Heuristic) để app vẫn tạo được lộ trình và cảnh báo chính xác ngay cả khi API LLM bị timeout.",
                    ),
                ],
                "exercises": [
                    (
                        "Vì sao khi tích hợp AI vào backend nên yêu cầu trả về JSON theo schema cố định?",
                        "Để code Python dễ parse bằng `json.loads()` và lưu vào database không lỗi",
                        "Để người dùng đọc khó hơn",
                        "Vì SQL Server chỉ lưu được JSON",
                        "Để tăng độ dài văn bản",
                        "A",
                        "Structured Output giúp giao tiếp giữa AI và phần mềm ổn định, tin cậy.",
                    ),
                    (
                        "Cơ chế Fallback trong hệ thống AI EduConnect dùng để làm gì?",
                        "Đảm bảo tính năng vẫn hoạt động ổn định bằng logic nội bộ nếu dịch vụ AI ngoài gián đoạn",
                        "Tắt toàn bộ website",
                        "Xóa bảng xếp hạng",
                        "Ngăn người dùng đăng nhập",
                        "A",
                        "Fallback đảm bảo trải nghiệm học tập không bị đứt gãy.",
                    ),
                    (
                        "Thao tác nào giúp kiểm tra nhanh dữ liệu JSON trả về từ AI hợp lệ trước khi lưu DB?",
                        "Parse thử bằng `json.loads()` và kiểm tra các khóa bắt buộc trong `try/except`",
                        "Lưu thẳng chuỗi thô chưa kiểm tra",
                        "Đổi đuôi file thành `.png`",
                        "Bỏ qua khóa chính",
                        "A",
                        "Validate schema bảo vệ tính toàn vẹn dữ liệu trong SQL Server.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "Phân Tích Dữ Liệu & Hệ Thống AI Giám Sát Học Tập",
        "slug": "phan-tich-du-lieu-ai-giam-sat",
        "description": "Khóa học Capstone nâng cao: Xây dựng thuật toán chấm điểm độ tin cậy, chất lượng học tập, sắp xếp lộ trình tiên quyết (Topological Sort) và cơ chế AI cảnh báo 3 lần tự động khóa.",
        "price": 1199000.0,
        "original_price": 1790000.0,
        "category_slug": "lap-trinh-python-ai",
        "level": "advanced",
        "duration": "15 giờ",
        "instructor_id": 3,
        "total_students": 890,
        "rating": 4.9,
        "interest_count": 64,
        "is_featured": 1,
        "lessons": [
            {
                "title": "Thu Thập Sự Kiện Giám Sát Người Học (Telemetry)",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Thiết Kế Bảng Nhật Ký Giám Sát (`learner_monitoring_logs`)",
                        "document",
                        "# Hệ Thống Giám Sát Học Tập\nGhi nhận các sự kiện thực tế:\n- `heartbeat`: Học viên đang tập trung học\n- `tab_switch`: Chuyển tab khi đang làm bài\n- `idle_timeout`: Treo máy không thao tác\n- `rapid_submit`: Nộp bài quá nhanh bất thường (< 12s)\n- `study_gate_blocked`: Cố làm bài khi chưa đọc tài liệu.",
                    ),
                    (
                        "Điểm Tập Trung (Focus Score) & Ngưỡng Cảnh Báo",
                        "document",
                        "# Tính Toán Chỉ Số Tập Trung\nMỗi vi phạm trừ `focus_delta` phù hợp, đồng thời cộng thưởng khi hoàn thành trung thực (`quiz_focus_ok`).",
                    ),
                ],
                "exercises": [
                    (
                        "Sự kiện `rapid_submit` trong hệ thống giám sát EduConnect phát hiện hành vi nào?",
                        "Học viên nộp bài trắc nghiệm quá nhanh một cách bất thường (đánh lụi)",
                        "Học viên xem hết video bài giảng",
                        "Học viên đăng ký khóa học mới",
                        "Học viên nâng hạng thành công",
                        "A",
                        "Nộp bài nhanh hơn thời gian đọc tối thiểu cho thấy dấu hiệu làm bài thiếu nghiêm túc.",
                    ),
                    (
                        "Sự kiện `heartbeat` gửi định kỳ trong lúc học có tác dụng gì?",
                        "Xác nhận học viên vẫn đang hiện diện học tập thực sự và tích lũy thời gian học",
                        "Làm tắt trình duyệt",
                        "Chặn kết nối mạng",
                        "Xóa điểm XP",
                        "A",
                        "Heartbeat đo thời gian tập trung thực thay vì chỉ mở trang rồi bỏ đi.",
                    ),
                    (
                        "Sự kiện `study_gate_blocked` xảy ra khi nào?",
                        "Khi học viên cố gắng làm bài tập trước lúc xem đủ tài liệu và video bài giảng",
                        "Khi học viên đạt 100 điểm bài thi",
                        "Khi admin mở khóa tài khoản",
                        "Khi nạp tiền vào ví",
                        "A",
                        "Cơ chế Study Gate bảo đảm học viên nắm lý thuyết trước khi làm bài.",
                    ),
                ],
            },
            {
                "title": "Đánh Giá Độ Tin Cậy, Chất Lượng & Xếp Hạng Học Viên",
                "duration_minutes": 30,
                "is_free": 1,
                "materials": [
                    (
                        "Công Thức Đánh Giá Đa Chiều (Reliability & Quality)",
                        "document",
                        "# Mô Hình Chấm Điểm Học Viên\n- **Reliability Score**: Dựa trên mức chuyên cần, tỷ lệ học tài liệu/video trước quiz, chuỗi học tại nhà và lịch sử không vi phạm giám sát.\n- **Quality Score**: Dựa trên điểm trung bình bài kiểm tra, tỷ lệ vượt qua và tiến độ hoàn thành khóa học.",
                    ),
                    (
                        "Kết Hợp Đánh Giá Giảng Viên & Hệ Thống Tự Động",
                        "document",
                        "# Đánh Giá Toàn Diện\nĐiểm tự động được kết hợp cân bằng với nhận xét trực tiếp từ giảng viên/admin trong bảng `user_evaluations`.",
                    ),
                ],
                "exercises": [
                    (
                        "Chỉ số `Reliability Score` (Độ tin cậy) chủ yếu phản ánh điều gì ở học viên?",
                        "Tính chuyên cần, học đúng quy trình xem tài liệu/video và trung thực khi kiểm tra",
                        "Số tiền nạp vào ví",
                        "Số lần đổi ảnh đại diện",
                        "Chiều dài mật khẩu",
                        "A",
                        "Độ tin cậy đo sự kỷ luật và tính trung thực trong quá trình học.",
                    ),
                    (
                        "Chỉ số `Quality Score` (Chất lượng học tập) phản ánh chủ yếu yếu tố nào?",
                        "Kết quả làm bài, tỷ lệ pass quiz và tiến độ nắm vững kiến thức",
                        "Thời gian tắt máy",
                        "Số lần đăng xuất",
                        "Tên thiết bị sử dụng",
                        "A",
                        "Chất lượng thể hiện năng lực tiếp thu và kết quả học thuật của học viên.",
                    ),
                    (
                        "Hệ thống Nâng hạng học viên (Đồng -> Bạc -> Vàng -> Bạch Kim -> Kim Cương) dựa trên yếu tố nào?",
                        "Điểm XP tích lũy từ bài học, quiz đạt chuẩn và nhiệm vụ tại nhà",
                        "Ngẫu nhiên mỗi tuần",
                        "Thứ tự chữ cái trong tên",
                        "Số lượng tab mở trên Chrome",
                        "A",
                        "Học tập nghiêm túc tích XP giúp học viên thăng hạng minh bạch trên Bảng Xếp Hạng.",
                    ),
                ],
            },
            {
                "title": "Cơ Chế AI Cảnh Báo 3 Lần & Tự Động Block Tài Khoản",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Máy Trạng Thái Cảnh Báo (State Machine 0 -> 1 -> 2 -> 3 -> Block)",
                        "document",
                        "# Quy Trình 3 Lần Thông Báo Trước Khi Khóa\n1. Lần 1: Nhắc nhở nhẹ khi gián đoạn học\n2. Lần 2: Cảnh báo mức trung bình kèm gợi ý lộ trình ngắn\n3. Lần 3: Cảnh báo tối hậu thư trước khi khóa\n4. Sau 3 lần vẫn không hoạt động -> **AI tự động chuyển `is_blocked = 1`** và lưu `ai_notifications`.",
                    ),
                    (
                        "Reset Cảnh Báo Khi Học Viên Quay Lại",
                        "document",
                        "# Khuyến Khích Quay Lại Học\nNgay khi học viên mở bài học, xem tài liệu hoặc hoàn thành bài tập tại nhà, `touch_user_activity(..., reset_warnings=True)` lập tức đưa bộ đếm cảnh báo về `0`.",
                    ),
                ],
                "exercises": [
                    (
                        "Theo quy tắc giám sát của EduConnect, học viên bị AI tự động block sau khi nhận đủ bao nhiêu lần thông báo không hoạt động?",
                        "3 lần thông báo cảnh báo trước đó",
                        "1 lần ngay lập tức không báo trước",
                        "100 lần",
                        "Không bao giờ khóa",
                        "A",
                        "Hệ thống gửi đủ 3 cảnh báo (lần 1, 2, 3) trước khi thực thi khóa tự động.",
                    ),
                    (
                        "Điều gì xảy ra với bộ đếm `inactivity_warnings` khi học viên quay lại học bài hoặc hoàn thành nhiệm vụ?",
                        "Được reset về `0` thông qua `touch_user_activity(..., reset_warnings=True)`",
                        "Tăng thêm 1",
                        "Giữ nguyên vĩnh viễn",
                        "Chuyển sang khóa ngay",
                        "A",
                        "Khuyến khích học viên chủ động quay lại học tập đều đặn.",
                    ),
                    (
                        "Ai có quyền mở khóa (`unblock_user`) sau khi học viên bị AI block?",
                        "Quản trị viên (Admin) trên trang Giám sát / Quản lý học viên",
                        "Bất kỳ học viên nào khác",
                        "Không ai mở được",
                        "Trình duyệt tự mở sau 1 giây",
                        "A",
                        "Admin kiểm tra lý do và mở khóa kèm reset cảnh báo cho học viên.",
                    ),
                ],
            },
            {
                "title": "Thuật Toán Lộ Trình Tiên Quyết (Topological Sort) & Đề Xuất Chương Trình",
                "duration_minutes": 30,
                "is_free": 0,
                "materials": [
                    (
                        "Sắp Xếp Topo Kết Hợp Điểm Ưu Tiên Đa Yếu Tố",
                        "document",
                        "# Thuật Toán Đề Xuất Môn Học Trước - Sau\n1. Kiểm tra `course_prerequisites`: Môn có tiên quyết chưa đạt bị đánh dấu khóa (`can_learn_now = False`) và phải xếp sau môn nền tảng.\n2. Giữa các môn cùng mở khóa sẵn, chấm `priority_score` từ: số lượng học viên (`total_students`), độ quan tâm (`interest_count`), sở thích danh mục và số môn sau được mở khóa.",
                    ),
                    (
                        "Đề Xuất Chương Trình Đào Tạo Khác Khi Hoàn Tất",
                        "document",
                        "# Chuyển Tiếp Chương Trình\nKhi học viên hoàn thành 100% các môn trong `active_program`, AI tự động đề xuất các `alternative_programs` hoặc chương trình nâng cao mở rộng phù hợp.",
                    ),
                ],
                "exercises": [
                    (
                        "Thuật toán sắp xếp nào bảo đảm môn tiên quyết luôn đứng trước môn phụ thuộc trong lộ trình?",
                        "Topological Sort (Sắp xếp Topo theo đồ thị có hướng)",
                        "Bubble Sort theo tên A-Z",
                        "Xáo trộn ngẫu nhiên (Shuffle)",
                        "Sắp xếp theo giá tăng dần",
                        "A",
                        "Topological Sort giữ đúng thứ tự phụ thuộc tiên quyết của chương trình đào tạo.",
                    ),
                    (
                        "Giữa hai môn học đều đã mở khóa sẵn, AI ưu tiên xếp môn nào lên trước?",
                        "Môn có điểm ưu tiên cao hơn dựa trên số học viên, độ quan tâm và vai trò mở khóa môn sau",
                        "Môn có ít người quan tâm nhất",
                        "Môn bị khóa bởi quản trị viên",
                        "Môn có lỗi dữ liệu",
                        "A",
                        "Kết hợp popularity, interest_count và unlocking impact tạo đề xuất thông minh.",
                    ),
                    (
                        "Khi học viên học xong hết tất cả các môn trong chương trình hiện tại, AI làm gì tiếp theo?",
                        "Đề xuất chương trình đào tạo thay thế hoặc chương trình nâng cao tiếp theo",
                        "Khóa tài khoản ngay lập tức",
                        "Xóa toàn bộ chứng chỉ",
                        "Bắt học lại từ đầu bài 1",
                        "A",
                        "Giữ mạch phát triển liên tục cho học viên khi hoàn tất mục tiêu cũ.",
                    ),
                ],
            },
            {
                "title": "Dashboard Giám Sát Thời Gian Thực & Tối Ưu Học Tại Nhà",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Thiết Kế Bảng Điều Khiển Giám Sát Cho Admin & Học Viên",
                        "document",
                        "# Minh Bạch Dữ Liệu Giám Sát\n- **Học viên**: Xem điểm tập trung, chuỗi học tại nhà (`home_streak`), nhật ký AI nhắc nhở và danh sách việc cần làm hôm nay.\n- **Admin**: Theo dõi danh sách cảnh báo 1-2-3, học viên bị khóa, kích hoạt quét giám sát và đánh giá chất lượng.",
                    ),
                    (
                        "Đồng Bộ Đa Nền Tảng Web & Mobile App",
                        "document",
                        "# Trải Nghiệm Liền Mạch Khi Về Nhà\nMọi tiến độ xem tài liệu, bài tập tại nhà (`home_study_tasks`) và ghi chú bài học (`lesson_notes`) đều đồng bộ qua SQL Server dùng chung giữa Web và Android/iOS App.",
                    ),
                ],
                "exercises": [
                    (
                        "Tính năng 'Chế độ học tại nhà' trên EduConnect giúp học viên làm gì khi rời lớp/cơ quan?",
                        "Cài mục tiêu phút mỗi ngày, nhận nhắc giờ học và hoàn thành danh sách nhiệm vụ tự động sinh từ tiến độ đang học",
                        "Chỉ để đổi hình nền",
                        "Chặn mở khóa học mới",
                        "Tắt toàn bộ thông báo",
                        "A",
                        "Hỗ trợ tự học kỷ luật tại nhà với mục tiêu hàng ngày và streak XP.",
                    ),
                    (
                        "Việc đồng bộ Web và Mobile App dùng chung một cơ sở dữ liệu SQL Server mang lại lợi ích gì?",
                        "Học tiếp ngay trên điện thoại phần đang học dở trên máy tính mà không mất tiến độ",
                        "Phải tạo 2 tài khoản khác nhau",
                        "Dữ liệu không liên quan nhau",
                        "Chỉ dùng được khi tắt máy chủ",
                        "A",
                        "Trải nghiệm học tập đa thiết bị liền mạch mọi lúc mọi nơi.",
                    ),
                    (
                        "Bảng điều khiển Giám sát Admin cho phép quản trị viên thực hiện hành động nào nhanh chóng?",
                        "Quét học viên không hoạt động, mở khóa tài khoản và chấm điểm tin cậy/chất lượng",
                        "Chỉnh sửa hệ điều hành điện thoại người dùng",
                        "Đọc mật khẩu thô của học viên",
                        "Xóa SQL Server",
                        "A",
                        "Cung cấp công cụ vận hành hiệu quả để hỗ trợ học viên kịp thời.",
                    ),
                ],
            },
        ],
    },
    {
        "title": "React Native & Expo Xây Dựng App Đa Nền Tảng",
        "slug": "react-native-expo-app-da-nen-tang",
        "description": "Đóng gói và phát triển ứng dụng di động Android (.apk) & iOS chạy độc lập từ React Native + Expo SDK 58, kết nối API Flask và tối ưu UX trên điện thoại.",
        "price": 990000.0,
        "original_price": 1490000.0,
        "category_slug": "phat-trien-ung-dung-mobile",
        "level": "advanced",
        "duration": "12 giờ",
        "instructor_id": 1,
        "total_students": 1340,
        "rating": 4.8,
        "interest_count": 88,
        "is_featured": 1,
        "lessons": [
            {
                "title": "Kiến Trúc React Native, Expo SDK & Safe Area",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "Thành Phần Giao Diện Native: View, Text, Pressable, ScrollView",
                        "document",
                        "# UI Trong React Native\nKhác với Web HTML (`div`, `span`), React Native ánh xạ trực tiếp sang UI gốc Android/iOS (`View`, `Text`, `Pressable`) và dùng `SafeAreaProvider` để tránh tai thỏ/thanh trạng thái.",
                    ),
                    (
                        "Quản Lý Phiên Bản SDK Đồng Nhất",
                        "document",
                        "# Kiểm Tra Tương Thích Gói Expo\nLuôn dùng `npx expo install` và `npx expo install --check` để tránh lệch phiên bản native module (như `expo-font` vs `expo-modules-core`).",
                    ),
                ],
                "exercises": [
                    (
                        "Lệnh nào giúp cài gói thư viện đúng phiên bản tương thích với Expo SDK hiện tại?",
                        "`npx expo install <ten-goi>`",
                        "`pip install <ten-goi>`",
                        "`git add <ten-goi>`",
                        "`python -m <ten-goi>`",
                        "A",
                        "`npx expo install` đối chiếu `bundledNativeModules.json` để tránh xung đột native build.",
                    ),
                    (
                        "Thẻ `<SafeAreaProvider>` / `SafeAreaView` dùng để làm gì trên điện thoại hiện đại?",
                        "Tránh nội dung bị che bởi tai thỏ (Notch), Dynamic Island hoặc thanh điều hướng hệ thống",
                        "Mã hóa cơ sở dữ liệu",
                        "Tăng tốc độ 5G",
                        "Đóng ứng dụng",
                        "A",
                        "Đảm bảo giao diện hiển thị trọn vẹn trong vùng an toàn của màn hình.",
                    ),
                    (
                        "Thành phần nào trong React Native đóng vai trò giống thẻ `<div>` trên Web?",
                        "`<View>`",
                        "`<Text>`",
                        "`<Image>`",
                        "`<Linking>`",
                        "A",
                        "`<View>` là container bố cục cơ bản hỗ trợ Flexbox mặc định.",
                    ),
                ],
            },
            {
                "title": "Điều Hướng Bottom Tabs, Native Stack & Lưu Token",
                "duration_minutes": 25,
                "is_free": 1,
                "materials": [
                    (
                        "React Navigation Tabs & Stack",
                        "document",
                        "# Cấu Trúc Điều Hướng App\nTổ chức `BottomTabs` cho các khu vực chính (Tổng quan, Khóa học, Xếp hạng, Cài đặt) và `NativeStack` để đi sâu vào chi tiết khóa học & màn hình học bài.",
                    ),
                    (
                        "Lưu Phiên Đăng Nhập Bằng AsyncStorage",
                        "document",
                        "# Giữ Đăng Nhập Khi Mở Lại App\nLưu `authToken` và `apiBaseUrl` vào `AsyncStorage` để học viên không phải đăng nhập lại mỗi lần mở ứng dụng.",
                    ),
                ],
                "exercises": [
                    (
                        "Thư viện nào thường dùng để lưu token đăng nhập hoặc cấu hình IP máy chủ cục bộ trên thiết bị?",
                        "`@react-native-async-storage/async-storage`",
                        "`react-native-maps`",
                        "`expo-camera`",
                        "`bootstrap`",
                        "A",
                        "AsyncStorage lưu trữ cặp key-value bền vững trên bộ nhớ ứng dụng.",
                    ),
                    (
                        "Sự kết hợp giữa Bottom Tabs và Native Stack mang lại trải nghiệm gì?",
                        "Chuyển nhanh giữa các mục chính bằng thanh tab dưới đáy và đẩy màn hình chi tiết mượt mà",
                        "Chỉ có duy nhất 1 màn hình",
                        "Không cho quay lại màn hình trước",
                        "Tắt hoàn toàn cảm ứng",
                        "A",
                        "Đây là mô hình điều hướng tiêu chuẩn trên hầu hết ứng dụng di động hiện đại.",
                    ),
                    (
                        "Khi người dùng thoát app và mở lại, `AuthContext` nên làm gì đầu tiên?",
                        "Đọc token từ AsyncStorage và gọi `/api/auth/me` để khôi phục phiên học viên",
                        "Xóa hết dữ liệu tài khoản",
                        "Bắt đăng ký tài khoản mới",
                        "Đổi mật khẩu ngẫu nhiên",
                        "A",
                        "Khôi phục phiên tự động tạo cảm giác liền mạch như app thương mại.",
                    ),
                ],
            },
            {
                "title": "Kết Nối HTTP LAN, Cấu Hình Cleartext & Bảo Mật Mobile",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Cho Phép Kết Nối Server Nội Bộ Trên Android 9+ & iOS",
                        "document",
                        "# Lưu Ý Khi Build App Độc Lập\nAndroid 9+ mặc định chặn HTTP thường (`http://192.168.x.x:5000`). Trong file `app.json`, dùng `expo-build-properties` bật `usesCleartextTraffic: true` cho Android và `NSAllowsArbitraryLoads: true` trong `ios.infoPlist` khi chạy mạng LAN nội bộ.",
                    ),
                    (
                        "Cho Phép Đổi URL Server Linh Hoạt Tại Màn Hình Đăng Nhập",
                        "document",
                        "# Xử Lý Đổi IP Wi-Fi\nKhi IP máy tính đổi (ví dụ `192.168.1.25`), màn hình cấu hình server giúp kiểm tra kết nối `/api/health` ngay trên điện thoại không cần build lại `.apk`.",
                    ),
                ],
                "exercises": [
                    (
                        "Tại sao bản `.apk` độc lập trên Android có thể gọi API `http://192.168.1.25:5000` bị lỗi nếu thiếu `usesCleartextTraffic: true`?",
                        "Vì từ Android 9+, hệ điều hành mặc định chặn lưu lượng HTTP không mã hóa (Cleartext) ở bản build độc lập",
                        "Vì Android không hỗ trợ Wi-Fi",
                        "Vì cổng 5000 bị cấm trên mọi thiết bị",
                        "Vì Python không trả về JSON",
                        "A",
                        "Bật `usesCleartextTraffic: true` (hoặc dùng HTTPS) giải quyết triệt để lỗi chặn mạng LAN trên Android.",
                    ),
                    (
                        "Tính năng cho phép nhập địa chỉ Server API trên màn hình đăng nhập mang lại ích lợi gì?",
                        "Đổi nhanh IP mạng LAN mới hoặc trỏ sang domain production mà không cần build lại app",
                        "Bỏ qua bước kiểm tra mật khẩu",
                        "Tăng giá khóa học",
                        "Tự tắt SQL Server",
                        "A",
                        "Rất tiện khi thử nghiệm ở nhiều mạng Wi-Fi khác nhau.",
                    ),
                    (
                        "Khi dùng môi trường Production chính thức trên Internet, giao thức nào bắt buộc nên chuyển sang thay cho HTTP thường?",
                        "HTTPS (TLS/SSL)",
                        "FTP",
                        "Telnet",
                        "HTTP/0.9",
                        "A",
                        "HTTPS mã hóa toàn bộ Bearer Token và dữ liệu học viên trên đường truyền.",
                    ),
                ],
            },
            {
                "title": "Đóng Gói Build Độc Lập Android (.apk) & iOS (.ipa) Với EAS",
                "duration_minutes": 25,
                "is_free": 0,
                "materials": [
                    (
                        "Cấu Hình `eas.json` Để Xuất File `.apk` Cài Trực Tiếp",
                        "document",
                        "# EAS Build Profile\nThiết lập `preview` với `\"android\": { \"buildType\": \"apk\" }` giúp build trên máy chủ cloud của Expo và tải trực tiếp file `.apk` về điện thoại Android mà không cần cài Android Studio trên máy Windows.",
                    ),
                    (
                        "Sự Khác Biệt Khi Ký App iOS (`.ipa`)",
                        "document",
                        "# Yêu Cầu Của Apple\nĐể cài file `.ipa` độc lập lên iPhone thật (Ad Hoc / TestFlight), Apple yêu cầu tài khoản **Apple Developer Program** (99 USD/năm) để cấp chứng chỉ ký số và hồ sơ thiết bị UDID.",
                    ),
                ],
                "exercises": [
                    (
                        "Trong `eas.json`, cấu hình `\"buildType\": \"apk\"` ở profile `preview` nhằm mục đích gì?",
                        "Xuất ra file `.apk` cài đặt trực tiếp lên điện thoại Android thay vì file `.aab` chỉ dành cho Google Play",
                        "Chạy app bên trong Expo Go",
                        "Xóa toàn bộ ảnh icon",
                        "Chỉ chạy trên Windows",
                        "A",
                        "`.apk` cho phép chia sẻ và cài đặt trực tiếp nhanh chóng để kiểm thử.",
                    ),
                    (
                        "Ưu điểm của EAS Build trên Windows là gì?",
                        "Biên dịch ứng dụng Android và iOS trên cloud mà không cần cài Android SDK hay sở hữu máy Mac tại chỗ",
                        "Không cần kết nối Internet",
                        "Không cần file `app.json`",
                        "Tự tạo backend Python",
                        "A",
                        "EAS Build xử lý toàn bộ quy trình biên dịch Gradle/Xcode từ xa.",
                    ),
                    (
                        "Để cài đặt file `.ipa` độc lập lên iPhone thật qua EAS Build, điều kiện bắt buộc từ Apple là gì?",
                        "Có tài khoản thành viên Apple Developer Program để ký chứng chỉ & UDID thiết bị",
                        "Không cần tài khoản nào cả",
                        "Chỉ cần cài trình duyệt Safari trên Windows",
                        "Chuyển đuôi `.apk` thành `.ipa`",
                        "A",
                        "Apple kiểm soát chặt chữ ký số trên mọi thiết bị iOS thật.",
                    ),
                ],
            },
        ],
    },
]


PREREQUISITES_BY_SLUG = [
    # (course_slug, prerequisite_slug, is_mandatory)
    ("seo-thuc-chien-2024", "lap-trinh-web-zero-hero", 1),
    ("digital-marketing-tong-the", "seo-thuc-chien-2024", 1),
    ("lap-trinh-web-zero-hero", "git-github-tu-duy-lap-trinh", 0),  # khuyến nghị học Git trước
    ("javascript-typescript-thuc-chien", "lap-trinh-web-zero-hero", 1),
    ("javascript-typescript-thuc-chien", "git-github-tu-duy-lap-trinh", 1),
    ("reactjs-xay-dung-ung-dung-web", "javascript-typescript-thuc-chien", 1),
    ("reactjs-xay-dung-ung-dung-web", "thiet-ke-ui-ux", 0),
    ("sql-server-thiet-ke-csdl", "git-github-tu-duy-lap-trinh", 1),
    ("sql-server-thiet-ke-csdl", "python-nen-tang-cho-nguoi-moi", 0),
    ("backend-api-python-flask-jwt", "python-nen-tang-cho-nguoi-moi", 1),
    ("backend-api-python-flask-jwt", "sql-server-thiet-ke-csdl", 1),
    ("ung-dung-ai-prompt-engineering", "python-nen-tang-cho-nguoi-moi", 0),
    ("phan-tich-du-lieu-ai-giam-sat", "python-nen-tang-cho-nguoi-moi", 1),
    ("phan-tich-du-lieu-ai-giam-sat", "sql-server-thiet-ke-csdl", 1),
    ("phan-tich-du-lieu-ai-giam-sat", "ung-dung-ai-prompt-engineering", 1),
    ("react-native-expo-app-da-nen-tang", "reactjs-xay-dung-ung-dung-web", 1),
]


TRAINING_PROGRAMS_SPEC = [
    {
        "title": "Chương Trình Web & UI/UX Thực Chiến",
        "slug": "web-uiux-thuc-chien",
        "description": "Lộ trình từ tư duy Git, HTML/CSS/JS, thiết kế UI/UX đến JavaScript/TypeScript và React.js SPA.",
        "level": "beginner",
        "career_outcome": "Front-end & UI/UX Developer",
        "badge_icon": "💻",
        "steps": [
            ("git-github-tu-duy-lap-trinh", 1, 1),
            ("lap-trinh-web-zero-hero", 2, 1),
            ("thiet-ke-ui-ux", 3, 1),
            ("javascript-typescript-thuc-chien", 4, 1),
            ("reactjs-xay-dung-ung-dung-web", 5, 1),
        ],
    },
    {
        "title": "Chương Trình Digital Marketing & SEO Toàn Diện",
        "slug": "digital-marketing-seo",
        "description": "Lộ trình bài bản từ nền tảng Web, SEO thực chiến đến chiến dịch Digital Marketing tổng thể.",
        "level": "intermediate",
        "career_outcome": "Digital Marketing Specialist",
        "badge_icon": "📈",
        "steps": [
            ("lap-trinh-web-zero-hero", 1, 1),
            ("seo-thuc-chien-2024", 2, 1),
            ("digital-marketing-tong-the", 3, 1),
        ],
    },
    {
        "title": "Chương Trình Kinh Doanh Số & Affiliate",
        "slug": "kinh-doanh-affiliate",
        "description": "Xây dựng kênh nội dung chuyển đổi cao và tạo thu nhập bền vững với Tiếp thị liên kết & Digital Marketing.",
        "level": "beginner",
        "career_outcome": "E-commerce & Affiliate Creator",
        "badge_icon": "🚀",
        "steps": [
            ("tiep-thi-lien-ket-tu-te", 1, 1),
            ("digital-marketing-tong-the", 2, 1),
        ],
    },
    {
        "title": "Chương Trình Tăng Trưởng Đa Kênh (Nâng Cao)",
        "slug": "tang-truong-da-kenh",
        "description": "Kết hợp kỹ thuật Web, SEO, Affiliate và Marketing tổng thể để mở rộng quy mô sản phẩm số.",
        "level": "advanced",
        "career_outcome": "Growth Lead / Product Builder",
        "badge_icon": "🏆",
        "steps": [
            ("lap-trinh-web-zero-hero", 1, 1),
            ("seo-thuc-chien-2024", 2, 1),
            ("tiep-thi-lien-ket-tu-te", 3, 1),
            ("digital-marketing-tong-the", 4, 1),
        ],
    },
    {
        "title": "Chương Trình Backend Python & SQL Server Chuyên Sâu",
        "slug": "backend-python-sql-server",
        "description": "Làm chủ Git, Python, thiết kế cơ sở dữ liệu SQL Server và xây dựng REST API bảo mật JWT.",
        "level": "intermediate",
        "career_outcome": "Python Back-end Engineer",
        "badge_icon": "🗄️",
        "steps": [
            ("git-github-tu-duy-lap-trinh", 1, 1),
            ("python-nen-tang-cho-nguoi-moi", 2, 1),
            ("sql-server-thiet-ke-csdl", 3, 1),
            ("backend-api-python-flask-jwt", 4, 1),
        ],
    },
    {
        "title": "Chương Trình Kỹ Sư AI Giám Sát & App Đa Nền Tảng",
        "slug": "ky-su-ai-mobile-da-nen-tang",
        "description": "Lộ trình đỉnh cao kết hợp Python, Prompt Engineering, hệ thống AI giám sát học tập và đóng gói Mobile App React Native Expo.",
        "level": "advanced",
        "career_outcome": "AI & Full-Stack Mobile Engineer",
        "badge_icon": "🤖",
        "steps": [
            ("python-nen-tang-cho-nguoi-moi", 1, 1),
            ("ung-dung-ai-prompt-engineering", 2, 1),
            ("sql-server-thiet-ke-csdl", 3, 1),
            ("reactjs-xay-dung-ung-dung-web", 4, 1),
            ("react-native-expo-app-da-nen-tang", 5, 1),
            ("phan-tich-du-lieu-ai-giam-sat", 6, 1),
        ],
    },
]


def _ensure_category(conn, name: str, slug: str) -> int:
    row = conn.execute("SELECT id FROM categories WHERE slug=?", (slug,)).fetchone()
    if row:
        return row["id"]
    cur = conn.execute("INSERT INTO categories (name, slug) VALUES (?,?)", (name, slug))
    if cur.lastrowid:
        return cur.lastrowid
    return conn.execute("SELECT id FROM categories WHERE slug=?", (slug,)).fetchone()["id"]


def _ensure_lesson_materials_and_exercises(conn, lesson_id: int, materials: list, exercises: list):
    """Chỉ thêm tài liệu/bài tập nếu bài học chưa có dữ liệu tương ứng (an toàn cho chạy lại nhiều lần)."""
    stats = {"materials_added": 0, "exercises_added": 0}
    mat_count = conn.execute(
        "SELECT COUNT(*) FROM lesson_materials WHERE lesson_id=?", (lesson_id,)
    ).fetchone()[0]
    if mat_count == 0:
        for idx, (title, mtype, content) in enumerate(materials, start=1):
            conn.execute(
                "INSERT INTO lesson_materials (lesson_id, title, content, material_type, order_num) VALUES (?,?,?,?,?)",
                (lesson_id, title, content, mtype, idx),
            )
            stats["materials_added"] += 1

    ex_count = conn.execute(
        "SELECT COUNT(*) FROM lesson_exercises WHERE lesson_id=?", (lesson_id,)
    ).fetchone()[0]
    if ex_count == 0:
        for idx, (q, a, b, c, d, correct, exp) in enumerate(exercises, start=1):
            conn.execute(
                "INSERT INTO lesson_exercises "
                "(lesson_id, question, option_a, option_b, option_c, option_d, correct_answer, explanation, order_num) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (lesson_id, q, a, b, c, d, correct, exp, idx),
            )
            stats["exercises_added"] += 1
    return stats


def _sync_course_lessons(conn, course_id: int, lesson_specs: list) -> dict:
    """Tạo các bài học còn thiếu cho khóa học và điền tài liệu + bài tập."""
    summary = {"lessons_added": 0, "materials_added": 0, "exercises_added": 0}
    existing = {
        r["title"]: r["id"]
        for r in conn.execute("SELECT id, title FROM lessons WHERE course_id=?", (course_id,)).fetchall()
    }
    for order_num, spec in enumerate(lesson_specs, start=1):
        title = spec["title"]
        if title in existing:
            lesson_id = existing[title]
        else:
            cur = conn.execute(
                "INSERT INTO lessons (course_id, title, video_url, duration_minutes, order_num, is_free) "
                "VALUES (?,?,?,?,?,?)",
                (
                    course_id,
                    title,
                    None,
                    int(spec.get("duration_minutes", 20)),
                    order_num,
                    int(spec.get("is_free", 0)),
                ),
            )
            lesson_id = cur.lastrowid
            if not lesson_id:
                lesson_id = conn.execute(
                    "SELECT id FROM lessons WHERE course_id=? AND title=?",
                    (course_id, title),
                ).fetchone()["id"]
            summary["lessons_added"] += 1
        st = _ensure_lesson_materials_and_exercises(
            conn,
            lesson_id,
            spec.get("materials", []),
            spec.get("exercises", []),
        )
        summary["materials_added"] += st["materials_added"]
        summary["exercises_added"] += st["exercises_added"]

    actual_total = conn.execute(
        "SELECT COUNT(*) FROM lessons WHERE course_id=?", (course_id,)
    ).fetchone()[0]
    conn.execute("UPDATE courses SET total_lessons=? WHERE id=?", (actual_total, course_id))
    return summary


def seed_rich_curriculum(conn) -> dict:
    """Nạp toàn bộ khóa học, tài liệu, bài tập, tiên quyết và chương trình đào tạo một cách idempotent."""
    totals = {
        "categories_checked": 0,
        "courses_added": 0,
        "lessons_added": 0,
        "materials_added": 0,
        "exercises_added": 0,
        "prereqs_added": 0,
        "programs_synced": 0,
    }

    # 1. Đảm bảo danh mục
    for name, slug in NEW_CATEGORIES:
        _ensure_category(conn, name, slug)
        totals["categories_checked"] += 1
    cat_map = {
        r["slug"]: r["id"]
        for r in conn.execute("SELECT id, slug FROM categories").fetchall()
    }

    # 2. Bổ sung tài liệu & bài tập cho bài học có sẵn ở khóa 1, 2, 3
    for cid, lesson_map in EXISTING_COURSE_LESSON_CONTENT.items():
        course_exists = conn.execute("SELECT id FROM courses WHERE id=?", (cid,)).fetchone()
        if not course_exists:
            continue
        rows = conn.execute("SELECT id, title FROM lessons WHERE course_id=?", (cid,)).fetchall()
        for row in rows:
            spec = lesson_map.get(row["title"])
            if spec:
                st = _ensure_lesson_materials_and_exercises(
                    conn,
                    row["id"],
                    spec["materials"],
                    spec["exercises"],
                )
                totals["materials_added"] += st["materials_added"]
                totals["exercises_added"] += st["exercises_added"]

    # 3. Bổ sung đầy đủ bài học + tài liệu + bài tập cho khóa 4 & 5
    for cid, specs in ((4, COURSE_4_LESSONS), (5, COURSE_5_LESSONS)):
        if conn.execute("SELECT id FROM courses WHERE id=?", (cid,)).fetchone():
            st = _sync_course_lessons(conn, cid, specs)
            totals["lessons_added"] += st["lessons_added"]
            totals["materials_added"] += st["materials_added"]
            totals["exercises_added"] += st["exercises_added"]

    # 4. Tạo 9 khóa học mới đầy đủ bài học, tài liệu, bài tập
    instructor_fallback = conn.execute("SELECT TOP 1 id FROM users ORDER BY id ASC" if getattr(conn, "backend", "sqlite") == "mssql" else "SELECT id FROM users ORDER BY id ASC LIMIT 1").fetchone()
    default_instructor_id = instructor_fallback["id"] if instructor_fallback else None
    valid_user_ids = {r["id"] for r in conn.execute("SELECT id FROM users").fetchall()}

    for spec in NEW_COURSES:
        existing_c = conn.execute("SELECT id FROM courses WHERE slug=?", (spec["slug"],)).fetchone()
        if existing_c:
            cid = existing_c["id"]
        else:
            inst_id = spec["instructor_id"] if spec["instructor_id"] in valid_user_ids else default_instructor_id
            cat_id = cat_map.get(spec["category_slug"])
            cur = conn.execute(
                "INSERT INTO courses "
                "(title, slug, description, price, original_price, instructor_id, category_id, level, "
                "duration, total_lessons, total_students, rating, is_featured, interest_count, is_locked) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                (
                    spec["title"],
                    spec["slug"],
                    spec["description"],
                    spec["price"],
                    spec["original_price"],
                    inst_id,
                    cat_id,
                    spec["level"],
                    spec["duration"],
                    len(spec["lessons"]),
                    spec["total_students"],
                    spec["rating"],
                    spec["is_featured"],
                    spec["interest_count"],
                ),
            )
            cid = cur.lastrowid
            if not cid:
                cid = conn.execute(
                    "SELECT id FROM courses WHERE slug=?", (spec["slug"],)
                ).fetchone()["id"]
            totals["courses_added"] += 1

        st = _sync_course_lessons(conn, cid, spec["lessons"])
        totals["lessons_added"] += st["lessons_added"]
        totals["materials_added"] += st["materials_added"]
        totals["exercises_added"] += st["exercises_added"]

    # 5. Thiết lập cây môn tiên quyết
    slug_to_id = {
        r["slug"]: r["id"]
        for r in conn.execute("SELECT id, slug FROM courses").fetchall()
    }
    for course_slug, prereq_slug, is_mandatory in PREREQUISITES_BY_SLUG:
        cid = slug_to_id.get(course_slug)
        pid = slug_to_id.get(prereq_slug)
        if not cid or not pid or cid == pid:
            continue
        exists = conn.execute(
            "SELECT id FROM course_prerequisites WHERE course_id=? AND prerequisite_course_id=?",
            (cid, pid),
        ).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO course_prerequisites (course_id, prerequisite_course_id, is_mandatory) VALUES (?,?,?)",
                (cid, pid, is_mandatory),
            )
            totals["prereqs_added"] += 1

    # 6. Đồng bộ 6 Chương trình đào tạo chuẩn
    for prog in TRAINING_PROGRAMS_SPEC:
        row = conn.execute(
            "SELECT id FROM training_programs WHERE slug=?", (prog["slug"],)
        ).fetchone()
        if row:
            prog_id = row["id"]
            conn.execute(
                "UPDATE training_programs SET title=?, description=?, level=?, career_outcome=?, badge_icon=? WHERE id=?",
                (
                    prog["title"],
                    prog["description"],
                    prog["level"],
                    prog["career_outcome"],
                    prog["badge_icon"],
                    prog_id,
                ),
            )
        else:
            cur = conn.execute(
                "INSERT INTO training_programs (title, slug, description, level, career_outcome, badge_icon) "
                "VALUES (?,?,?,?,?,?)",
                (
                    prog["title"],
                    prog["slug"],
                    prog["description"],
                    prog["level"],
                    prog["career_outcome"],
                    prog["badge_icon"],
                ),
            )
            prog_id = cur.lastrowid
            if not prog_id:
                prog_id = conn.execute(
                    "SELECT id FROM training_programs WHERE slug=?", (prog["slug"],)
                ).fetchone()["id"]

        # Cập nhật danh sách môn học theo đúng thứ tự bước của chương trình
        conn.execute("DELETE FROM program_courses WHERE program_id=?", (prog_id,))
        for c_slug, step_order, is_req in prog["steps"]:
            cid = slug_to_id.get(c_slug)
            if cid:
                conn.execute(
                    "INSERT INTO program_courses (program_id, course_id, step_order, is_required) VALUES (?,?,?,?)",
                    (prog_id, cid, step_order, is_req),
                )
        totals["programs_synced"] += 1

    conn.commit()
    return totals
