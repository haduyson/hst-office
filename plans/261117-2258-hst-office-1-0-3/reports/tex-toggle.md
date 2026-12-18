# Chuyển TeX ⇄ công thức (HST Writer), 21/11/2026

Nhánh `feat/tex-toggle-1.0.3` (từ đầu rc/1.0.3 b1b94421), đã push. Commit: 3c95bcfe (tính năng), d8719a81 (test chạy thật),
ddf59596 (tài liệu phím tắt), f737e195 (test Alt+\ trên Windows, xuống dòng), 21506c3c (tách mô-đun cho giới hạn dòng). Worktree `/home/wt/tex-toggle` đã gỡ.
Thư mục tạm: `/data/hst-agents/tex-toggle/` (bản cài rc chép riêng, ảnh, log).

## Làm gì
- Lệnh `org.hst.office.vi:TexToggle`, tên "Chuyển TeX ⇄ công thức", có ở Chèn ▸ Đối tượng (sau "Công thức", trình đơn
  cổ điển). Phím **Alt+\\** như Toggle TeX của MathType.
- Có vùng chọn: mỗi phần tự đảo chiều, mã LaTeX thành công thức và công thức đã có thành LaTeX. Chọn một công thức thì
  công thức đó về LaTeX. Không chọn gì thì chỉ chuyển LaTeX trong cả tài liệu (thân bài, từng ô bảng, khung chữ).
- `$…$`, `\(…\)` thành công thức trong dòng, neo như ký tự, đáy trên đường chân chữ, cỡ chữ của đoạn. `$$…$$`, `\[…\]`
  thành công thức nằm riêng một đoạn, căn giữa (nếu đang ở giữa câu thì tách đoạn).
- Cả lệnh là một lần Hoàn tác; tài liệu dài (≥20 mục) có thanh tiến độ. Cuối lệnh báo số đã chuyển và số không chuyển
  được. Đoạn không chuyển được vẫn giữ nguyên chữ và được tô vàng, không mất.
- Đảo chiều: công thức giữ đoạn LaTeX gốc trong mô tả (văn bản thay thế). Nếu công thức chưa bị sửa, nó về đúng đoạn
  LaTeX đó. Nếu đã sửa hoặc không do lệnh tạo (MathType đã chuyển, mở từ .docx), LaTeX được viết lại từ MathML.
- `$` đơn theo luật Pandoc: "giá 5$ và 7$" vẫn là chữ, `\$` là dấu đô-la.
- Sheets/Slides: không làm. Ô bảng tính và hộp chữ không chứa được công thức trong dòng, nên không rẻ.

## Thiết kế, sạch nguồn
- Bộ chuyển LaTeX → ngôn ngữ công thức (StarMath) và MathML → LaTeX tôi viết mới bằng Python, trong tiện ích HST.
  Không dùng mã MathType, Word, CHITUP, không dịch ngược, không thêm thư viện ngoài.
- Cú pháp StarMath được dò bằng cách chạy thử trên bản cài rc (xuất MathML, đếm ký hiệu mất). Không chép mã LO.
- Không cần bản vá LO: **không có `hst-tex-toggle.patch`**, chuỗi bản vá không đổi. Đã kiểm `apply-patches.sh --check`
  cả chuỗi 536 bản vá trên cây gốc tối thiểu: fuzz 0.
- Móc (sửa tệp có sẵn, đều là mã Python HST):
  - `actions.py` +2: `from . import tex_toggle_action`; `"TexToggle": tex_toggle_action.run,  # Chuyển TeX ⇄ công thức (HST Writer)`.
  - `dispatch.py` sửa 1 dòng: `"AskConvertFormula", "FormulaTemplates", "TexToggle")) | citation_command_names.NAMES`.
  - `formula_open_job.py` 2 dòng: `from . import formula_click, tex_toggle_key` và
    `tex_toggle_key.attach(self.ctx, model.getCurrentController())  # Alt+\ in HST Writer`.
  - `Addons.xcu`: một khối riêng `OfficeMenuBarMerging/org.hst.office.vi.textoggle` (21 dòng, đặt trước `org.hst.office.vi.unsaved`).
  - `docs/SHORTCUTS-MSOFFICE.md` +1 mục `Alt+\`.
- Tệp HST mới (16 mô-đun, 1583 dòng, SPDX AGPL-3.0-only như các mô-đun Công thức Python): `tex_math_spans`,
  `tex_to_starmath`, `tex_latex_reader`, `tex_latex_characters`, `tex_starmath_pieces`, `tex_starmath_symbols`,
  `tex_to_starmath_commands`, `tex_to_starmath_environments`, `mathml_to_tex`, `mathml_tex_symbols`, `tex_toggle_scan`,
  `tex_toggle_formula`, `tex_toggle_writer`, `tex_toggle_action`, `tex_toggle_key`, `tex_toggle_texts`.
- Dòng trong tệp LO: 0.
- **Alt+\\:** bảng phím tắt LO không có mã phím cho `\` (awt::Key chỉ có `[ ] ; ' \` #`…), nên không gán được qua
  Accelerators.xcu. Cách làm: bộ bắt phím (XKeyHandler) trên mỗi cửa sổ Writer, gắn lúc OnViewCreated, bắt ký tự `\`
  khi chỉ giữ Alt. AltGr (Ctrl+Alt) không bị bắt, mọi phím khác chạy như cũ. Nhờ vậy phím tự do, không đụng phím tắt
  nào. Riêng macOS, Option+\ gõ «, nên chỉ có trình đơn.

## Độ phủ (tests/fixtures/tex-toggle/exam-snippets.json: 43 đoạn tự viết, không đề thật, không dữ liệu cá nhân)
| Nhóm | Đoạn mẫu | Kết quả |
|---|---|---|
| phân số `\frac \dfrac \tfrac`, lồng nhau | frac-basic, dfrac-tfrac, frac-nested | đạt |
| căn `\sqrt[n]{}`, chỉ số trên/dưới, phẩy `'` | sqrt-index, scripts | đạt |
| Hy Lạp (cả `\varepsilon \varphi`) | greek, greek-var | đạt |
| `\le \ge \ne \approx \in \notin \subset \cup \cap \infty \pm \cdot \times \Rightarrow \Leftrightarrow` | relations, sets, infinity-pm, cdot-times, implies, iff | đạt |
| ngoặc, nửa khoảng `[-7;3)`, `\left[…\right)`, `\{…\}`, `\left(\right)` | interval-*, brackets-curly, left-right-paren | đạt (ngoặc lẻ vẽ thành ký hiệu đơn) |
| `\overrightarrow \vec \overline \widehat \overset{\frown}` | vector, vec-overline, widehat-angle, overset | đạt (cung → `widearc`) |
| `\lim \sum \int` có cận; `\log \ln \sin \cos \tan` | limit*, sum, integral*, log-ln, trig | đạt (trong dòng: cận bên cạnh; riêng dòng: trên/dưới) |
| `cases`, `\left\{\begin{array}`, hệ "hoặc" `\left[`, `aligned` | cases, system-array, system-or, aligned | đạt |
| ma trận `pmatrix`, `vmatrix` | matrix | đạt |
| `\text{…}` tiếng Việt, `\mathbb{N…R}`, `\circ` (độ), `\%`, `\,` `\quad`, `\dots` | text-vietnamese, mathbb, degree-percent, spaces, dots | đạt |
| thêm: xác suất, trị tuyệt đối, vật lí, hoá `\xrightarrow{t^\circ}` | probability, abs-value, physics, chemistry | đạt |
| phải hỏng (giữ chữ, tô vàng) | lệnh lạ, thiếu `}`, `\left` thiếu `\right`, `tabular`, `\color`, `&` ngoài bảng, `\end` sai, `x^2^3` | 8/8 hỏng đúng |

## Kiểm thử
- Đơn vị (đỏ/xanh, không cần build): `test_tex_to_starmath` (đủ 43 kết quả mong đợi + 8 ca hỏng + từng cấu trúc),
  `test_tex_math_spans`, `test_mathml_to_tex`, tổng 29 test, đạt. Cả bộ 2996 test: chỉ lỗi
  `test_pdf_open.test_the_hold_refuses_termination`, cũng lỗi y hệt trên rc/1.0.3 gốc (chạy riêng thì đạt; tôi không sửa tệp này).
- Chạy thật Linux `tests/runtime/check-tex-toggle.py` (bản cài rc + Python của nhánh, headless, qua
  no-hst-telemetry): **20/20**.
  - 44 công thức đúng chữ, đúng cỡ chữ, đúng đường chân; chữ quanh giữ cỡ trong từng đoạn.
  - Độ là dấu °. Tích phân/tổng trong dòng có cận bên cạnh.
  - Công thức riêng dòng căn giữa, 8 đoạn hỏng tô vàng.
  - Một bước Hoàn tác trả lại đúng văn bản; Làm lại chuyển lại.
  - Chọn một công thức thì về đúng đoạn gốc.
  - .docx: 44 `m:oMath`, không có dấu lỗi ¿. Mở lại: 44 công thức; chọn hết thì về LaTeX, và LaTeX đó chuyển lại được.
- Lỗi đã sửa nhờ test (đỏ trước, xanh sau):
  - phép quan hệ đứng đầu (ô `&= c`) bị StarMath bỏ mất;
  - ô trống của `aligned` mất sau khi lưu/mở .docx (nay ghi `""`);
  - ngắt đoạn sai chỗ với `\[…\]` giữa câu;
  - lệnh Hoàn tác bị bố cục trễ tách làm nhiều bước;
  - `&infin;` trong MathML không đọc được;
  - phần duyệt S0: độ, cận trong dòng, ℕℤℚℝ chật.
- Alt+\\: `tests/runtime/check-tex-toggle-key.py`.
  - Linux Xvfb: xanh 3/3; đỏ (không có móc phím): 2 lỗi.
  - **Windows HST5** (bản Windows rc 19/11 chép vào `D:\hst-test\tex-toggle`, đè Python của nhánh): Alt+\ chuyển 2/2,
    không gõ ra `\`. 2 lần đạt; 1 lần không đưa được cửa sổ lên trước (lỗi của bộ test, lần chạy lại đạt).
- **Word 2021 trên HST4** (COM, chỉ đọc, ẩn, không nhấp): mở `tex-toggle.docx`, 44 OMath, 0 dấu lỗi, 2 trang. PDF của
  Word ở `shots/word-view.pdf`. Đã tắt đúng phiên Word do mình mở, đã gỡ khóa.
- Ảnh trước/sau (S0 đã xem, chủ dự án duyệt 06:55): `shots/cau-21-27-{96,150}dpi.png`, `shots/cau-28-40-{96,150}dpi.png`.
- Build: **không có job**. Chỉ sửa Python, và theo luật gom build từ 06:45 S0 sẽ build theo đợt.

## Chuỗi cần dịch
Không sửa .po hay vi-overrides. Mọi chuỗi đều tiếng Việt cố định, như các lệnh HST khác:
- `tex_toggle_texts.py`: "Chuyển TeX ⇄ công thức" (tiêu đề, Hoàn tác); "Lệnh này dùng trong HST Writer.";
  "Không tìm thấy công thức LaTeX ($…$, $$…$$, \(…\), \[…\]) trong vùng chọn hay tài liệu.";
  "Đã chuyển %d công thức LaTeX thành công thức (Hoàn tác: Ctrl+Z).";
  "%d công thức LaTeX không chuyển được nên vẫn giữ nguyên, được tô vàng để bạn kiểm tra.";
  "Đã chuyển %d công thức về mã LaTeX."; "%d công thức không chuyển được về LaTeX nên vẫn giữ nguyên.".
- Trình đơn (Addons.xcu): "Chuyển TeX ⇄ công thức".

## Nút ribbon (S0 thêm lúc ghép rc, cùng nút "Công thức mới" của tác tử Ctrl+Alt+Q)
Mục cho `data/ribbon/ribbon-v3.json`, nhóm `gdInsertSymbols` (Chèn › Ký hiệu/Công thức) của **Writer**, đặt ngay sau
`org.hst.office.vi:ConvertFormulas`:
`{"k":"org.hst.office.vi:TexToggle","kind":"L","t":"Chuyển TeX ⇄ công thức","tip":"Chuyển mã LaTeX ($…$, $$…$$) trong vùng chọn hoặc cả tài liệu thành công thức, và công thức đang chọn về LaTeX (Alt+\\). Một lần Hoàn tác","clone":"InsertObjectStarMath","new":true,"icon":"cmd/lc_insertobjectstarmath.png"}`
Chỉ thêm cho Writer: khối `gdInsertSymbols` ở dòng 15 của json (ứng dụng `writer`). Không thêm cho Sheets, Slides,
Draw (dòng 103, 188, 268), vì ở đó lệnh chỉ báo "Lệnh này dùng trong HST Writer".

## Giới hạn, việc sau
- Word hiện tên hàm (`cos`, `det`) nghiêng, và `\xrightarrow{t°}` có nhãn dưới mũi tên. Đây là bộ xuất OMML có sẵn,
  áp dụng cho mọi công thức HST, không riêng lệnh này. Nên mở việc riêng.
- Đi qua .docx thì mất căn trái/phải trong cột (`alignl`); LaTeX viết lại thành `\begin{array}{cc}`.
- `\xrightarrow` đi qua .docx rồi về LaTeX thì xấu (`\underset`), nhưng vẫn chuyển lại được.
- Giới hạn 199 dòng (đã sửa theo yêu cầu S0, commit 21506c3c): tên lệnh của `dispatch.py` chuyển sang
  `action_names.py`, hai lệnh nạp khi dùng (Phiên bản trước, Trích dẫn) của `actions.py` chuyển sang
  `action_wrappers.py`; `dispatch.ACTION_COMMANDS` và bảng `actions.COMMANDS` giữ nguyên. `actions.py` 187 dòng,
  `dispatch.py` 191 dòng; `check-authored-lines.py`: 0 lỗi. `test_formula_tools` nay đọc tên lệnh ở `action_names.py`.
  Sau đó: cả bộ test đơn vị chỉ còn lỗi `test_pdf_open` có sẵn từ gốc; `check-tex-toggle.py` 20/20.
- Bản Windows/Linux đóng gói chưa có: chờ đợt build của S0. Ảnh cuối chụp trên gói đó.

Status: DONE_WITH_CONCERNS
Summary: Chuyển TeX ⇄ công thức chạy trong HST Writer (menu Chèn ▸ Đối tượng, Alt+\ trên Linux và Windows), đúng 43/43
đoạn mẫu, một Hoàn tác, đoạn hỏng tô vàng, đảo chiều đúng; .docx mở trong Word 2021 với 44 OMath. Chỉ là Python, không có bản vá LO.
Concerns/Blockers: chưa có gói build (theo luật gom build, đã báo READY FOR BATCH); nút ribbon chờ S0 thêm lúc ghép rc;
tên hàm nghiêng trong Word là việc của bộ xuất OMML.
