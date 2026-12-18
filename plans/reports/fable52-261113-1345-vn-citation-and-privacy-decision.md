# Quyết định cuối: kiểu trích dẫn Việt Nam và mục quyền riêng tư cho tra cứu trực tuyến

Ngày 13/11/2026 · Người quyết định: Fable 5.2 (theo chỉ đạo của chủ dự án: Codex nghiên cứu và đề xuất, Fable chọn) · Checkout đã đọc: `/home/wt-citations-engine` tại `23a00d0` (chỉ đọc, không sửa mã, golden hay nhánh nào).

Đầu vào: [đề xuất Codex](codex-gpt6astra-261113-1345-vn-citation-and-privacy-review.md), [nghiên cứu](researcher-261113-1200-citation-styles-and-formats.md), [báo cáo engine](fullstack-developer-261113-1220-citations-engine.md).

## 0. Kết luận nhanh

1. **Giữ nguyên các quyết định của chủ dự án**: tác giả–năm mặc định chia nhóm ngôn ngữ (tiếng Việt trước, xếp theo tên; nước ngoài xếp theo họ), tên Việt không viết tắt, tra cứu chỉ khi bấm, liên hệ `lienhe@hasontech.vn`. Mặc định tác giả–năm này **có nguồn thật**: hướng dẫn luận án tiến sĩ của ĐH Kinh tế – Luật (mục 13) quy định đúng như vậy, nên không cần gọi là "mẫu tự tổng hợp" như Codex đề nghị.
2. **Đổi mặc định "Việt Nam – đánh số"** sang mỗi số một ngoặc `[1], [3], [7]` và nhãn danh mục `1.`, theo mẫu "Hướng dẫn xếp tài liệu tham khảo" mà Học viện Tài chính chép nguyên văn. Dạng gộp `[1, 3, 7]`, `[7–11]` chuyển thành mẫu có tên.
3. **Sửa chung cho mọi kiểu**: `edition=2` in là "xuất bản lần thứ 2" (không phải "tái bản lần thứ 2"); cùng tác giả cùng năm xếp `2010a, 2010b`; chuỗi năm trong trích dẫn phải trùng chuỗi năm trong danh mục.
4. **Ba mẫu có tên phải sửa trước khi phát hành**: NXB ĐH Cần Thơ, chú thích kiểu Việt Nam (sđd/tlđd), ĐH Kinh tế Quốc dân.
5. **Văn bản PRIVACY ở mục 4 là bản cuối**, kèm năm điều kiện phải kiểm ở lớp giao diện trước khi công bố.

Tôi đã tự kiểm chứng nguồn: tải và đọc toàn văn PDF của NXB ĐHCT, ĐH KTQD (quy chế thạc sĩ 2021), ĐH Kinh tế – Luật (SDH-TS12), Học viện Tài chính 2022, ĐH Bách khoa Hà Nội; OCR bản quét của Tạp chí Luật học; đọc mã `citation_lookup.py`, `citation_lookup_http.py`. Bảng kiểm chứng ở mục 6.

---

## 1. Quy tắc mặc định cuối cùng

Ký hiệu như golden: `*…*` là in nghiêng. Ví dụ dùng dữ liệu của `tests/fixtures/citations/samples.json`.

### 1.1. "Việt Nam – đánh số" (`vn-so`)

**Trích dẫn trong bài**

| Trường hợp | Định dạng | Ví dụ |
|---|---|---|
| Một nguồn | `[n]` | `[3]` |
| Có trang | `[n, tr. x]` | `[3, tr. 15]`, `[12, tr. 437–438]` |
| Nhiều nguồn | mỗi số một ngoặc, tăng dần, không nén dãy | `[1], [3], [7], [12]` |
| Tiền tố, định vị khác | giữ trong ngoặc | `[xem 10, chương 3]` |
| Nhãn định vị | theo ngôn ngữ tài liệu (tài liệu tiếng Việt: `tr.` cho cả nguồn nước ngoài) | `[12, tr. 437–438]` |

Số là vị trí của nguồn trong danh mục (không phải thứ tự trích).

**Danh mục**

- Tiêu đề `TÀI LIỆU THAM KHẢO`; chia nhóm ngôn ngữ theo thứ tự Việt, Anh, Pháp, Đức, Nga, Trung, Nhật; đánh số liên tục qua các nhóm; nhãn `1.` (không phải `[1]`).
- Tiếng Việt xếp theo tên gọi rồi họ đệm, bảng chữ cái tiếng Việt; tên Việt viết đủ, không đảo, không viết tắt. Nước ngoài xếp theo họ, in `Họ V.T.` (ví dụ `Meltzer P.S.`). Cơ quan xếp theo chữ đầu (Bộ… vần B). Sách dịch tiếng Việt nằm trong nhóm tiếng Việt, xếp theo họ tác giả gốc.
- Ghi đủ tất cả tác giả, cách nhau bằng dấu phẩy, không có "và".
- Thuật ngữ trong từng mục theo ngôn ngữ của mục đó (`tr.`/`pp.`, `trong`/`in`, `chủ biên`/`eds.`, `không năm`/`n.d.`).

| Loại | Khuôn | Ví dụ |
|---|---|---|
| Sách | Tác giả (năm), *Nhan đề*, [tập], [dịch bởi …], [xuất bản lần thứ n], Nxb X, Nơi. | `3.` Trần Văn Bình (2010), \*Kinh tế học vĩ mô\*, xuất bản lần thứ 2, Nxb Giáo dục Việt Nam, Hà Nội. |
| Sách dịch | như sách + `(Sách gốc xuất bản năm yyyy)` | Smith A. (1997), \*Của cải của các dân tộc\*, dịch bởi Nguyễn Văn An, Nxb Giáo dục, Hà Nội (Sách gốc xuất bản năm 1776). |
| Chương sách | Tác giả (năm), “Tên chương”, trong *Tên sách*, Chủ biên (chủ biên), Nxb X, Nơi, tr. a–b. | Phan Văn Cường (2018), “Quản trị rủi ro tín dụng”, trong \*Giáo trình ngân hàng thương mại\*, Lê Thị Hoa (chủ biên), Nxb Tài chính, Hà Nội, tr. 25–48. |
| Bài tạp chí | Tác giả (năm), “Tên bài”, *Tạp chí*, tập (số), tr. a–b. | Nguyễn Thị Minh Khai, Hoàng Văn Đào, Vũ Thị Hà (2021), “Ảnh hưởng của biến đổi khí hậu đến năng suất lúa”, \*Tạp chí Khoa học Nông nghiệp\*, 19 (4), tr. 512–520. |
| Kỷ yếu | Tác giả (năm), “Tên bài”, *Tên kỷ yếu*, Đơn vị xuất bản, Nơi, tr. a–b. | Bùi Quang Huy (2020), “Ứng dụng học sâu trong nhận dạng chữ viết tay tiếng Việt”, \*Kỷ yếu Hội thảo Quốc gia về Công nghệ thông tin\*, Trường Đại học Bách khoa, Đà Nẵng, tr. 177–184. |
| Luận văn, luận án | Tác giả (năm), *Nhan đề*, Loại, Cơ sở đào tạo, Nơi. | Đặng Thu Trang (2019), \*Nghiên cứu tác động của tín dụng vi mô đến thu nhập hộ nông dân\*, Luận án Tiến sĩ Kinh tế, Trường Đại học Kinh tế Quốc dân, Hà Nội. |
| Văn bản pháp luật | Cơ quan (năm), *Loại, số, trích yếu*, ban hành ngày d tháng m năm y. | Bộ Giáo dục và Đào tạo (2021), \*Thông tư số 18/2021/TT-BGDĐT ban hành Quy chế tuyển sinh và đào tạo trình độ tiến sĩ\*, ban hành ngày 28 tháng 6 năm 2021. |
| Trang web | Tác giả (năm), *Nhan đề*, Tên trang, truy cập ngày …, từ `<URL>`. | Python Software Foundation (n.d.), \*The Python tutorial\*, Python documentation, accessed January 10, 2024, from `<https://docs.python.org/3/tutorial/>`. |
| Nguồn nước ngoài | cùng khuôn, thuật ngữ tiếng Anh | LeCun Y., Bengio Y., Hinton G. (2015), “Deep learning”, \*Nature\*, 521 (7553), pp. 436–444. |

Ba thay đổi so với hiện tại: nhiều nguồn tách ngoặc; nhãn `1.`; chương sách đặt tên sách trước tên chủ biên. Trường `edition` là số thì in `xuất bản lần thứ n` viết thường sau dấu phẩy; nếu người dùng gõ chữ (ví dụ "Tái bản lần thứ nhất, có sửa chữa") thì in nguyên văn như engine đang làm.

**Thay đổi cấu hình `vn-so.json`**: `multiCite: "separate"`, `compress: false`, `bibLabel: "%s."`; bỏ `case: capfirst` của `edition` trong layout `book`; layout `chapter` đổi nhóm `trong` thành `term in` + `container-title` + `editor (label)` cách nhau bằng dấu phẩy. Mẫu có tên ở mục 3.

### 1.2. "Việt Nam – tác giả–năm" (`vn-tac-gia-nam`)

**Trích dẫn trong bài**

| Trường hợp | Ví dụ |
|---|---|
| Một tác giả Việt (viết đủ họ tên) | `(Đặng Thu Trang, 2019)` |
| Một tác giả nước ngoài (chỉ họ) | `(Krugman, 2009)` |
| Hai tác giả | `(Lê Văn An & Phạm Thị Ân, 2015)`, `(Watson & Crick, 1953)` |
| Từ ba tác giả | `(Nguyễn Thị Minh Khai & cộng sự, 2021)`, `(LeCun & cộng sự, 2015)` |
| Trong câu | `Nguyễn Thị Minh Khai & cộng sự (2021)` |
| Cơ quan | `(Bộ Giáo dục và Đào tạo, 2021)` |
| Có trang | `(Trần Văn Bình, 2010b, tr. 15)` |
| Nhiều nguồn (giữ thứ tự người dùng chọn) | `(Trần Văn Bình, 2010b; Lê Văn An & Phạm Thị Ân, 2015)` |
| Cùng tác giả, cùng năm (gộp, năm tăng dần) | `(Trần Văn Bình, 2010a, 2010b)` |
| Ẩn tác giả | `(2009, tr. 12)` |
| Thiếu năm | nguồn tiếng Việt `(Viện Khoa học B, không năm)`; nguồn tiếng Anh `(Python Software Foundation, n.d.)` |

Quy tắc thiếu năm: **chuỗi năm trong trích dẫn luôn trùng chuỗi năm của mục đó trong danh mục**, để người đọc dò được. Kiểu Việt Nam in thuật ngữ theo ngôn ngữ từng mục, nên nguồn tiếng Anh là `n.d.` ở cả hai nơi.

**Danh mục**

- Chia nhóm ngôn ngữ, tiếng Việt trước, xếp theo tên; nước ngoài xếp theo họ (quyết định của chủ dự án; khớp ĐH Kinh tế – Luật SDH-TS12 mục 13). Không đánh số.
- Tên Việt viết đủ; nước ngoài `Họ, V. T.`; trước tác giả cuối dùng `&`; ghi đủ tác giả.
- Cùng tác giả xếp năm tăng dần; cùng năm thêm `a`, `b` theo thứ tự trong danh mục.
- Tên bài trong nháy đơn `‘…’`; số trang cuối mục không có `tr.`.

| Loại | Ví dụ |
|---|---|
| Sách | Trần Văn Bình (2010b), \*Kinh tế học vĩ mô\*, xuất bản lần thứ 2, Nxb Giáo dục Việt Nam, Hà Nội. |
| Sách dịch | Smith, A. (1997), \*Của cải của các dân tộc\*, dịch bởi Nguyễn Văn An, Nxb Giáo dục, Hà Nội (Sách gốc xuất bản năm 1776). |
| Chương sách | Phan Văn Cường (2018), ‘Quản trị rủi ro tín dụng’, trong \*Giáo trình ngân hàng thương mại\*, Lê Thị Hoa (chủ biên), Nxb Tài chính, Hà Nội, 25–48. |
| Bài tạp chí | Nguyễn Thị Minh Khai, Hoàng Văn Đào & Vũ Thị Hà (2021), ‘Ảnh hưởng của biến đổi khí hậu đến năng suất lúa’, \*Tạp chí Khoa học Nông nghiệp\*, 19 (4), 512–520. |
| Kỷ yếu | Bùi Quang Huy (2020), ‘Ứng dụng học sâu trong nhận dạng chữ viết tay tiếng Việt’, \*Kỷ yếu Hội thảo Quốc gia về Công nghệ thông tin\*, Trường Đại học Bách khoa, Đà Nẵng, 177–184. |
| Luận án | Đặng Thu Trang (2019), \*Nghiên cứu tác động của tín dụng vi mô đến thu nhập hộ nông dân\*, Luận án Tiến sĩ Kinh tế, Trường Đại học Kinh tế Quốc dân, Hà Nội. |
| Văn bản pháp luật | Bộ Giáo dục và Đào tạo (2021), \*Thông tư số 18/2021/TT-BGDĐT ban hành Quy chế tuyển sinh và đào tạo trình độ tiến sĩ\*, ban hành ngày 28 tháng 6 năm 2021. |
| Trang web | World Health Organization (2023), \*Hypertension\*, WHO fact sheets, accessed March 20, 2024, from `<https://www.who.int/news-room/fact-sheets/detail/hypertension>`. |
| Nguồn nước ngoài | Meltzer, P. S., Kallioniemi, A. & Trent, J. M. (2002), ‘Chromosome alterations in human solid tumors’, in \*The genetic basis of human cancer\*, Vogelstein, B. & Kinzler, K. W. (eds.), McGraw-Hill, New York, 93–113. |

Giữ nguyên so với hiện tại: `&`, `& cộng sự` cả trong ngoặc lẫn trong câu (ĐH KTQD 4.2.1 và ví dụ "Romer & cộng sự (2006)"), `tr.` trong trích dẫn, ngày dạng "ngày 28 tháng 6 năm 2021". Thay đổi: thứ tự chương sách, "xuất bản lần thứ", thứ tự `2010a, 2010b`, chuỗi thiếu năm.

**Thay đổi cấu hình và mã**: như `vn-so` cho `edition` và layout `chapter`; sửa `source` trong JSON (mục 3); `citation_cite._year()` lấy ngôn ngữ thuật ngữ như danh mục khi `termLanguage` là `item`; khi gộp năm cùng tác giả (`collapseYears`) thì xếp theo năm rồi hậu tố.

### 1.3. Sửa chung cho thuật ngữ (mọi kiểu)

`citation_terms.py`, bảng tiếng Việt: `"edition": "xuất bản lần thứ %s"`. Lý do: `edition=2` là lần xuất bản thứ hai, còn "tái bản lần thứ 2" theo cách ghi của sách Việt Nam là lần xuất bản thứ ba; ĐH KTQD và ĐH Kinh tế – Luật đều viết "xuất bản lần thứ 2". Chuỗi tiếng Anh `%s ed.` giữ nguyên.

---

## 2. Golden thay đổi

Tất cả tệp nằm trong `tests/fixtures/citations/golden/`. Sinh lại bằng bộ sinh golden sau khi sửa, rồi so với các chuỗi dưới đây.

### 2.1. Thay đổi chung

| Việc | Tệp | Hiện tại → cuối |
|---|---|---|
| Thuật ngữ lần xuất bản | 20 tệp (mọi tệp trừ `apa-7--en.txt`) | `Tái bản lần thứ 2` → `Xuất bản lần thứ 2`; `tái bản lần thứ 2` → `xuất bản lần thứ 2`; tương tự `lần thứ 7`. Giữ hoa/thường theo vị trí, riêng `vn-so*` và `vn-tac-gia-nam*` đổi thành viết thường (dòng dưới). |
| Cùng tác giả cùng năm | `vn-tac-gia-nam.txt`, `vn-tac-gia-nam__et-al.txt`, `vn-tac-gia-nam__mot-danh-muc-theo-ho.txt`, `harvard.txt` | `same-year (Trần Văn Bình, 2010b, 2010a)` → `(Trần Văn Bình, 2010a, 2010b)` |
| | `chicago-tac-gia-nam.txt`, `iso-690-tac-gia-nam.txt` | `(Trần Văn Bình 2010b, 2010a)` → `(Trần Văn Bình 2010a, 2010b)` |
| Năm gốc của bản dịch trong APA | `apa-7.txt`, `apa-7--en.txt`, `apa-7__dao-ten-viet.txt` | `c-vi-translated (Smith, 1997)` → `(Smith, 1776/1997)` |

### 2.2. `vn-so.txt`

| Dòng | Hiện tại | Cuối |
|---|---|---|
| `multi` | `[1, 3, 7, 12]` | `[1], [3], [7], [12]` |
| `range` | `[11, 12, 17, 18]` | `[11], [12], [17], [18]` |
| `same-year` | `[2, 3]` | `[2], [3]` |
| Nhãn 21 mục | `[1]` … `[21]` | `1.` … `21.` |
| Mục 3 | `…, *Kinh tế học vĩ mô*, Tái bản lần thứ 2, Nxb Giáo dục Việt Nam, Hà Nội.` | `…, *Kinh tế học vĩ mô*, xuất bản lần thứ 2, Nxb Giáo dục Việt Nam, Hà Nội.` |
| Mục 5 | `…, “Quản trị rủi ro tín dụng”, trong Lê Thị Hoa (chủ biên), *Giáo trình ngân hàng thương mại*, Nxb Tài chính, Hà Nội, tr. 25–48.` | `…, “Quản trị rủi ro tín dụng”, trong *Giáo trình ngân hàng thương mại*, Lê Thị Hoa (chủ biên), Nxb Tài chính, Hà Nội, tr. 25–48.` |
| Mục 13 | `…, in Vogelstein B., Kinzler K.W. (eds.), *The genetic basis of human cancer*, McGraw-Hill, New York, pp. 93–113.` | `…, in *The genetic basis of human cancer*, Vogelstein B., Kinzler K.W. (eds.), McGraw-Hill, New York, pp. 93–113.` |

Các tệp `vn-so__*`:

- `vn-so__tung-ngoac.txt`: **xóa** (hành vi này thành mặc định).
- `vn-so__gop-ngoac.txt`: **tạo mới** cho mẫu gộp; phần trích dẫn giống `vn-so.txt` hiện tại (`[1, 3, 7, 12]`, `[11, 12, 17, 18]`, `[2, 3]`), danh mục giống `vn-so.txt` cuối.
- `vn-so__khong-nhom.txt`: `multi [1, 3, 7, 9]` → `[1], [3], [7], [9]`; `range` và `same-year [2, 3]` tách ngoặc tương tự; nhãn `1.`; hai mục chương sách và mục có lần xuất bản đổi như trên.
- `vn-so__thu-tu-trich.txt`: trích dẫn không đổi; nhãn `1.`; mục 1 `xuất bản lần thứ 2`; mục 8 và mục 16 đổi thứ tự tên sách và chủ biên (mục 16: `…, in *The genetic basis of human cancer*, Vogelstein B. and Kinzler K.W. (eds.), McGraw-Hill, …`).

### 2.3. `vn-tac-gia-nam.txt` và `vn-tac-gia-nam__et-al.txt`

| Dòng | Hiện tại | Cuối |
|---|---|---|
| `c-en-nodate` | `(Python Software Foundation, không năm)` | `(Python Software Foundation, n.d.)` |
| `same-year` | `(Trần Văn Bình, 2010b, 2010a)` | `(Trần Văn Bình, 2010a, 2010b)` |
| Bình 2010b | `…, *Kinh tế học vĩ mô*, Tái bản lần thứ 2, Nxb …` | `…, *Kinh tế học vĩ mô*, xuất bản lần thứ 2, Nxb …` |
| Cường | `…, ‘Quản trị rủi ro tín dụng’, trong Lê Thị Hoa (chủ biên), *Giáo trình ngân hàng thương mại*, Nxb Tài chính, Hà Nội, 25–48.` | `…, ‘Quản trị rủi ro tín dụng’, trong *Giáo trình ngân hàng thương mại*, Lê Thị Hoa (chủ biên), Nxb Tài chính, Hà Nội, 25–48.` |
| Meltzer | `…, in Vogelstein, B. & Kinzler, K. W. (eds.), *The genetic basis of human cancer*, McGraw-Hill, New York, 93–113.` | `…, in *The genetic basis of human cancer*, Vogelstein, B. & Kinzler, K. W. (eds.), McGraw-Hill, New York, 93–113.` |

### 2.4. `vn-tac-gia-nam__mot-danh-muc-theo-ho.txt` (mẫu ĐH Kinh tế Quốc dân)

Năm dòng của 2.3, cộng thêm:

| Dòng | Hiện tại | Cuối |
|---|---|---|
| `locator` | `(LeCun & cộng sự, 2015, tr. 437–438)` | `(LeCun & cộng sự, 2015, 437–438)` |
| `locator-vi` | `(Trần Văn Bình, 2010b, tr. 15)` | `(Trần Văn Bình, 2010b, 15)` |
| `same-again` | `(Trần Văn Bình, 2010b, tr. 16)` | `(Trần Văn Bình, 2010b, 16)` |
| `suppress` | `(2009, tr. 12)` | `(2009, 12)` |
| Python | `… from <https://docs.python.org/3/tutorial/>.` | `… from [https://docs.python.org/3/tutorial/].` |
| WHO | `… from <https://www.who.int/news-room/fact-sheets/detail/hypertension>.` | `… from [https://www.who.int/news-room/fact-sheets/detail/hypertension].` |
| Nhãn danh mục | không có | `1.` … `21.` (ví dụ mục 4.3.3 của quy chế) |

### 2.5. `apa-7__dao-ten-viet.txt` (mẫu NXB ĐH Cần Thơ)

| Dòng | Hiện tại | Cuối |
|---|---|---|
| `c-vi-translated` | `(Smith, 1997)` | `(Smith, 1776/1997)` |
| `c-en-lecun` | `(LeCun và ctv., 2015)` | `(LeCun et al., 2015)` |
| `c-en-vaswani` | `(Vaswani và ctv., 2017)` | `(Vaswani et al., 2017)` |
| `c-en-murray` | `(Murray và ctv., 2013)` | `(Murray et al., 2013)` |
| `c-en-meltzer` | `(Meltzer và ctv., 2002)` | `(Meltzer et al., 2002)` |
| `c-en-nodate` | `(Python Software Foundation, không năm)` | `(Python Software Foundation, n.d.)` |
| `multi` | `(An & Ân, 2015; Bình, 2010b; Khai và ctv., 2021; LeCun và ctv., 2015)` | `(Bình, 2010b; An & Ân, 2015; LeCun et al., 2015; Khai và ctv., 2021)` |
| `range` | `(Krugman, 2009; LeCun và ctv., 2015; Vaswani và ctv., 2017; Watson & Crick, 1953)` | `(Watson & Crick, 1953; Krugman, 2009; LeCun et al., 2015; Vaswani et al., 2017)` |
| `locator` | `(LeCun và ctv., 2015, tr. 437–438)` | `(LeCun et al., 2015, tr. 437–438)` |
| Bình 2010b | `*Kinh tế học vĩ mô* (tái bản lần thứ 2). Giáo dục Việt Nam.` | `*Kinh tế học vĩ mô* (xuất bản lần thứ 2). Giáo dục Việt Nam.` |
| Cường | `Trong Hoa, L. T. (chủ biên), *Giáo trình ngân hàng thương mại* (tr. 25–48). Tài chính.` | `Trong L. T. Hoa (Chủ biên), *Giáo trình ngân hàng thương mại* (trang 25–48). Tài chính.` |
| Huy | `Trong *Kỷ yếu …* (tr. 177–184). Trường Đại học Bách khoa.` | `Trong *Kỷ yếu …* (trang 177–184). Trường Đại học Bách khoa.` |
| Meltzer | `Trong B. Vogelstein & K. W. Kinzler (chủ biên), *The genetic basis of human cancer* (tr. 93–113). McGraw-Hill.` | `In B. Vogelstein & K. W. Kinzler (Eds.), *The genetic basis of human cancer* (pp. 93–113). McGraw-Hill.` |
| Murray | `*Medical microbiology* (tái bản lần thứ 7). Elsevier.` | `*Medical microbiology* (7th ed.). Elsevier.` |
| Python | `Python Software Foundation. (không năm). … Truy cập ngày 10 tháng 01 năm 2024, từ https://docs.python.org/3/tutorial/` | `Python Software Foundation. (n.d.). *The Python tutorial*. Python documentation. Retrieved January 10, 2024, from https://docs.python.org/3/tutorial/` |
| Shannon | `*A symbolic analysis of relay and switching circuits* [Master's thesis, Massachusetts Institute of Technology].` | `*A symbolic analysis of relay and switching circuits* (Master's thesis). Massachusetts Institute of Technology.` |
| Smith | `(An, N. V., dịch)` | `(N. V. An, dịch)` |
| Trang | `*Nghiên cứu …* [Luận án Tiến sĩ Kinh tế, Trường Đại học Kinh tế Quốc dân].` | `*Nghiên cứu …* (Luận án Tiến sĩ Kinh tế). Trường Đại học Kinh tế Quốc dân.` |
| Vaswani | `Trong *Advances in Neural Information Processing Systems 30* (tr. 5998–6008). Curran Associates.` | `In *Advances in Neural Information Processing Systems 30* (pp. 5998–6008). Curran Associates.` |
| WHO | `World Health Organization. (2023, ngày 16 tháng 3). *Hypertension*. …` | `World Health Organization. (2023). *Hypertension*. WHO fact sheets. https://www.who.int/news-room/fact-sheets/detail/hypertension` |

Cách làm: mẫu này đặt thuật ngữ của danh mục và "et al." theo ngôn ngữ từng mục; nhãn trang trong trích dẫn vẫn theo ngôn ngữ tài liệu; nhiều nguồn trong một ngoặc xếp theo năm rồi theo tên; tên chủ biên và người dịch in chữ viết tắt trước; layout riêng cho luận văn và trang web (chỉ năm).

### 2.6. `chicago-chu-thich__chu-thich-viet-nam.txt`

Quy tắc (Tạp chí Luật học, mục 2.6): từ lần dẫn thứ hai ghi `tên tác giả, sđd` nếu là sách, `tlđd` cho mọi loại khác, rồi trang; tác giả có từ hai tác phẩm được dẫn trong bài thì thêm tên tác phẩm trước `sđd`/`tlđd`. Áp dụng cho cả nguồn nước ngoài. Viết thường, chỉ viết hoa khi đứng đầu chú thích. Không có dạng "ngay chú thích trước".

| Dòng | Hiện tại | Cuối |
|---|---|---|
| `multi` | `Trần Văn Bình, Sđd; Lê Văn An và Phạm Thị Ân, Sđd; Nguyễn Thị Minh Khai và cộng sự, Sđd; LeCun và cộng sự, “Deep Learning.”` | `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd; Lê Văn An và Phạm Thị Ân, sđd; Nguyễn Thị Minh Khai và cộng sự, tlđd; LeCun và cộng sự, tlđd.` |
| `range` | `Watson và Crick, “Molecular Structure of Nucleic Acids”; LeCun và cộng sự, “Deep Learning”; Vaswani và cộng sự, “Attention Is All You Need”; Krugman, *The Return of Depression Economics and the Crisis of 2008*.` | `Watson và Crick, tlđd; LeCun và cộng sự, tlđd; Vaswani và cộng sự, tlđd; Krugman, sđd.` |
| `locator` | `LeCun và cộng sự, “Deep Learning,” tr. 437–438.` | `LeCun và cộng sự, tlđd, tr. 437–438.` |
| `locator-vi` | `Trần Văn Bình, Sđd, tr. 15.` | `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd, tr. 15.` |
| `same-again` | `Tlđd, tr. 16.` | `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd, tr. 16.` |
| `narrative` | `Nguyễn Thị Minh Khai và cộng sự, Sđd.` | `Nguyễn Thị Minh Khai và cộng sự, tlđd.` |
| `same-year` | `Trần Văn Bình, Sđd; Trần Văn Bình, Sđd.` | `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd; Trần Văn Bình, *Kinh tế học vi mô*, sđd.` |
| `suppress` | `Krugman, *The Return of Depression Economics and the Crisis of 2008*, tr. 12.` | `*The Return of Depression Economics and the Crisis of 2008*, sđd, tr. 12.` |
| `prefixed` | `xem Đặng Thu Trang, Sđd, chương 3.` | `xem Đặng Thu Trang, tlđd, chương 3.` |

Bảng thuật ngữ: bỏ nghĩa "ibid" của `Tlđd`; `sđd` chỉ cho `book` và các loại quy về `book`.

### 2.7. Không đổi ngoài mục 2.1

`ieee.txt`, `ieee__ten-viet-bo-dau.txt`, `vancouver.txt`, `ama-11.txt`, `mla-9.txt`, `chicago-chu-thich.txt`, `iso-690-so.txt`, `harvard.txt`, `chicago-tac-gia-nam.txt`, `iso-690-tac-gia-nam.txt`, `apa-7.txt`, `apa-7--en.txt` chỉ đổi theo bảng 2.1.

### 2.8. Mẫu dữ liệu cần thêm vào `samples.json`

Một nguồn tiếng Việt không năm; một luật hoặc nghị định; một bài tạp chí được dẫn lại hai lần (liền nhau và cách quãng) để kiểm `tlđd`; một cụm trong câu có hai tác giả.

---

## 3. Mẫu theo trường: giữ, sửa, thêm

Tên hiển thị phải nêu đúng đơn vị và văn bản; không ghi tên trường khi nguồn chỉ là của một nhà xuất bản, tạp chí hay chương trình. Mỗi mẫu thêm trường `source` gồm đơn vị, tên văn bản, năm, mục và URL.

| Mẫu | Quyết định | Tên hiển thị cuối | Nguồn (đã kiểm) |
|---|---|---|---|
| `vn-so` (mặc định) | Sửa như 1.1 | Việt Nam – đánh số [1] | Học viện Tài chính 2022, mục 5 và Phụ lục 07 ([PDF](https://saudaihoc.hvtc.edu.vn/Upload/VanBan/19062026025950H%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn%20tr%C3%ACnh%20b%C3%A0y%20lu%E1%BA%ADn%20v%C4%83n,%20%C4%91%E1%BB%81%20%C3%A1n,%20lu%E1%BA%ADn%20%C3%A1n%202022.pdf)); mẫu luận án ĐH Công nghệ – ĐHQGHN (nghiên cứu viên đã đọc) |
| `vn-so@tung-ngoac` | **Bỏ** (thành mặc định) | — | — |
| `vn-so@gop-ngoac` | **Thêm**: `multiCite: combined`, `compress: true` | Gộp số trong một ngoặc: [5, 21, 49], [7–11] (ĐHQGHN – Trường ĐH Công nghệ) | Mẫu luận án tiến sĩ ĐH Công nghệ (báo cáo nghiên cứu mục 1.2) |
| `vn-so@thu-tu-trich` | Giữ hành vi, sửa tên | Đánh số theo thứ tự trích, không chia nhóm (ĐH Hồng Đức, hướng dẫn trích dẫn sau đại học 2022) | Hướng dẫn 2022 nghiên cứu viên đã đọc. Chương trình tiến sĩ Khoa học cây trồng của cùng trường quy định khác, nên tên phải nêu đúng văn bản. |
| `vn-so@khong-nhom` | Giữ | Một danh mục ABC, không chia nhóm ngôn ngữ | Biến thể chức năng, không gắn tên trường |
| `vn-tac-gia-nam` (mặc định) | Sửa như 1.2; `source` ghi thêm SDH-TS12 mục 13 | Việt Nam – tác giả–năm (Nguyễn Văn An, 2010) | ĐH Kinh tế – Luật SDH-TS12 ([PDF](https://psdh.uel.edu.vn/Resources/Docs/SubDomain/psdh/Daotao/TienSi/Bieu%20mau/SDH-TS12%20THAM%20KHAO%20HUONG%20DAN%20TRINH%20BAY%20LUAN%20AN%20TOM%20TAT%20LUAN%20AN%20TS%20%28edited%29.pdf)); ĐH KTQD cho khuôn từng loại tài liệu |
| `vn-tac-gia-nam@mot-danh-muc-theo-ho` | Sửa: thêm `locatorLabel: false`, URL trong `[ ]`, nhãn `1.`, thuật ngữ thiếu năm tiếng Việt `không năm xuất bản`; **bỏ "ĐH Kinh tế – Luật" khỏi tên** | Một danh mục, xếp theo họ (ĐH Kinh tế Quốc dân, quy chế thạc sĩ 2021) | Quy chế thạc sĩ ĐH KTQD 2021, phụ lục mục 4.2–4.3.3 ([PDF](https://sdh.neu.edu.vn/storage/files/Tin%20bai/QuycheThs_TT23_2021_FINAL_SCAN.pdf), trang 74–80) |
| `vn-tac-gia-nam@et-al` | Giữ | Tác giả nước ngoài: “et al.” thay cho “& cộng sự” | Biến thể chức năng |
| `apa-7@dao-ten-viet` | Sửa như 2.5 | NXB Đại học Cần Thơ (QĐ 06/QĐ.NXB, 2023): Hoàng, N. T.; (Hoàng, 2016); “và ctv.” | [PDF](https://ph.ctu.edu.vn/wp-content/uploads/2024/06/Quy-dinh-trinh-bay-trich-dan-va-TLTK_NXB-DHCT.pdf), mục 2–4 |
| `ieee@ten-viet-bo-dau` | Giữ hành vi, sửa tên | Tên Việt viết tắt, bỏ dấu: P. Huynh (ĐH KHTN – ĐHQG TP.HCM, đồ án thạc sĩ) | Tệp DOC nghiên cứu viên đã đọc; Codex không mở lại được |
| `chicago-chu-thich@chu-thich-viet-nam` | Sửa như 2.6 | Chú thích kiểu Việt Nam: sđd, tlđd, tr. (theo Tạp chí Luật học) | [PDF quét](https://tapchi.hlu.edu.vn/Images/Post/files/Ho%E1%BA%A1t%20%C4%91%E1%BB%99ng%20%C4%91%C6%A1n%20v%E1%BB%8B/Yeu%20cau%20doi%20voi%20bai%20dang%20Tap%20chi%20Luat%20hoc.pdf), mục 2.6 |
| ĐH Bách khoa Hà Nội | **Không thêm mẫu**; ghi trong trợ giúp: "ĐH Bách khoa Hà Nội: chọn IEEE" | — | Quy định hình thức luận văn, mục 1.4: theo thứ tự xuất hiện, kiểu IEEE ([PDF](https://library.hust.edu.vn/sites/default/files/QUY%20%C4%90%E1%BB%8ANH%20H%C3%8CNH%20TH%E1%BB%A8C%20LU%E1%BA%ACN%20V%C4%82N%20V%C3%80%20M%E1%BA%AAU%20T%C3%93M%20T%E1%BA%AET.pdf)) |
| Tạp chí Nghiên cứu Y học | **Không thêm mẫu**; trợ giúp ghi "chọn AMA 11" | — | AMA gốc đã in tên Việt đầy đủ, đủ dùng |

Thứ tự làm: (1) thuật ngữ lần xuất bản, thứ tự `a, b`, chuỗi thiếu năm; (2) hai mặc định Việt Nam; (3) chú thích Việt Nam và NXB ĐHCT; (4) mẫu ĐH KTQD; (5) tên và `source`.

---

## 4. Văn bản cuối cho `docs/PRIVACY.md`

### 4.1. Sửa đoạn đầu (thay đúng hai chỗ, giữ phần còn lại)

- `**HST Office không gửi dữ liệu cá nhân nào đi.**` → `**HST Office không tự gửi dữ liệu cá nhân nào đi.**`
- Cuối đoạn: `báo cáo lỗi chỉ được gửi khi bạn tự chọn gửi.` → `báo cáo lỗi và tra cứu tài liệu tham khảo trực tuyến (từ bản 1.0.2) chỉ gửi khi bạn tự bấm, và chỉ gửi nội dung bạn đã nhập.`

### 4.2. Mục mới (chèn sau mục "Báo cáo lỗi chỉ gửi khi bạn bấm Gửi")

```markdown
- **Tra cứu tài liệu tham khảo trực tuyến chỉ khi bạn bấm (từ bản 1.0.2).** Trong hộp thoại thêm nguồn trích dẫn của HST Writer, nút **Tra cứu** tìm thông tin thư mục theo mã DOI, PMID, arXiv hoặc ISBN bạn gõ; nút **Tìm theo dòng đã dán** tìm theo một dòng tài liệu tham khảo bạn dán vào. Gõ, dán, mở tài liệu, chèn trích dẫn hay cập nhật danh mục đều không gửi gì; quản lý nguồn, định dạng và đánh số trích dẫn chạy offline. Không muốn dùng dịch vụ bên ngoài thì nhập tay.
  - **Gửi gì, tới đâu:** một yêu cầu HTTPS `GET` cho mỗi lần bấm. Mã DOI tới `doi.org` (dịch vụ này chuyển tiếp tới Crossref `api.crossref.org`, `data.crossref.org` hoặc DataCite `api.datacite.org`, `data.datacite.org`; không có kết quả thì HST Office hỏi thẳng Crossref); mã PMID tới NCBI `eutils.ncbi.nlm.nih.gov`; mã arXiv tới `export.arxiv.org`; ISBN tới Open Library `openlibrary.org`. Với **Tìm theo dòng đã dán**, dòng chữ đó (gộp khoảng trắng, tối đa 500 ký tự đầu) được gửi tới Crossref `api.crossref.org`. HST Office không lọc nội dung dòng này: tên tác giả, nhan đề và mọi thứ khác có trong dòng đều được gửi, nên hãy xem lại trước khi bấm nếu dòng có thông tin bạn không muốn chia sẻ. Chuyển hướng tới máy chủ ngoài danh sách trên bị từ chối.
  - **Thông tin kèm theo:** User-Agent `HSTOffice/<phiên bản> (mailto:lienhe@hasontech.vn)` trong mọi yêu cầu; thêm tham số `mailto` với Crossref, `tool=HSTOffice` và `email` với NCBI. Đây là địa chỉ liên hệ của HASON TECH để các dịch vụ báo cho nhà phát triển khi có sự cố; HST Office không lấy địa chỉ thư, tên hay tài khoản của bạn. Không gửi nội dung hay tên tài liệu đang mở, thư viện tài liệu tham khảo, cookie hay mã máy.
  - **Bên nhận:** đây là các dịch vụ do tổ chức ở nước ngoài vận hành, không thuộc HASON TECH. Như mọi trang web, họ thấy nội dung yêu cầu, địa chỉ IP và thời điểm, và xử lý theo chính sách riêng của mình; HASON TECH không nhận được và không xóa được dữ liệu đó.
  - **Nhận gì, lưu ở đâu:** HST Office chỉ giữ thông tin thư mục (tác giả, nhan đề, năm, tạp chí, trang, DOI…); phần tóm tắt nếu có trong câu trả lời bị bỏ đi. Bạn xem và sửa trước khi lưu. Mục đã lưu nằm trong `hst-citations/library.json` của hồ sơ người dùng; nguồn đã chèn nằm trong chính tài liệu và đi theo tệp khi bạn chia sẻ tệp. HST Office không lưu lịch sử tra cứu.
  - **Giới hạn và lỗi:** mỗi lượt gọi dịch vụ tối đa 20 giây, không cookie. Bấm quá nhanh thì HST Office yêu cầu chờ (arXiv 3 giây, Open Library 1 giây). Mất mạng hoặc không tìm thấy thì báo, bạn vẫn nhập tay được. Sách xuất bản ở Việt Nam (ISBN 978-604) thường không có trong Open Library.
  - **Tắt hẳn:** quản trị viên có thể tắt tra cứu trực tuyến cho cả máy bằng khóa cấu hình `<khóa>`; khi đó cả hai nút không gửi yêu cầu nào và hộp thoại báo tra cứu đã bị tắt.
  - **Liên hệ:** câu hỏi về dữ liệu trong tính năng này gửi tới lienhe@hasontech.vn.
```

### 4.3. Dòng nhắc cạnh nút **Tìm theo dòng đã dán** (theo ngôn ngữ giao diện)

- Tiếng Việt: `Dòng này (tối đa 500 ký tự) sẽ được gửi tới Crossref (api.crossref.org) để tìm thông tin thư mục.`
- Tiếng Anh: `This line (up to 500 characters) will be sent to Crossref (api.crossref.org) to find its bibliographic record.`

Cạnh nút **Tra cứu**: `Mã bạn gõ sẽ được gửi tới dịch vụ tra cứu tương ứng (doi.org, Crossref, NCBI, arXiv, Open Library).` / `The identifier you type will be sent to the matching lookup service (doi.org, Crossref, NCBI, arXiv, Open Library).`

### 4.4. Điều kiện phải kiểm ở lớp giao diện trước khi công bố

Nhánh engine chưa có điểm gọi nào từ giao diện (tôi đã tìm trong `extensions/`: chỉ các tệp `citation_lookup*.py` tự tham chiếu). Văn bản 4.2 mô tả hành vi đích; phase 05 phải chứng minh từng điểm bằng kiểm thử, điểm nào không đạt thì sửa mã chứ không sửa lời.

| # | Câu trong 4.2 | Phải đúng |
|---|---|---|
| 1 | "Gõ, dán, mở tài liệu… đều không gửi gì" | Chỉ hai nút gọi `lookup`/`lookup_reference`; không gọi khi gõ, dán, mất tiêu điểm hay mở hộp thoại |
| 2 | "Bạn xem và sửa trước khi lưu" | Kết quả tra cứu vào ô nhập, chưa ghi thư viện trước khi người dùng xác nhận |
| 3 | "Tắt hẳn" | Có khóa cấu hình thật, điền vào `<khóa>`; khóa tắt chặn cả hai đường gọi (engine đã chặn ở `_fetch`) |
| 4 | "nguồn đã chèn nằm trong chính tài liệu" | Writer lưu nguồn vào tệp như phase 04 thiết kế |
| 5 | Dòng nhắc 4.3 | Hiện đúng theo ngôn ngữ giao diện, cạnh nút |

Nếu phase 05 truyền cài đặt proxy của kiểm tra cập nhật vào `LookupConfig.proxy`, thêm vào "Giới hạn và lỗi": `cùng cài đặt proxy với kiểm tra cập nhật`. Hiện chưa có nơi nào truyền, nên câu này chưa được đưa vào.

Kèm theo: sửa dòng "Không có: mạng" của `docs/EXTENSION_CONTRACT.md` như báo cáo engine đã nêu.

---

## 5. Những điểm bác hoặc chỉnh so với đề xuất Codex

| Đề xuất Codex | Quyết định | Lý do |
|---|---|---|
| Gọi mặc định tác giả–năm là "mẫu tổng hợp của HST", không có nguyên mẫu (M16, §5.2) | Bác | SDH-TS12 của ĐH Kinh tế – Luật, mục 13, quy định đúng: xếp riêng theo ngôn ngữ, tiếng Việt trước, người Việt theo tên, nước ngoài theo họ. Tôi đã đọc toàn văn. |
| Tách mẫu riêng cho ĐH Kinh tế – Luật với `//` trước chủ biên, "do … dịch" (M12, M15) | Bác trong 1.0.2 | Văn bản tự mâu thuẫn: mục 13 nói xếp theo ngôn ngữ và tên, mục 2.5 nói "theo thứ tự được trích dẫn", ví dụ ghi "at al." và ba tác giả lúc "&" lúc "và". `//` chỉ xuất hiện trong một ô ví dụ. Người dùng trường này dùng mặc định và tắt nhãn `tr.` nếu cần. |
| Trong câu dùng "Nguyễn Văn A và Lê Văn B (2020)", ba tác giả dùng "và cộng sự" cho mặc định (§5.2) | Bác | ĐH KTQD 4.2.1 và ví dụ của cả hai trường dùng `&` và `& cộng sự` cả trong câu. Engine hiện tại đúng. |
| "Chưa có bằng chứng một dạng thiếu năm" (§3.2, M22 để ngỏ) | Chỉnh | ĐH KTQD 4.3.2.4c ghi `(không năm xuất bản)`. Quyết định: mặc định giữ `không năm`; mẫu ĐH KTQD dùng `không năm xuất bản`; chuỗi trong trích dẫn trùng danh mục. |
| Chuẩn hóa tên nước ngoài của `vn-so` thành `Family, I. I.` (§5.1) | Bác | Mẫu truyền thống in `Anderson J.R`, `Goedkoop J.B.`; dạng hiện tại có nguồn. |
| Thay cả đoạn mở đầu PRIVACY bằng đoạn mới (§8.1) | Bác, sửa tối thiểu (4.1) | Đoạn Codex bỏ mất các cam kết cụ thể đang đúng (không theo dõi cách dùng, không quảng cáo). Chỉ cần thêm chữ "tự" và nêu tra cứu. |
| Văn bản PRIVACY dài tám đoạn, có câu về "quyền theo pháp luật áp dụng" (§8.2) | Rút gọn (4.2) | Giữ mọi dữ kiện đúng của Codex (thư liên hệ trong User-Agent tới mọi máy chủ, cắt 500 ký tự, tóm tắt bị bỏ, không tự giãn cách). Bỏ diễn giải pháp lý: PRIVACY.md hiện không viện dẫn luật, và HASON TECH không nhận dữ liệu tra cứu. |
| Không ghi "từ bản 1.0.2" (§8.2) | Bác | Chủ dự án đã chốt toàn bộ phạm vi vào 1.0.2 (13/11/2026 12:20). |
| Không công bố đoạn quản trị cho tới khi có khóa (§8.4) | Chỉnh | Giữ đoạn trong văn bản cuối với chỗ điền `<khóa>` và điều kiện 3; không hứa "nút bị làm mờ", chỉ hứa không gửi và có thông báo. |
| Lưu bằng chứng đồng ý, phân tích Luật 91/2025 và Nghị định 356/2025 (§7.3) | Ghi nhận, không đưa vào sản phẩm | Dữ kiện đúng (Nghị định 13/2023 đã được thay từ 01/01/2026). Nhưng tính năng không gửi gì về HASON TECH; không thêm hộp thoại đồng ý hay nhật ký. Dòng nhắc cạnh nút là đủ. |
| Chương sách NXB ĐHCT: `(Chủ biên).` có dấu chấm (M06) | Chỉnh thành dấu phẩy | Khuôn mục 4.4 của chính văn bản và ví dụ tiếng Anh dùng dấu phẩy; dấu chấm chỉ có trong một ví dụ. |
| Thêm người dịch cho Vancouver, AMA, Harvard, ISO 690 (M21) | Hoãn sau 1.0.2 | Codex tự ghi là chưa đối chiếu sổ tay. Không thuộc hai mặc định Việt Nam; mở việc riêng, mỗi kiểu đối chiếu bản gốc. |
| Đổi mẫu Hồng Đức theo chương trình Khoa học cây trồng (M17) | Bác | Mẫu hiện có dựa trên hướng dẫn trích dẫn sau đại học 2022; chỉ sửa tên cho đúng văn bản. |
| Mẫu riêng cho ĐH Bách khoa Hà Nội, Tạp chí Nghiên cứu Y học, chuyên san ĐHQGHN (§6) | Bác trong 1.0.2 | Hai nơi đầu chỉ là IEEE và AMA nguyên bản; ghi trong trợ giúp. Chuyên san ĐHQGHN cần layout riêng, chưa có yêu cầu. |
| Hỗ trợ định vị điều/khoản/điểm (§4.3) | Hoãn | Đúng là `LOCATOR_LABELS` chưa có; hiện người dùng gõ định vị tự do (`[4, Điều 5 khoản 2]`). Giao diện không được đưa lựa chọn "Điều" cho tới khi engine có nhãn này. |

Chấp nhận nguyên: M01 (lần xuất bản), M02 (thứ tự `a, b`), M03 (năm gốc APA), M04, M05, M07, M08, M09 (NXB ĐHCT), M10 (nhãn `1.`, nay là mặc định), M11, M13, M14 (ĐH KTQD), M18, M19, M20 (sđd/tlđd), và các mục "không nên sửa" ở §4.2 của Codex (Shannon 1940, ngày Thông tư 18/2021, tên Việt đầy đủ).

---

## 6. Kiểm chứng đã làm

| Khẳng định | Cách kiểm | Kết quả |
|---|---|---|
| NXB ĐHCT: "et al." cho tiếng Anh, nhiều nguồn xếp theo năm, `(Luận án tiến sĩ). Trường`, `Trong … (Chủ biên)`, `trang`, `In … (Eds.) … (pp.)`, web chỉ năm | Đọc toàn văn PDF (4 trang) | Đúng; riêng dấu sau `(Chủ biên)` xem mục 5 |
| ĐH KTQD: `trong *Sách*, Chủ biên (chủ biên)`, trang không nhãn `Bryman (2010, 67)`, URL trong `[ ]`, "xuất bản lần thứ 2", một danh mục xếp theo họ | Đọc PDF quy chế thạc sĩ 2021, trang 74–80 | Đúng; thêm hai điểm Codex bỏ sót: `(không năm xuất bản)` và danh mục đánh số `1.` |
| ĐH Kinh tế – Luật: `//`, "do … dịch", `<URL>`, trang không nhãn | Đọc PDF SDH-TS12 | Đúng; thêm mục 13 (xếp theo ngôn ngữ và tên) mà Codex không nêu |
| Học viện Tài chính: `[18, tr. 45]`, `[19], [25], [41]`, danh mục `1.` | Đọc PDF 2022 | Đúng |
| ĐH Bách khoa Hà Nội: theo thứ tự xuất hiện, IEEE | Đọc PDF mục 1.4 | Đúng |
| Tạp chí Luật học: `sđd` cho sách, `tlđd` cho loại khác, thêm tên tài liệu khi tác giả có nhiều tài liệu | OCR bản quét, mục 2.6 | Đúng |
| Nghị định 356/2025/NĐ-CP thay Nghị định 13/2023 từ 01/01/2026 | Tìm kiếm; nguồn thứ cấp ([PwC](https://www.pwc.com/vn/vn/publications/2026/20260128-new-rules-personal-data-protection.pdf), [Thư viện Pháp luật](https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx)) | Khớp; chưa mở được bản Công báo |
| APA: `(Smith, 1776/1997)` cho bản dịch tái xuất bản | Trang APA trả về rỗng khi tải | Chưa kiểm được trực tuyến; chấp nhận vì là quy tắc APA 7 quen thuộc (dạng `(Piaget, 1966/1969)`). Kỹ sư đối chiếu sổ tay khi sửa. |
| Thư liên hệ nằm trong User-Agent của mọi yêu cầu; dòng dán gộp khoảng trắng rồi cắt 500 ký tự; `RateGate` báo chờ chứ không tự chờ; `abstract` bị bỏ; hạn 20 giây mỗi tiến trình helper; chưa có điểm gọi từ giao diện | Đọc `citation_lookup.py`, `citation_lookup_http.py`, `citation_lookup_convert.py`; tìm trong `extensions/` | Đúng cả |
| Hồng Đức (chương trình Khoa học cây trồng), Đà Nẵng, Học viện Chính trị quốc gia, Huế, ĐHSP Hà Nội, chính sách Crossref | Không kiểm lại | Không quyết định nào ở trên dựa riêng vào các nguồn này |

Tôi không chạy bộ sinh golden; các chuỗi "cuối" ở mục 2 là đầu ra đích do tôi suy ra từ golden hiện tại và quy tắc đã chọn, kỹ sư sinh lại rồi so.

---

## Câu hỏi còn lại cho chủ dự án

1. **Ngoại lệ cho mẫu NXB ĐH Cần Thơ.** Chủ dự án đã chốt kiểu quốc tế dùng thuật ngữ theo ngôn ngữ tài liệu. Mẫu NXB ĐHCT (nằm dưới APA 7) theo quyết định ở 2.5 lại in "et al.", "In … (Eds.)", "(7th ed.)" cho nguồn tiếng Anh ngay trong tài liệu tiếng Việt, vì văn bản của nhà xuất bản quy định như vậy. Tôi đã chọn theo văn bản và giới hạn ngoại lệ trong mẫu này. Nếu chủ dự án muốn giữ quy tắc chung không ngoại lệ, chỉ cần bỏ phần "thuật ngữ theo từng mục" của 2.5; các sửa còn lại (xếp theo năm, luận văn, "trang", chủ biên) vẫn giữ.
