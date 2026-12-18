# Nghiên cứu: quy ước trích dẫn Việt Nam, kiểu quốc tế, định dạng nhập/xuất, API tra cứu, giấy phép

Ngày: 2026-11-13 · Phục vụ plan `plans/261113-1200-hst-citations/` · Người làm: researcher

## Kết luận chính (đọc trước)

1. **Bộ GD&ĐT không quy định định dạng trích dẫn.** TT 18/2021 (tiến sĩ), TT 23/2021 (thạc sĩ) và TT 08/2017 đều giao cho cơ sở đào tạo; TT 10/2009 chỉ nói "theo thứ tự bảng chữ cái họ tên tác giả theo thông lệ quốc tế". Mẫu "Hướng dẫn xếp tài liệu tham khảo" mà nhiều trường chép lại (nhóm theo ngôn ngữ, tên Việt xếp theo tên, `[15, tr. 314-315]`) là **quy ước thực tế, không phải văn bản Bộ hiện hành**.
2. Thực tế có **ít nhất 5 biến thể Việt Nam** khác nhau ở những điểm mà bộ máy định dạng phải xử lý: nhóm theo ngôn ngữ hay không; xếp tên Việt theo **tên** hay theo **họ**; đánh số theo ABC hay theo thứ tự trích; có đảo tên Việt kiểu APA (`Hoàng, N. T.`) hay không; dùng "và cộng sự", "& cộng sự", "và ctv." hay "et al.". Các điểm này phải là **tùy chọn của kiểu**, không mã cứng. Quyết định 4 của plan ("xếp theo tên, chia nhóm ngôn ngữ") chỉ đúng với biến thể phổ biến nhất.
3. Dữ liệu tra cứu trực tuyến của bài báo Việt Nam **thường sai thứ tự họ/tên** (Crossref ghi `family: "Hòa", given: "Quản Minh"`, còn VJOL có `"Ngọc Thương Lê Thị"`). Khi nhập phải có bước "sửa tên Việt", nếu không thì xếp theo tên sẽ sai.
4. Giấy phép: tự viết bộ định dạng từ hướng dẫn gốc là an toàn. Chép hoặc chuyển thể `.csl` hoặc locale CSL thì kéo theo nghĩa vụ CC BY-SA 3.0. citeproc-py không dùng được vì cần `lxml` và vì luật gói của HST (SPDX AGPL-3.0-only, ≤199 dòng/tệp).
5. Nên ưu tiên nhập **RIS > BibTeX > CSL-JSON** (1.0.2), rồi **PubMed .nbib > EndNote XML** (1.0.3). Tra cứu theo thứ tự **DOI (doi.org/Crossref) > PMID > arXiv > ISBN**. ISBN Việt Nam (978-604) có độ phủ kém.

---

## 1. Quy ước luận văn/luận án Việt Nam

### 1.1 Văn bản của Bộ GD&ĐT: không quy định định dạng

| Văn bản | Nội dung về trích dẫn |
|---|---|
| TT 10/2009/TT-BGDĐT (tiến sĩ, hết hiệu lực) | Đ30.6: danh mục "trình bày theo thứ tự bảng chữ cái họ tên tác giả theo thông lệ quốc tế"; Đ30.8: "Cơ sở đào tạo quy định cụ thể quy cách trình bày luận án" ([PDF](https://m.ctu.edu.vn/images/upload/vbdh/vbcb/10_2009_TT_BGDDT.pdf)) |
| TT 08/2017/TT-BGDĐT (tiến sĩ, hết hiệu lực 15/8/2021) | Đ15.1 dẫn tới "quy định của thủ trưởng cơ sở đào tạo về … quy định trích dẫn và danh mục tài liệu tham khảo (tham khảo mẫu tại Phụ lục VI)" ([PDF](https://sdh.uit.edu.vn/sites/default/files/201709/08-2017-tt-bgddt_-_quy_che.pdf)); Phụ lục VI chỉ ghi "Danh mục tài liệu tham khảo … theo quy định của cơ sở đào tạo" ([caselaw](https://caselaw.vn/van-ban-phap-luat/316761-thong-tu-08-2017-tt-bgddt-quy-che-tuyen-sinh-va-dao-tao-trinh-do-tien-si-do-bo-truong-bo-giao-duc-va-dao-tao-ban-hanh)) |
| TT 18/2021/TT-BGDĐT (tiến sĩ, hiện hành) | Đ16.1.c: "Tuân thủ quy định của cơ sở đào tạo về hình thức trình bày", "minh bạch nguồn tham khảo"; các phụ lục không có hướng dẫn trình bày ([caselaw](https://caselaw.vn/van-ban-phap-luat/361348-thong-tu-so-18-2021-tt-bgddt-ngay-28-06-2021-cua-bo-truong-bo-giao-duc-va-dao-tao-ve-quy-che-tuyen-sinh-va-dao-tao-trinh-do-tien-si)) |
| TT 23/2021/TT-BGDĐT (thạc sĩ, hiện hành) | Đ8.5.c: quy chế của cơ sở đào tạo quy định "yêu cầu về nội dung chuyên môn, cấu trúc, hình thức" luận văn ([DOC](https://apolatlegal.com/wp-content/uploads/2025/05/Thong-tu-23_2021_TT-BGDDT.doc)) |
| TT 15/2014/TT-BGDĐT (thạc sĩ, đã bị TT 23 thay) | Không tải được bản gốc (URL trả HTML). Chưa kiểm chứng |

Mẫu "HƯỚNG DẪN XẾP TÀI LIỆU THAM KHẢO" (ví dụ Quách Ngọc Ân 1992, "Bộ Giáo dục và Đào tạo xếp vào vần B") xuất hiện gần như nguyên văn ở nhiều trường (xem 1.2), nhưng tôi không tìm được văn bản Bộ hiện hành nào chứa nó. Nguồn gốc của mẫu là câu hỏi còn mở.

### 1.2 Hướng dẫn của các trường (đã tải và đọc toàn văn)

| Trường / đơn vị | Hệ | Trích trong bài | Danh mục |
|---|---|---|---|
| ĐHQGHN – Trường ĐH Công nghệ, mẫu luận án ([docx](https://fema.uet.vnu.edu.vn/wp-content/uploads/2024/07/1.10.1_Mau-luan-an-tien-si.docx)) | Số, theo ABC | `[16, tr. 314-315]`, `[5, 21, 49]`, `[7-11]`; cho phép `[Nguyễn Văn A, 1986, tr. 17-21]`, `1986a/b` | Nhóm theo ngôn ngữ (Việt, Anh, Pháp, Đức, Nga, Trung, Nhật); nước ngoài xếp theo họ; Việt xếp theo tên, không đảo; cơ quan xếp theo chữ đầu ("vần B") |
| Học viện Tài chính 2022 ([PDF](https://saudaihoc.hvtc.edu.vn/Upload/VanBan/19062026025950H%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn%20tr%C3%ACnh%20b%C3%A0y%20lu%E1%BA%ADn%20v%C4%83n%2C%20%C4%91%E1%BB%81%20%C3%A1n%2C%20lu%E1%BA%ADn%20%C3%A1n%202022.pdf)) | Số, theo ABC | `[18, tr. 45]`; nhiều nguồn thì **mỗi số một ngoặc**: `[19], [25], [41]` | Giống mẫu trên. Tiếng Anh `Anderson J.R (1985)` |
| ĐH Hồng Đức ([HD trích dẫn](https://media.hdu.edu.vn/Media/2015_qldtsdh.hdu.edu.vn/FolderFunc/202201/Documents/8hd-trich-tai-lieu-tham-khao-20220110044445-e.doc), [quy cách](https://media.hdu.edu.vn/Media/2015_qldtsdh.hdu.edu.vn/FolderFunc/202201/Documents/9quy-cach-hinh-thuc-la-tom-tat-la-20220110044450-e.doc)) | Số, **theo thứ tự trích** ("hệ Vancouver"), không nhóm ngôn ngữ | `[15, 314-315]` (không có "tr."), `[19],[25],[41]` | Hơn 3 tác giả: "3 tác giả đầu và cộng sự (et al)"; 2 tác giả nối bằng "và"/"and"; `Kouchoukos N.T (2013)` |
| ĐH Kinh tế Quốc dân, quy chế tiến sĩ 2021, phụ lục hướng dẫn ([PDF](https://executivemba.neu.edu.vn/storage/files/Quy%20che%20tuyen%20sinh%20va%20dao%20tao%20tien%20si%20DHKTQD%202021.pdf), tr. 70-76) | Tác giả–năm | `(Nguyễn Văn B & Lê Văn C, 2009)`, `Romer & cộng sự (2006)`; tên Việt viết đủ, tên ngoại chỉ ghi họ | **Một danh mục, không nhóm**, "xếp thứ tự ABC theo **họ**" (Bộ…, Nguyễn Văn A, Romer, Tổng cục…); tên bài trong `‘ ’`; `Tạp chí X, 112 (2), 7-15.` |
| ĐH Kinh tế – Luật (ĐHQG-HCM), Phụ lục ThS ([PDF](https://psdh.uel.edu.vn/Resources/Docs/SubDomain/psdh/Daotao/ThacSi/Quy%20trinh%20dao%20tao%20thac%20si/7.%20PHU%20LUC%206%20CACH%20TRICH%20TAI%20LIEU%20THAM%20KHAO.pdf)) | Tác giả–năm, tự gọi là "APA 6" | `(Nguyễn Văn A, 2009)`, `Krugman (2009, 19)`, `Nguyễn Văn A & cộng sự (2009)` | Gần như trùng NEU: `‘tên bài’`, `15 (4), 7-13`; có mẫu cho văn bản pháp luật, sách dịch, trích dẫn lại |
| ĐH Cần Thơ – NXB ĐHCT, QĐ 06/QĐ.NXB 2023 ([PDF](https://ph.ctu.edu.vn/wp-content/uploads/2024/06/Quy-dinh-trinh-bay-trich-dan-va-TLTK_NXB-DHCT.pdf)) | APA (có chỉnh) | **Trích bằng tên**: `(Huyền, 2016)`, `Hà và ctv. (2016)`, `(Sử, 2018, tr.12)`, `(đang in)` | **Đảo tên Việt**: "Nguyễn Thái Hoàng → Hoàng, N. T."; nước ngoài `Singhapakdi, A.`; `&` trước tác giả cuối |
| ĐH Tài chính – Marketing, APA 7 (2022) ([PDF](https://phongquanlykhoahoc.ufm.edu.vn/Resources/Docs/SubDomain/phongquanlykhoahoc/Quy%20%C4%91%E1%BB%8Bnh/APA_7th_22032022.pdf)) | APA 7 | `(Nguyễn Văn Tuấn, 2014)`, `(Nguyễn Minh Hà & Vũ Thành, 2020)` | Tên Việt **viết đủ, không đảo** (khác Cần Thơ) |
| ĐH Công nghiệp Thực phẩm TP.HCM ([docx](https://ts.huit.edu.vn/app_web/Images/Documents/N00CT/b4-mau-07hdtblats_huong-dan-trinh-bay-luan-an.docx); bản chép trên [site UEL](https://psdh.uel.edu.vn/Resources/Docs/SubDomain/psdh/THAM%20KHAO%20HUONG%20DAN%20TRINH%20BAY%20LUAN%20AN%20TOM%20TAT%20LUAN%20AN%20TS.pdf)) | IEEE, thứ tự trích | `[1], [2]` | "ba tác giả hoặc hơn: J. K. Author et al." |
| ĐH Công nghệ Kỹ thuật TP.HCM, nhóm ngành Giáo dục ([docx](https://sdh.hcmute.edu.vn/Resources/Docs/SubDomain/sdh/Bieu%20mau/2026_BieuMau_NCS/III.1.%20Huong%20dan%20trinh%20bay%20LATS,%20TLTQ,%20CD_Nhom%20nganh%20Giao%20duc%20(Ver%201).docx)) | IEEE cho kỹ thuật, APA cho giáo dục | — | APA "sắp xếp theo họ của tác giả" |
| ĐH KHTN (ĐHQG-HCM), đồ án ThS ([doc](https://sdh.hcmus.edu.vn/wp-content/uploads/2024/09/2026-Huong-dan-trinh-bay-TLTK-va-bieu-mau-trinh-bay-do-an-ThS-tu-khoa-2022.doc)) | Chọn APA 7 / IEEE / Harvard theo ngành | `[1], [3], [5]`, `[1] – [5]` | IEEE với tên Việt **bỏ dấu, viết tắt**: `P. Huynh, Y. N. Lam`; tên Việt kèm dịch: `“Gốm sứ … [Applied ceramics …]”` |
| ĐH Nha Trang ([PDF](https://pdtsaudaihoc.ntu.edu.vn/uploads/22/files/BieuMau/Huong%20dan%20trinh%20bay%20luan%20an%20tien%20si%20(NTU).pdf)) | Theo QĐ 1263/QĐ-ĐHNT 2019 (không tải được) | — | — |
| UIT (link được giao) | **Link chết**: `hinh_thuc_trinh_bay_TLTK.doc` giờ trả về trang chủ khoa ISE (đã kiểm tra 13/11/2026) | | |

Không tìm được hướng dẫn chính thức của **ĐH Y Hà Nội**, **ĐH Bách khoa Hà Nội** và **ĐHSP Hà Nội** trên web công khai. Ngành y thì lấy theo tạp chí: Tạp chí Nghiên cứu Y học của ĐH Y Hà Nội dùng **AMA** (mục 2.2).

### 1.3 Mẫu dấu câu (biến thể "luận văn VN số", theo mẫu ĐHQGHN/HVTC)

- **Sách / luận án / báo cáo:** `Tác giả (Năm), *Tên sách*, Nxb, Nơi.` Ví dụ: `Nguyễn Hữu Đống, Đào Thanh Bằng, … (1997), *Đột biến - cơ sở lý luận và ứng dụng*, Nxb Nông nghiệp, Hà Nội.` Với luận án: `Vũ Đức Minh (2001), *Phát triển …*, Luận án Tiến sĩ Vật lý, Đại học Quốc gia Hà Nội, Hà Nội.`
- **Bài báo:** `Tác giả (Năm), "Tên bài", *Tạp chí*, tập (số), tr. x-y.` Ví dụ: `Quách Ngọc Ân (1992), "Nhìn lại hai năm phát triển lúa lai", *Di truyền học ứng dụng*, 98 (1), tr.10-16.` Tiếng Anh dùng `pp.`. Mẫu UET để tên tạp chí in nghiêng **không có dấu phẩy** trước tập: `Tạp chí Vật lý Tập VIII (1), tr. 11-18`.
- **Tên tác giả trong danh mục:** "không có dấu ngăn cách" sau tên. Nước ngoài viết `Goedkoop J.B., Grioni M.` (họ + viết tắt, không có phẩy).
- **Kỷ yếu** (NEU/UEL): `Tác giả (Năm), ‘Tên bài’, *Kỷ yếu …*, Tổ chức, Nơi, 177-184.`
- **Văn bản pháp luật** (NEU/UEL): `Bộ Giáo dục và Đào tạo (2009), *Thông tư số 10/2009/TT-BGDĐT về việc …*, ban hành ngày 07 tháng 5 năm 2009.`
- **Trang web:** NEU ghi `…, truy cập ngày 20 tháng 3 năm 2009, từ [http://…]`; HĐ ghi `<http://…>, xem 12/3/2009`; UEL ghi `truy cập lần cuối ngày … từ <…>`.
- **Sách dịch:** NEU ghi `Brown, A. (2007), *Tăng trưởng kinh tế*, dịch bởi Nguyễn Văn A, … (Sách gốc xuất bản năm 2003).` UEL ghi `do Nguyễn Văn B dịch`.
- **Không có năm:** không hướng dẫn trường nào nêu. CTU dùng `(đang in)` cho bài chưa in. Locale CSL vi-VN có `no date` = "không ngày" ([locale](https://github.com/citation-style-language/locales/blob/master/locales-vi-VN.xml)). APA dùng `n.d.`.

### 1.4 Các tùy chọn mà kiểu HST phải có (rút từ 1.2)

| Tùy chọn | Giá trị cần hỗ trợ (nguồn) |
|---|---|
| Thứ tự danh mục | ABC (UET, HVTC, NEU, APA) · thứ tự trích (HĐ, HUIT, IEEE, Vancouver, AMA) |
| Nhóm theo ngôn ngữ | Có, Việt trước rồi Anh, Pháp, Đức, Nga, Trung, Nhật… (UET, HVTC) · không (NEU, HĐ, APA) |
| Khóa xếp tên Việt | Tên → họ đệm (UET, HVTC, CTU) · **họ trước** (NEU) |
| Hiển thị tên Việt | Đủ, không đảo (đa số) · đảo kiểu APA `Hoàng, N. T.` (CTU) · bỏ dấu, viết tắt kiểu IEEE (HCMUS) |
| Tên ngoại | `Krugman, P.` (NEU, UEL, APA) · `Goedkoop J.B.` (UET, HVTC, HĐ) · `J. K. Author` (IEEE) · `Fauci AS` (Vancouver) |
| Nhiều tác giả trong bài | `& cộng sự` (NEU, UEL) · `và ctv.` (CTU) · `và cs.` / `và c.s.` (locale CSL) · `et al.` |
| Ngưỡng rút gọn danh mục | Ghi hết (UET, NEU, UEL) · hơn 3 thì 3 + "cộng sự" (HĐ) · Vancouver/AMA/IEEE theo mục 3 |
| Nối 2 tác giả | `&` (NEU, UEL, APA) · `và`/`and` (HĐ, CTU khi trích trong câu) |
| Nhiều nguồn | `[5, 21, 49]` + `[7-11]` (UET) · `[19], [25], [41]` (HVTC, HĐ) |
| Locator trang | `tr. 314-315` · bỏ "tr." (HĐ) · `pp.` cho nguồn ngoại |
| Ngoặc tên bài | `"…"` (UET, HVTC) · `‘…’` (NEU, UEL) · không ngoặc (APA) |
| Năm trùng | `1986a`, `1986b` (mọi biến thể tác giả–năm) |
| Tên bài không phải tiếng Việt/Anh | Giữ nguyên văn (UET, HVTC) · kèm `[dịch]` (HCMUS, VNU JS) |

**Xếp chữ Việt:** phải theo bảng chữ cái Việt (a ă â b c d đ e ê … ư …), không theo mã Unicode. Bảng collation `vi` của CLDR là chuẩn tham chiếu ([CLDR vi](https://www.unicode.org/cldr/charts/latest/collation/vi.html)). Plan đã có `vietnamese_text.name_sort_key`, cần kiểm lại trên các cặp đ/d và ư/u.

**Font cũ làm hỏng chữ khi trích xuất:** PDF Tạp chí ĐH Vinh ra `c|c`, `v{o`, `h~y` (lỗi ánh xạ font). TT 10/2009 là bản quét nên tiêu đề OCR ra `THONGTH`, `daD t~D`. Tính năng "dán TLTK" (mục 7) phải chịu được loại dữ liệu bẩn này.

---

## 2. TCVN và kiểu của tạp chí Việt Nam

### 2.1 TCVN

- **TCVN 10256:2013** "Thông tin và tư liệu – Hướng dẫn cho các tham chiếu và trích dẫn thư mục đối với các nguồn tin" **tương đương ISO 690:2010** ([thuvienphapluat](https://thuvienphapluat.vn/TCVN/Linh-vuc-khac/TCVN-10256-2013-Thong-tin-va-tu-lieu-tham-chieu-trich-dan-thu-muc-cac-nguon-tin-911686.aspx), chỉ xem được phần đầu). Giống ISO 690, tiêu chuẩn này **không bắt buộc kiểu dấu câu**, chỉ yêu cầu đủ yếu tố và nhất quán. ISO đã ra ISO 690:2021 ([ISO](https://www.iso.org/standard/72642.html)); chưa thấy TCVN tương ứng.
- **TCVN 4743:1989** "Xử lý thông tin – Mô tả thư mục tài liệu" dùng cho biên mục thư viện kiểu ISBD, không dùng cho TLTK luận văn ([thuvienphapluat](https://thuvienphapluat.vn/TCVN/Linh-vuc-khac/TCVN4743-1989-Xu-ly-thong-tin-Mo-ta-thu-muc-tai-lieu-Yeu-cau-chung-bien-soan-910566.aspx)). **TCVN 5697:2009** quy định chữ viết tắt tiếng Việt trong mô tả thư mục ([link](https://thuvienphapluat.vn/TCVN/Linh-vuc-khac/TCVN-5697-2009-Thong-tin-tu-lieu-Viet-tat-tu-Tieng-Viet-dung-mo-ta-thu-muc-914094.aspx)); có thể là gốc của "Nxb", "tr.", nhưng chưa xác nhận vì bản toàn văn phải trả phí.
- "TCVN 7115" mà đề bài nêu: không tìm thấy liên hệ nào với TLTK.
- **Mức sử dụng:** không hướng dẫn trường hay tạp chí nào trong số đã đọc nhắc đến TCVN 10256. **Không cần làm kiểu "TCVN" riêng.** Nếu cần nhãn chuẩn quốc gia thì ISO 690 (1.1) là đủ.

### 2.2 Tạp chí Việt Nam

| Tạp chí | Kiểu | Điểm riêng |
|---|---|---|
| Tạp chí Nghiên cứu Y học (ĐH Y Hà Nội) ([hướng dẫn](https://tapchinghiencuuyhoc.vn/index.php/tcncyh/about/submissions)) | **AMA**, số theo thứ tự xuất hiện | "tên tác giả Việt Nam cần ghi đầy đủ và nguyên tên họ"; giữ nguyên văn; 10–15 TLTK |
| Tạp chí Y học Việt Nam ([hướng dẫn](https://tapchiyhocvietnam.vn/index.php/vmj/about/submissions)) | ABC, nhóm ngôn ngữ | Việt trước, xếp "theo tên tác giả"; Anh/Pháp xếp "theo họ"; tối đa 8 TLTK |
| Tạp chí Y Dược Huế ([docx](https://huemed-univ.edu.vn/uploads/ck_upload/Tap%20chi%20Y%20Duoc/HueJPM_HUONG%20DAN%20TRICH%20DAN%20TAI%20LIEU%20THAM%20KHAO.docx)) | **Vancouver**, không tách ngôn ngữ | ≤6 tác giả thì ghi hết, ≥7 thì 6 + et al.; tên Việt viết đủ: `Đào Tấn Hồ. … 2002 (1): 1-11.` |
| VNU Journal of Science – SSH ([hướng dẫn](https://js.vnu.edu.vn/SSH/about/submissions)) | Số `[1]` | Tên không phải tiếng Anh ghi bản dịch tiếng Anh, tên gốc trong ngoặc; tên Việt phải có dấu |
| Tạp chí KH ĐH Vinh, Series A ([PDF](https://old.vinhuni.edu.vn/DATA/0/upload/618/documents/2021/10/2_quy_dinh_trich_dan_series_a.pdf)) | Số kiểu IEEE | `[1], [3], [5]` hoặc `[1] - [5]` |
| NXB/Tạp chí ĐH Cần Thơ | APA chỉnh (xem 1.2) | Đảo tên Việt, `và ctv.` |

---

## 3. Kiểu quốc tế

| Kiểu | Trích trong bài | Tên trong danh mục | Ngưỡng et al. | Thứ tự | Mức dùng ở Việt Nam (bằng chứng) |
|---|---|---|---|---|---|
| **APA 7** ([APA](https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date)) | `(Họ, 2020)`; từ 3 tác giả trở lên dùng `et al.` ngay từ lần đầu | `Họ, A. B.`, `&` trước tác giả cuối | Danh mục ghi tối đa 20 tác giả; từ 21 thì 19 người đầu, "…", rồi người cuối | ABC | Cao: UFM, CTU, HCMUTE (giáo dục), HCMUS, UEL (APA 6 chỉnh) |
| **IEEE** ([Reference Guide](https://ieeeauthorcenter.ieee.org/wp-content/uploads/IEEE-Reference-Guide.pdf); tóm tắt tại [Bath](https://library.bath.ac.uk/referencing/ieee)) | `[1]`, `[1]–[5]` | `A. B. Họ` | Danh mục: ≤6 ghi hết, ≥7 thì người đầu + et al. | Thứ tự trích | Cao ở kỹ thuật: HUIT, HCMUTE, HCMUS, Vinh |
| **Vancouver** (ICMJE/NLM) ([NLM](https://www.nlm.nih.gov/bsd/uniform_requirements.html)) | `[1]` hoặc số mũ | `Họ AB` | ICMJE: 6 người đầu + et al.; NLM ngày nay ghi hết | Thứ tự trích | Cao ở y dược: Huế, HĐ (tự gọi "Vancouver") |
| **AMA 11** ([tóm tắt](https://casrai.org/guides/ama-style-works-cited)) | Số mũ | `Họ AB` | ≤6 ghi hết, >6 thì 3 người + et al. | Thứ tự trích | TCNCYH (ĐH Y Hà Nội) |
| **Harvard** (nhiều biến thể, mỗi trường một bản; [VU guide](https://libraryguides.vu.edu.au/harvard/home)) | `(Họ 2020, tr. x)` | `Họ, A.B.` | Khác nhau theo biến thể | ABC | Trung bình: HCMUS gợi ý cho y dược. **Kiểu NEU/UEL thực chất là Harvard bản Việt** |
| **Chicago 18** (2024) ([tóm tắt](https://libguides.up.edu/chicago18/whats_new)) | Tác giả–năm hoặc chú thích + thư mục | `Họ, Tên` | Thư mục: ≤6 ghi hết, ≥7 thì 3 người + et al.; chú thích: người đầu + et al. | ABC | Thấp (không thấy trong các hướng dẫn đã đọc) |
| **MLA 9** ([MLA](https://style.mla.org/)) | `(Họ trang)` | `Họ, Tên` | Từ 3 tác giả trở lên dùng et al. | ABC | Thấp (khoa ngoại ngữ, nhân văn; chưa có bằng chứng) |
| **ISO 690** | Số hoặc tác giả–năm | Họ IN HOA (tùy) | Không cố định | Tùy | Word có sẵn; có TCVN 10256 tương đương; hầu như không trường nào yêu cầu |

**Các phần mềm khác cung cấp gì:**
- **Word:** trang hỗ trợ liệt kê APA, Chicago, GOST, IEEE, ISO 690 (gồm "ISO 690-Numerical Reference"), MLA ([Microsoft](https://support.microsoft.com/en-US/Word/add-citations-in-a-word-document)). Theo diễn đàn Microsoft, Word vẫn chỉ có APA 6, chưa có APA 7 ([Q&A](https://learn.microsoft.com/en-us/answers/a/12742410)). Không có kiểu Việt Nam.
- **LibreOffice:** có cơ sở dữ liệu thư mục và trường thư mục, nhưng **không có bộ kiểu dựng sẵn và không chọn được kiểu** ([bug 121945](https://www.libreoffice.org/bugzilla/show_bug.cgi?id=121945), [bug 131436](https://www.libreoffice.org/bugzilla/show_bug.cgi?id=131436)).
- **Zotero/Mendeley:** dùng CSL với hơn 10.000 kiểu. Kho CSL **đã có** `vietnam-ministry-of-education-and-training-vi.csl` (2015, dạng số, et-al-min 4/use-first 3, CC BY-SA) ([CSL](https://github.com/citation-style-language/styles/blob/master/vietnam-ministry-of-education-and-training-vi.csl)). Đây là bằng chứng người Việt dùng Zotero cần kiểu "Bộ GD&ĐT".
- **Hạn chế của CSL với tên Việt:** CSL chỉ in họ trước, không phẩy, với tên viết bằng chữ không phải Latinh ([CSL spec – name-part order](https://docs.citationstyles.org/en/stable/specification.html#name-part-order)). Tiếng Việt dùng chữ Latinh nên APA-CSL sẽ in `Nguyễn, V. A.` và xếp theo "family". Vì vậy kiểu "xếp theo tên" của Việt Nam khó làm đúng bằng CSL. Đây là lý do thêm để **tự viết bộ máy** (plan quyết định 3).

**Đề xuất bộ kiểu, xếp hạng:**
- **1.0.2, 6 kiểu:** (1) **Luận văn VN – số** (mẫu UET/HVTC, theo ABC, nhóm ngôn ngữ); (2) **Luận văn VN – tác giả–năm** (mẫu NEU/UEL: `&`, `& cộng sự`, `‘ ’`, một danh mục); (3) **APA 7** (có tùy chọn "tên Việt viết đủ" như UFM, mặc định, hoặc "đảo" như CTU); (4) **IEEE**; (5) **Vancouver**. Kiểu thứ 6 không bắt buộc là **AMA**: chỉ khác Vancouver ở ngưỡng et al. và số mũ, nên làm bằng biến thể tham số gần như không tốn công. Plan hiện có 5 kiểu (1)–(5), đúng hướng. Đề xuất thêm: kiểu (1) cần bật/tắt "thứ tự trích" (để có biến thể HĐ/HUIT) và kiểu (2) cần chọn "xếp theo tên / theo họ".
- **Sau (1.0.3+):** Harvard (Cite Them Right), Chicago 18 tác giả–năm, MLA 9, sau đó Chicago chú thích và ISO 690. Lý do: mức dùng ở Việt Nam thấp, còn chú thích cuối trang cần tích hợp footnote của Writer.

---

## 4. Định dạng nhập/xuất

| Định dạng | Nguồn xuất phổ biến | Độ khó parse | Ưu tiên |
|---|---|---|---|
| **RIS** | Scopus ([Elsevier](https://www.elsevier.support/scopus/answer/how-do-i-export-documents-from-scopus)), Web of Science ("Other Reference Software"), Google Scholar "RefMan" ([UTS](https://faq.lib.uts.edu.au/faq/267231)), Zotero, Mendeley, EndNote, doi.org (Crossref, DataCite) | Thấp (dạng thẻ theo dòng) | **1** |
| **BibTeX / BibLaTeX** | Google Scholar, Scopus, doi.org, arXiv, Zotero, Mendeley | Trung bình (ngoặc lồng, macro, ký tự LaTeX `{\~a}`) | **2** |
| **CSL-JSON** | doi.org (`application/vnd.citationstyles.csl+json`), Zotero, Mendeley; cũng là định dạng lưu trong của plan | Rất thấp (`json` stdlib) | **3** (dùng luôn làm định dạng gốc) |
| **PubMed/MEDLINE .nbib** | PubMed "Send to → Citation manager". PubMed đã bỏ RIS, chỉ còn định dạng này, UTF-8 ([NLM 2020](https://www.nlm.nih.gov/pubs/techbull/ma20/ma20_pubmed_updated.html)) | Thấp (thẻ 4 ký tự) | 4 (1.0.3; ngành y cần) |
| **EndNote XML** | EndNote (rất phổ biến ở ngành y Việt Nam; TCNCYH nêu tên EndNote/Zotero) | Trung bình (`xml.etree` stdlib) | 5 (1.0.3) |
| **EndNote tagged .enw** | Google Scholar "EndNote" | Thấp (thẻ `%A`) | 6 (rẻ, làm cùng RIS) |
| **Word `b:Sources`** | Trình quản lý nguồn của Word; XML theo ECMA-376 phần 1 §22.6 "Bibliography" ([docx4java ECMA-376](https://webapp.docx4java.org/OnlineDemo/ecma376/SharedML/Bibliography.html), [.NET](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.bibliography)) | Trung bình | 7 (1.1, đọc nguồn có sẵn trong .docx) |
| MODS, Zotero RDF | Thư viện số, Zotero | Cao | Không làm (Zotero xuất được RIS/CSL-JSON) |

**VJOL** (Vietnam Journals Online, chạy OJS): trang bài có thẻ meta Highwire (`citation_author`, `citation_title`), nhưng tên ghi sai thứ tự, ví dụ `"Ngọc Thương Lê Thị"` ([bài mẫu](https://vjol.info.vn/tctbgd/article/view/100959)). Không thấy nút tải RIS/BibTeX trong HTML tĩnh. Kết luận: người dùng Việt chủ yếu nhập RIS/BibTeX từ Zotero, Google Scholar và Scopus. Không cần bộ đọc riêng cho VJOL.

**Xuất (1.0.3):** RIS + BibTeX + CSL-JSON là đủ để chuyển sang Zotero, Mendeley hay EndNote.

---

## 5. API tra cứu (chỉ chạy khi người dùng bấm)

| Mã | Endpoint | Trả về | Xác thực | Giới hạn / lịch sự | Giấy phép metadata |
|---|---|---|---|---|---|
| **DOI** | `https://doi.org/{doi}` + `Accept: application/vnd.citationstyles.csl+json` ([DOI CN](https://citation.doi.org/docs.html)); hỗ trợ Crossref, DataCite, mEDRA; cũng có RIS và BibTeX | CSL-JSON; 204 = không có metadata, 404, 406 | Không | Không ghi rõ | Theo cơ quan đăng ký (dưới đây) |
| DOI (Crossref) | `https://api.crossref.org/works/{doi}` | JSON | Không | Pool công cộng: 5 yêu cầu, 1 đồng thời; "polite": 10 yêu cầu, 3 đồng thời, khi có `mailto` hoặc User-Agent định danh ([Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/)); gặp 429 thì lùi ([tips](https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/)) | Metadata thư mục cơ bản được coi là "facts", **không hạn chế tái sử dụng**; abstract có thể có bản quyền ([Crossref](https://crossref.org/documentation/retrieve-metadata/rest-api/rest-api-metadata-license-information)) |
| DOI (DataCite) | `https://api.datacite.org/dois/{doi}` ([DataCite](https://support.datacite.org/docs/api)) | JSON | Đọc không cần đăng nhập | Không ghi | Data File được miễn trừ CC0 ([policy](https://support.datacite.org/docs/datacite-data-file-use-policy)) |
| **PMID** | E-utilities `esummary.fcgi?db=pubmed&id=…&retmode=json` hoặc `efetch` (MEDLINE/XML) | JSON/XML | Không bắt buộc; có API key thì được 10 yêu cầu/giây | ≤3 yêu cầu/giây nếu không có key; **`tool` + `email` nên gửi và phải đăng ký với NCBI**, nếu không có thể bị chặn IP ([NBK25497](https://www.ncbi.nlm.nih.gov/books/NBK25497/), [Biopython](https://biopython.org/docs/dev/Tutorial/chapter_entrez.html)) | Có [chính sách NCBI](https://ncbi.nlm.nih.gov/home/about/policies); abstract có thể có bản quyền |
| **arXiv** | `http://export.arxiv.org/api/query?id_list=…` | Atom XML | Không | **≤1 yêu cầu / 3 giây, 1 kết nối** ([ToU](https://info.arxiv.org/help/api/tou.html)) | Metadata mô tả **CC0 1.0**; không được tự nhận là được arXiv bảo trợ |
| **ISBN** (Open Library) | `https://openlibrary.org/isbn/{isbn}.json`; `search.json?isbn=` | JSON | Không | 1 yêu cầu/giây; 3 yêu cầu/giây nếu có User-Agent + email; cấm tải hàng loạt ([OL API](https://openlibrary.org/developers/api)) | Chưa xác minh (trang Licensing riêng) |
| ISBN (Google Books) | `https://www.googleapis.com/books/v1/volumes?q=isbn:…` | JSON | **Phải có API key hoặc OAuth** ([Google](https://developers.google.com/books/docs/v1/using)) | Thử không có key ngày 13/11/2026 bị "Quota exceeded … Queries per day" (quota dùng chung đã cạn) | Theo điều khoản Google APIs. Bỏ qua: HST không nên nhúng key |

**Kiểm thử thực tế (13/11/2026):**
- Crossref `query.bibliographic` với một dòng TLTK tiếng Việt (bài Hòa 2021, ĐHSP TP.HCM) trả đúng bản ghi ở vị trí đầu (score 259).
- DOI của bản ghi đó là `10.54607/hcmue.js.18.8.3112(2021)`: **"(2021)" nằm trong DOI**. Dạng không có "(2021)" mà NXB ĐHCT in thì trả 404.
- Tiêu đề trả về **VIẾT HOA TOÀN BỘ**. Tác giả ghi `family: "Hòa", given: "Quản Minh"`, tức là sai: họ thật là "Quản".
- Hệ quả cho thiết kế: (a) cần nút "đổi họ/tên" và một heuristic: nếu `given` bắt đầu bằng một họ phổ biến (Nguyễn, Trần, Lê…) thì đề xuất đảo; (b) cần tùy chọn đổi chữ HOA thành kiểu câu; (c) chuẩn hóa DOI phải giữ nguyên ngoặc.
- Open Library chỉ có **4.152 bản ghi** có ISBN bắt đầu `978604*` (search.json, 13/11/2026), quá ít so với sản lượng xuất bản Việt Nam. Tra ISBN sách Việt sẽ hụt nhiều; giao diện phải nói rõ và cho nhập tay.

**Riêng tư:** tra cứu gửi mã định danh (DOI/ISBN/PMID) ra bên thứ ba. Phải ghi vào `docs/PRIVACY.md`. Không gửi email người dùng làm `mailto` hay `email` trừ khi người dùng tự điền. Nếu dùng định danh "polite"/`tool` thì dùng địa chỉ dự án HST.

---

## 6. Giấy phép

| Thành phần | Giấy phép (nguồn) | Ảnh hưởng tới HST (AGPL-3.0-only) |
|---|---|---|
| citeproc-py | BSD-2-Clause-Views; phụ thuộc **`lxml`** ([LICENSE](https://github.com/citeproc-py/citeproc-py/blob/master/LICENSE), [pyproject](https://github.com/citeproc-py/citeproc-py/blob/master/pyproject.toml)) | Giấy phép tương thích, nhưng **không dùng được**: `lxml` là C-extension (plan ghi không có trong Python đi kèm Windows/macOS); mã có hàng nghìn dòng và giữ header BSD, trái luật mỗi `.py` mang SPDX AGPL-3.0-only và ≤199 dòng |
| citeproc-js | CPAL-1.0 **hoặc** AGPL-3.0+ ([LICENSE](https://github.com/juris-m/citeproc-js/blob/master/LICENSE)) | Chọn AGPL thì tương thích, nhưng là JavaScript, không chạy trong Python-UNO. Loại |
| Kiểu CSL (`styles`) | **CC BY-SA 3.0**; phải ghi công CSL kèm link citationstyles.org và giữ nguyên danh sách tác giả ([README](https://github.com/citation-style-language/styles#licensing)) | Đóng gói `.csl` hoặc **chuyển thể** (dịch `.csl` sang JSON của HST) thì sản phẩm chuyển thể phải theo CC BY-SA. Có thể làm (CC BY-SA 3.0 cho phép chuyển thể theo cùng giấy phép), nhưng tệp kiểu sẽ có giấy phép khác AGPL và kéo theo nghĩa vụ ghi công |
| Locale CSL | CC BY-SA 3.0, giữ tên người dịch; `vi-VN` có người dịch như "Hung Quoc Vo", "Tran Quang Cuong" ([README](https://github.com/citation-style-language/locales), [vi-VN](https://github.com/citation-style-language/locales/blob/master/locales-vi-VN.xml)) | Không chép chuỗi locale. Tự đặt thuật ngữ ("tr.", "và cs.", "Nxb") lấy từ hướng dẫn của trường |
| Lược đồ CSL | MIT ([repo](https://github.com/citation-style-language/schema)) | Tự do, nhưng plan không cần |
| Zotero translators | AGPL-3.0+ ([RIS.js](https://github.com/zotero/translators/blob/master/RIS.js)) | Tương thích về giấy phép, nhưng là JS. Chỉ đọc để hiểu thẻ, không chép |
| bibtexparser (nhánh `main`) | MIT ([LICENSE](https://github.com/sciunto-org/python-bibtexparser/blob/main/LICENSE)) | Tương thích, nhưng **vendoring bị luật gói chặn** (SPDX, ≤199 dòng). Tự viết parser con |
| rispy | MIT ([repo](https://github.com/MrTango/rispy)) | Như trên |
| AnyStyle | BSD-2 ([LICENSE](https://github.com/inukshuk/anystyle/blob/main/LICENSE)); Ruby | Không nhúng được |
| GROBID | Apache-2.0 ([LICENSE](https://github.com/kermitt2/grobid/blob/master/LICENSE)); Java, cần máy chủ | Không nhúng được |

**Tự viết bộ định dạng từ chính các sổ tay (APA, IEEE…) và từ hướng dẫn của các trường Việt Nam** thì không kéo theo CC BY-SA. Quy tắc trình bày (thứ tự yếu tố, dấu câu) là ý tưởng hoặc phương pháp, không phải biểu đạt được bảo hộ. Điều kiện là không sao chép cấu trúc macro hay văn bản của tệp `.csl`. Ví dụ minh họa trong hướng dẫn trường chỉ nên dùng làm test sau khi đã đổi dữ liệu, để tránh chép nguyên văn. Đây là nhận định kỹ thuật, không phải ý kiến pháp lý. **Hệ quả:** luật "mỗi `.py` mang SPDX AGPL-3.0-only, ≤199 dòng, không thư viện ngoài" trên thực tế **loại trừ mọi việc vendoring mã Python bên thứ ba**, kể cả MIT/BSD, nên mọi parser và formatter phải tự viết.

---

## 7. Dán một dòng TLTK đã định dạng rồi tách trường

| Cách | Offline? | Độ chính xác với TLTK Việt | Chi phí với HST | Xếp hạng |
|---|---|---|---|---|
| **Crossref `query.bibliographic`** rồi lấy DOI của kết quả đầu, sau đó lấy CSL-JSON | Không (khi bấm) | Tốt với bài **có DOI** (đã thử thành công); vô dụng với sách, luận án và văn bản pháp luật Việt không có DOI | Thấp: dùng lại mã tra DOI. Phải cho người dùng xác nhận vì có thể khớp nhầm (score) | **1** (1.0.3) |
| **Heuristic regex theo mẫu VN** (`Tác giả (Năm), "Tên", Tạp chí, tập (số), tr. x-y.`) | Có | Khá với dòng theo đúng mẫu UET/HVTC/NEU; kém khi dấu câu lộn xộn hoặc dính lỗi font (1.4) | Trung bình; dễ chia thành các tệp ≤199 dòng | **2** (1.1, có màn hình sửa trường) |
| AnyStyle (CRF, Ruby, BSD-2) ([repo](https://github.com/inukshuk/anystyle)) | Có, nếu cài được | Mô hình huấn luyện chủ yếu trên tiếng Anh | Không nhúng được (Ruby) | Loại |
| GROBID (ML, Java, Apache-2.0) ([repo](https://github.com/kermitt2/grobid)) | Phải chạy máy chủ | Tốt với tiếng Anh | Nặng; gửi dữ liệu tới máy chủ bên ngoài là vấn đề riêng tư | Loại |

Plan xếp việc này vào 1.1, hợp lý. Nên tách làm hai bước: Crossref ở 1.0.3 vì gần như miễn phí khi đã có tra DOI, heuristic offline ở 1.1.

---

## Ma trận đánh đổi tổng hợp (cho các quyết định của plan)

| Phương án | Hiệu năng | Độ phức tạp | Bảo trì | Pháp lý | Hợp kiến trúc HST | Kết luận |
|---|---|---|---|---|---|---|
| Tự viết bộ máy + kiểu JSON từ hướng dẫn gốc | Tốt (Python thuần) | Trung bình | Do HST tự giữ | Sạch (AGPL) | Khớp luật gói | **Chọn** |
| Chuyển thể `.csl` sang JSON | Tốt | Thấp hơn | Phải đồng bộ với upstream | CC BY-SA cho tệp kiểu, ghi công | Khớp, nhưng giấy phép lẫn lộn | Dự phòng cho 1.1 nếu cần nhiều kiểu |
| citeproc-py | Tốt | Thấp | Phụ thuộc bên ngoài | BSD, sạch | **Vi phạm luật gói, thiếu lxml** | Loại |
| Cầu nối Zotero | — | — | — | — | Non-goal của plan | Loại |

## Khuyến nghị

1. Giữ quyết định 3 của plan (tự viết bộ máy). Không đóng gói hay chuyển thể `.csl`/locale CSL trong 1.0.2.
2. Mở rộng lược đồ kiểu theo bảng 1.4. Tối thiểu cần: `order` (alpha/citation), `group_by_language`, `vi_sort` (given-first/family-first), `vi_display` (full/inverted/initials-ascii), `etal_text` (`cộng sự`/`ctv.`/`cs.`/`et al.`), `etal_min`/`etal_use_first`, `two_author_joiner` (`&`/`và`), `multi_cite` (`[5, 21]`/`[5], [21]`), `page_prefix` (`tr.`/không), `title_quotes`.
3. 1.0.2 làm 5 kiểu như plan, thêm AMA dưới dạng biến thể Vancouver nếu còn thời gian. Đặt tên người dùng thấy theo mô tả ("Luận văn VN – số thứ tự", "Luận văn VN – tác giả–năm"), **không** gọi là "chuẩn Bộ GD&ĐT" vì Bộ không quy định.
4. Bước nhập phải có "sửa tên Việt": tự đề xuất đảo khi `given` bắt đầu bằng họ phổ biến, có nút đổi họ/tên, có chuyển chữ HOA sang kiểu câu.
5. Nhập: RIS, BibTeX, CSL-JSON (1.0.2); .nbib, EndNote XML, .enw (1.0.3). Tra cứu: DOI qua doi.org (Crossref dự phòng), PMID, arXiv (1.0.3); ISBN qua Open Library, có cảnh báo độ phủ 978-604. Không dùng Google Books.
6. Tuân thủ giới hạn: arXiv 3 giây/lần, NCBI 3 lần/giây kèm `tool`/`email` của dự án, Crossref gửi định danh dự án. Ghi tất cả vào `docs/PRIVACY.md`.

## Giới hạn của nghiên cứu

- Không đọc được toàn văn TCVN 10256/5697 (phải trả phí) và TT 15/2014. Không tìm được hướng dẫn công khai của ĐH Y Hà Nội, ĐH Bách khoa Hà Nội, ĐHSP Hà Nội và QĐ 1263 của ĐH Nha Trang. Link UIT đã chết.
- Ngưỡng et al. của IEEE, AMA và Chicago 18 lấy từ hướng dẫn thư viện đại học trích sổ tay, chưa đối chiếu bản gốc có trả phí. Tải PDF IEEE trực tiếp bị trả HTML.
- Không kiểm chứng `lxml` có hay không trong Python đi kèm LO 26.8; dựa theo ghi nhận trong plan phase 03.
- Mức dùng của MLA/Chicago ở Việt Nam chỉ dựa trên việc không thấy chúng trong các hướng dẫn mẫu; chưa khảo sát khoa ngoại ngữ hay nhân văn.

## Câu hỏi còn mở

1. Kiểu "Luận văn VN – tác giả–năm" mặc định theo NEU (xếp theo họ, một danh mục) hay theo mẫu nhóm ngôn ngữ, xếp theo tên? Cần chủ sản phẩm chọn mặc định; cái còn lại là tùy chọn.
2. Mẫu "Hướng dẫn xếp TLTK" (Quách Ngọc Ân 1992) bắt nguồn từ văn bản nào của Bộ (có thể là quy chế sau đại học trước 2009)? Điều này ảnh hưởng tới cách đặt tên kiểu.
3. Có làm biến thể IEEE "tên Việt bỏ dấu" (HCMUS) trong 1.0.2 không, hay để tùy chọn sau?
4. HST có địa chỉ email hoặc định danh dự án để dùng cho Crossref `mailto` và NCBI `tool`/`email` (phải đăng ký với NCBI) không?
5. Có chấp nhận tệp kiểu CC BY-SA (chuyển thể từ CSL) trong 1.1 để mở rộng nhanh số kiểu, với nghĩa vụ ghi công trong About/NOTICE, không?
