# Rà soát kiểu trích dẫn tiếng Việt và thông báo quyền riêng tư HST Office

Ngày rà soát: **13/11/2026**, múi giờ Asia/Ho_Chi_Minh. Tên tệp giữ mốc `1345` theo yêu cầu; việc xác minh tiếp tục sau mốc này.

Phạm vi: nghiên cứu và đề xuất, **không sửa engine, cấu hình, golden hay PRIVACY.md**. Checkout đọc: `/home/wt-citations-engine`, HEAD `23a00d07cd0c654992aa5e2a372631c48aaef123`. Hai báo cáo đầu vào: [nghiên cứu trước](researcher-261113-1200-citation-styles-and-formats.md) và [báo cáo engine, gồm bản nháp PRIVACY](fullstack-developer-261113-1220-citations-engine.md).

Điều kiện nghiệm thu: có nguồn chính thức và phạm vi áp dụng; kiểm kê đủ 12 kiểu, 8 preset và 21 golden; chỉ ra đầu ra cụ thể cần điều chỉnh; đề xuất hai mặc định tiếng Việt; đối chiếu luồng mạng với mã; cung cấp câu chữ PRIVACY và những điểm chưa thể kết luận. Quyết định của chủ sản phẩm được giữ: email `lienhe@hasontech.vn`, chỉ tra cứu khi người dùng chủ động bấm; mặc định tác giả–năm đang chia nhóm ngôn ngữ và xếp tên Việt theo tên là quyết định đã ghi trong JSON, không tự đảo lại.

Điều hướng: [Tóm tắt](#tom-tat) · [Nguồn](#nguon) · [Quy tắc thực tế](#quy-tac-thuc-te) · [Golden và sai lệch](#sai-lech) · [Mặc định đề xuất](#mac-dinh) · [Preset](#preset) · [Mã và quyền riêng tư](#quyen-rieng-tu) · [Câu chữ PRIVACY](#privacy-de-xuat) · [Câu hỏi mở](#cau-hoi).

<a id="tom-tat"></a>
## 1. Tóm tắt

1. **Không có một “chuẩn luận văn Việt Nam” thống nhất.** Nhóm truyền thống đánh số nhưng xếp danh mục theo chữ cái/ngôn ngữ khác hẳn IEEE/AMA đánh số theo lần xuất hiện. NEU dùng tác giả–năm, một danh mục xếp theo họ; NXB Đại học Cần Thơ dùng biến thể tên Việt rút gọn theo tên gọi. Một tên trường không đủ xác định preset. [S01], [S03], [S04], [S06], [S07], [S09], [S10], [S11]
2. **21/21 golden khớp engine hiện tại**, kiểm tra dựng lại hoàn toàn trong bộ nhớ bằng `python3 -B`; mỗi trường hợp gồm 30 cụm trích dẫn và 21 mục thư mục: tổng cộng 630 cụm và 441 mục. Đây là bằng chứng tái lập, không phải chứng nhận đúng hướng dẫn. Có lỗi rõ ở preset Cần Thơ, chú thích Sđd/Tlđd, thứ tự chương sách NEU/UEL và năm gốc trong trích dẫn APA.
3. **Giữ hai mặc định tiếng Việt có tên mô tả hành vi.** `vn-so` là mẫu tổng hợp truyền thống; `vn-tac-gia-nam` hiện tại là lựa chọn sản phẩm. Cung cấp preset NEU/UEL riêng cho danh mục thống nhất theo họ. Không quảng bá bất kỳ mẫu nào là được mọi trường chấp nhận.
4. **Bản nháp PRIVACY chưa thể công bố nguyên trạng.** Email mặc định đúng, nhưng email còn nằm trong User-Agent gửi tới mọi máy chủ tra cứu. Dòng tham khảo được chuẩn hóa khoảng trắng rồi cắt 500 ký tự và gửi bằng truy vấn URL tới Crossref. “Không gửi tên bạn” và “không lấy tóm tắt” là các khẳng định quá rộng. Chưa có điểm gọi từ giao diện hoặc khóa quản trị toàn máy trong checkout này.
5. **Căn cứ pháp luật phải cập nhật đến 2026.** Nghị định 13/2023/NĐ-CP là căn cứ lịch sử; Điều 42 Nghị định 356/2025/NĐ-CP làm nghị định này hết hiệu lực từ 01/01/2026. Luật 91/2025/QH15 cũng có hiệu lực từ ngày đó. Tên tác giả trong dòng tham khảo có thể là dữ liệu cá nhân; một lần bấm không tự giải quyết căn cứ xử lý dữ liệu của mọi người được nhắc tên. [L01], [L02], [L03]

<a id="nguon"></a>
## 2. Bảng nguồn và độ chắc chắn

**A**: đọc được nội dung liên quan trên nguồn chính thức. **B**: nguồn chính thức nhưng chỉ đọc được đoạn đã lập chỉ mục hoặc tài liệu lịch sử, chưa xác nhận phiên bản đang áp dụng. **C**: tìm được đường dẫn nhưng không đọc được nội dung trong lần này; chỉ dùng để nêu khoảng trống. Ngày trong tên tệp, ngày máy tìm kiếm thu thập và ngày hiệu lực là ba việc khác nhau.

| Mã / đơn vị | Tài liệu, URL | Phạm vi và kết quả đủ dùng | Mức |
|---|---|---|---|
| S01 — ĐHQG Hà Nội, ĐH Công nghệ | [Yêu cầu trình bày luận văn thạc sĩ, Phụ lục 4][S01] | Nhóm ngôn ngữ; người Việt xếp tên nhưng hiển thị nguyên họ tên; người nước ngoài xếp họ; bài báo dùng `tr.`/`pp.`. URL thư mục 2017, không suy thành quy định toàn ĐHQGHN năm 2026. Nội dung phụ lục có trong chỉ mục; tải trực tiếp trả 403. | B |
| S02 — ĐHQG TP.HCM, ĐH Kinh tế–Luật | [SDH-TS12, hướng dẫn luận án tiến sĩ, phụ lục trích dẫn][S02] | Tác giả–năm; đầy đủ tên Việt, họ và chữ viết tắt tên ngoại; có hướng dẫn sách dịch, chương sách, văn bản pháp luật. Tài liệu tự dẫn APA 6 nhưng các mẫu đã bản địa hóa, không đồng nhất APA 7. | A |
| S03 — ĐH Bách khoa Hà Nội | [Quy định hình thức luận văn và mẫu tóm tắt, mẫu áp dụng từ 28/4/2023][S03] | Mục 1.4 yêu cầu danh mục theo thứ tự xuất hiện và chọn IEEE. Ảnh minh họa giao diện có APA không thay thế câu chỉ dẫn IEEE. Không lấy mẫu cũ xếp ABC làm mặc định HUST hiện nay. | A |
| S04 — ĐH Kinh tế quốc dân | [Quy chế thạc sĩ 2021, QĐ 1505 ngày 28/12/2021, mục 4.2–4.3 phụ lục trình bày][S04] | Tác giả–năm; danh mục thống nhất xếp họ; tên Việt đầy đủ, ngoại `Họ, chữ viết tắt`; mẫu dẫn trực tiếp không có `tr.`. Đọc trang PDF 79–85. Bản tiến sĩ được báo cáo trước dẫn không tải được; nguồn thay thế ở đây là **thạc sĩ**, không đánh tráo bậc học. | A |
| S05 — Học viện Tài chính | [Hướng dẫn luận văn, đề án, luận án 2022][S05] | `[18, tr. 45]`, nhiều nguồn tách ngoặc; nhóm ngôn ngữ, danh mục mẫu đánh `1.`. Đoạn mô tả xếp tên có lỗi chữ/mâu thuẫn, nên đối chiếu cả ví dụ; không sao chép máy móc câu lỗi. | A |
| S06 — ĐH Y Hà Nội | [Trang hướng dẫn trích dẫn sau đại học][S06a]; [Tạp chí Nghiên cứu Y học — hướng dẫn tác giả][S06] | Trang sau đại học có liên kết DOC nhưng tải lỗi; trang còn xuất hiện nội dung rác không liên quan. Tạp chí xác nhận AMA, thứ tự xuất hiện, tên Việt đầy đủ. **Chưa đủ chứng cứ để kết luận mọi luận án HMU phải dùng AMA hay Vancouver.** | C cho luận án; A cho tạp chí |
| S07 — Đại học Cần Thơ | [NXB ĐHCT, QĐ 06/QĐ.NXB ngày 19/9/2023][S07] | Mẫu xuất bản của **nhà xuất bản**: trích tên Việt, `và ctv.`/`et al.`, nhiều nguồn theo năm; danh mục dạng APA có `Tên, H. Đ.`. Không phải quy định thống nhất mọi luận văn CTU. | A |
| S07b — CTU, Bộ môn Ngữ văn | [Quy định luận văn/tiểu luận tốt nghiệp, ký 12/12/2025][S07b] | Có biến thể và ví dụ tên/họ chưa nhất quán với mô tả; củng cố nhu cầu ghi rõ đơn vị. Chưa đề nghị tạo preset từ các ví dụ mâu thuẫn. | A, cần giải thích |
| S08 — ĐH Sư phạm Hà Nội | [Hướng dẫn K20, Phụ lục 4][S08]; [mẫu khóa luận GDĐB 2021][S08b] | Tài liệu lịch sử sau đại học và tài liệu khoa cùng thể hiện nhóm ngôn ngữ, tên Việt nguyên dạng/xếp tên, ngoại xếp họ; sách và bài báo dùng kết cấu truyền thống. Trang K20 mang nội dung 2010, không coi ngày lập chỉ mục mới là năm quy định. | B |
| S09 — Đại học Huế, ĐH Khoa học | [Mẫu luận văn thạc sĩ KHXH, đường dẫn đăng 2021][S09] | Chỉ mục chính thức nêu ngoặc số riêng; xếp tên Việt, họ ngoại; sách/luận án gồm tác giả, năm, nhan đề, NXB, nơi. Mở PDF lỗi 502; chưa xác minh mọi chi tiết hoặc phạm vi toàn Đại học Huế. | B |
| S10 — Đại học Đà Nẵng | [QĐ 1636, Quy chế đào tạo tiến sĩ, phụ lục trình bày][S10] | `[15, tr. 314–315]`, nhiều nguồn tách ngoặc; hướng dẫn tài liệu trực tuyến. Câu “ABC họ tên” chưa đủ để tự suy ra cách xử lý tên kép hoặc mọi nhóm ngôn ngữ. | A |
| S11 — Học viện Chính trị quốc gia HCM | [QĐ 1486/QĐ-HVCT-HCQG ngày 30/6/2010, Điều 31][S11] | Điểm 10đ: ngoặc số có trang, nhiều nguồn tách ngoặc; khoản 6: ABC họ tên theo thông lệ quốc tế. Là quy định lịch sử; chưa xác nhận văn bản thay thế. Không dùng hướng dẫn Học viện Báo chí và Tuyên truyền thay cho HCMA. | B |
| S12 — ĐH Hồng Đức | [Chương trình tiến sĩ Khoa học cây trồng 2022, Phụ lục 2][S12] | Chia nhóm và xếp ABC, tên Việt/họ ngoại, mẫu `[1; tr 67-90]`. Khác preset hiện mang tên Hồng Đức theo thứ tự trích. Chứng minh nhãn đang quá rộng, chưa chứng minh tài liệu cũ của preset sai ở chính phạm vi của nó. | A |
| S13 — ĐH KHTN, ĐHQG TP.HCM | [Tệp hướng dẫn TLTK và đề án thạc sĩ từ khóa 2022][S13] | Đường dẫn DOC được báo cáo trước dùng cho biến thể IEEE tên Việt bỏ dấu. Công cụ lần này không đọc được DOC. Không xác nhận “mọi kiểu ĐH KHTN đều bỏ dấu” hoặc nhầm với ĐH KHTN Hà Nội. | C |
| S14 — Tạp chí Khoa học ĐHQGHN, chuyên san KHXH&NV | [Hướng dẫn tác giả][S14] | Đánh số theo lần xuất hiện; tên Việt có dấu; mẫu ngoại viết tắt tên trước họ. Yêu cầu dịch nhan đề tiếng Việt gắn với **bài viết bằng tiếng Anh**, không phải mọi bài. | A |
| S15 — VJOL | [Tạp chí HUPES][S15a]; [Tạp chí Kiểm nghiệm và An toàn thực phẩm][S15b] | Hai tạp chí có hướng dẫn riêng, lần lượt tác giả–năm và IEEE. VJOL là nền tảng đăng tạp chí, không phải tên một kiểu trích dẫn. | A/đoạn chỉ mục |
| S16 — Tạp chí Luật học, ĐH Luật Hà Nội | [Yêu cầu bài đăng, mục 2.6][S16] | Chỉ mục của PDF chính thức phân biệt `sđd` cho sách, `tlđd` cho tài liệu khác; cần giữ tên tác phẩm khi một tác giả có nhiều tác phẩm. PDF ảnh không trích xuất được toàn văn trong lần này. | B |
| S17 — Tạp chí khoa học ĐH An Giang | [Quy định bài viết][S17] | Có ký hiệu `k.n.` cho không có năm. Đây là bằng chứng một biến thể, không phải quy định chung toàn quốc. | B |
| S18 — Tạp chí ĐH Lao động–Xã hội | [Quy định gửi bài][S18] | Dùng `và nnk` trong trường hợp nhiều tác giả. Không thay toàn bộ `và cộng sự` ở những preset có hướng dẫn khác. | B |
| S19 — APA | [Book/ebook references][S19] | Mẫu tái xuất bản dùng cả năm gốc/năm bản đọc trong trích dẫn; trường edition là lần xuất bản. Dùng để kiểm tra phần APA, không áp đặt cho NEU. | A |
| S20 — MIT | [Hồ sơ luận văn Shannon][S20] | Hồ sơ chính thức ghi năm cấp luận văn 1940; bản quét còn có ngày ký 1937. **Không sửa fixture 1940 chỉ theo trí nhớ về năm công trình.** | A |
| L01 — Chính phủ | [Nghị định 13/2023/NĐ-CP, toàn văn][L01] | Căn cứ lịch sử cho khái niệm dữ liệu cá nhân, thông báo, đồng ý và chuyển ra nước ngoài. | A |
| L02 — Quốc hội | [Luật 91/2025/QH15, bản chính thức][L02]; [bản chữ để tra điều][L02b] | Ban hành 26/6/2025, hiệu lực 01/01/2026. Bản chính là PDF ảnh; đối chiếu Điều 9, 10, 19, 20 qua bản chữ thứ cấp, ghi rõ khác biệt nguồn. | A về văn bản/hiệu lực; bản chữ thứ cấp |
| L03 — Chính phủ | [Công báo số 18: Nghị định 356/2025/NĐ-CP][L03] | Đọc Điều 3 về dữ liệu cơ bản, Điều 42 trang Công báo 38: hiệu lực và việc NĐ13 hết hiệu lực. | A |
| L04 — Bộ GDĐT | [Thông tư 18/2021/TT-BGDĐT][L04] | Ngày ban hành 28/6/2021, hiệu lực 15/8/2021; xác minh fixture pháp luật, không lẫn hai ngày. | A |
| T01 — Crossref | [REST API: tips and tricks][T01] | Đối chiếu truy vấn thư mục và thông tin liên hệ; URL thực sự gửi vẫn xác định từ code HST. | A |
| T02 — NCBI | [E-utilities usage guidelines][T02] | Nguồn hướng dẫn chính thức; lần mở gặp kiểm tra trình duyệt. Route `esummary`, `tool`, `email` đã xác minh trong code, không dựa vào trang bị chặn. | C cho lần mở |
| T03 — arXiv | [API User’s Manual][T03] | API truy vấn ID và phản hồi Atom có trường summary; hỗ trợ phân biệt tải phản hồi với lưu tóm tắt. | A |
| T04 — Open Library | [Books API][T04] | `bibkeys`, `format=json`, `jscmd=data`; dịch vụ ISBN đang dùng duy nhất là Open Library. | A |

### Hạn chế của bằng chứng

Không có điều tra tỷ lệ áp dụng trên toàn bộ các trường, nên “phổ biến nhất” dưới đây là **đề xuất mặc định dựa trên các họ quy tắc lặp lại trong mẫu khảo sát**, không phải kết quả thống kê. Quy định của khoa, chương trình và khóa tuyển sinh có thể thay thế quy định cũ. Một nguồn chỉ nói về sách/bài báo không được coi là đã quy định web, văn bản pháp luật, sách dịch hoặc thiếu năm. Tài liệu mới hơn cũng không tự động có cùng phạm vi với tài liệu cũ.

<a id="quy-tac-thuc-te"></a>
## 3. Những quy tắc thực tế cần tách riêng

### 3.1. Cách dẫn và cách xếp danh mục là hai trục độc lập

| Họ quy tắc | Dẫn trong bài | Danh mục | Hiển thị tên |
|---|---|---|---|
| Luận văn truyền thống: UET/HVTC/HNUE, một số hướng dẫn Huế | `[1]`; có vị trí `[1, tr. 15]`; HVTC tách `[1], [3]` | Thường chia ngôn ngữ, tiếng Việt trước; Việt xếp tên, ngoại xếp họ | Họ tên Việt đầy đủ, giữ nguyên thứ tự; cơ quan là tác giả tập thể; hình thức viết tắt ngoại theo mẫu đơn vị. [S01], [S05], [S08], [S09] |
| Kỹ thuật theo IEEE: HUST 2023 | Ngoặc số | Lần xuất hiện, không xếp lại theo ABC | Dùng quy tắc IEEE và điều chỉnh tên Việt nếu hướng dẫn cho phép. [S03] |
| Kinh tế: NEU/UEL | `(Nguyễn Văn A, 2020)`; hai tác giả dùng `&`; từ ba tác giả có biến thể `& cộng sự` | NEU: một danh mục, xếp họ; không chia ngôn ngữ | Việt đầy đủ; ngoại `Family, Initials`. [S02], [S04] |
| NXB CTU 2023 | `(Bình, 2010)`; nhiều nguồn ưu tiên năm | ABC; Việt theo tên, ngoại theo họ | Việt `Bình, T. V.`; ngoại `Smith, A.`. [S07] |
| Y học | Tạp chí NCYH yêu cầu AMA; không đủ nguồn để gán toàn bộ luận án HMU | Theo lần xuất hiện | Giữ tên Việt theo hướng dẫn tạp chí. [S06] |
| Chú thích pháp lý | Số chú thích dẫn xuống chân trang; lần đầu đầy đủ, lần sau rút gọn | Phải quy định riêng nếu có danh mục cuối bài | `sđd` và `tlđd` theo loại tài liệu; không đồng nhất với “ngay chú thích trước”. [S16] |

### 3.2. Trường thông tin, dấu câu và ngoại lệ

Các khuôn sau tổng hợp từ nhiều nguồn; đó là cách phân loại để thiết kế engine, **không phải một khuôn bắt buộc áp cho mọi trường**.

| Loại | Kết cấu Việt truyền thống / kinh tế | Biến thể cần giữ |
|---|---|---|
| Sách | Tác giả (năm), *Nhan đề*, lần xuất bản nếu có, NXB, nơi xuất bản. | APA/CTU dùng dấu chấm và không bắt buộc nơi xuất bản; IEEE đặt năm về cuối. [S01], [S02], [S04], [S07], [S19] |
| Bài tạp chí | Tác giả (năm), “Nhan đề bài”, *Tên tạp chí*, tập (số), tr. đầu–cuối. | NEU dùng nháy đơn và trang không nhãn; CTU/APA in nghiêng cả tập, nhan đề bài không ngoặc; y học có `năm;tập(số):trang`. [S01], [S04], [S07], [S06] |
| Luận văn/luận án | Tác giả (năm), *Nhan đề*, loại văn bằng, cơ sở đào tạo, địa điểm nếu hướng dẫn yêu cầu. | CTU đặt loại luận văn trong ngoặc đơn rồi tên trường; không mặc nhiên dùng ngoặc vuông APA cho CTU. [S02], [S04], [S07] |
| Bài hội nghị đã xuất bản | Tác giả (năm), nhan đề bài, *Tên kỷ yếu*, đơn vị xuất bản, nơi, khoảng trang; thêm chủ biên nếu có. | Phải phân biệt bài trong kỷ yếu với tham luận chưa xuất bản: trường hợp sau cần tên hội nghị, đơn vị tổ chức, thời gian diễn ra. [S01], [S04], [S07] |
| Web | Tác giả/cơ quan (năm nếu có), *Nhan đề*, URL; ngày truy cập khi mẫu yêu cầu hoặc nội dung biến động. | NEU bọc URL bằng `[...]`; UEL dùng `<...>`; CTU không đặt dấu chấm sau DOI/URL. Không suy ra năm từ copyright toàn website. [S02], [S04], [S07] |
| Luật, nghị định, thông tư | Cơ quan ban hành (năm), *Loại + số/ký hiệu + tên/trích yếu*, ngày ban hành; URL chính thức nếu dùng bản trực tuyến. | Định vị bằng điều/khoản/điểm hữu ích hơn số trang PDF. Mẫu học thuật NEU/UEL khác cách viết căn cứ của một văn bản hành chính. [S02], [S04], [L04] |
| Sách dịch | Tác giả gốc vẫn là tác giả; ghi người dịch và bản dịch đã dùng. | NEU: `dịch bởi`; UEL: `do … dịch`; APA có năm gốc/năm bản đọc trong dẫn. Không đổi người dịch thành tác giả hoặc xếp nhóm theo quốc tịch tác giả thay vì ngôn ngữ bản đọc. [S02], [S04], [S19] |

`và cộng sự`, `& cộng sự`, `và ctv.`, `và nnk`, `et al.` là các biến thể có nguồn; ngưỡng rút gọn trong bài và ngưỡng rút gọn danh mục phải tách riêng. `không năm` là lựa chọn Việt hóa dễ hiểu; `k.n.` có bằng chứng sử dụng, còn `n.d.` dành cho mẫu tiếng Anh. Chưa có bằng chứng một dạng thiếu năm được mọi trường bắt buộc. [S04], [S07], [S17], [S18]

Ngày `07 tháng 5 năm 2009` có trong ví dụ pháp luật NEU; ngày `7/5/2009` có thể dùng ở trường ngày truy cập của mẫu khác. Không nên lấy quy tắc thể thức hành chính để ép mọi ngày trích dẫn. `tr.` thông dụng cho trang trong mẫu Việt; `trang` xuất hiện trong chương sách CTU; `pp.` thuộc mẫu tiếng Anh. Ngày ban hành, ngày có hiệu lực, năm xuất bản bản dịch và ngày truy cập phải được lưu riêng. [S04], [S07], [S10], [L04]

<a id="sai-lech"></a>
## 4. Kiểm kê toàn bộ kiểu, preset và golden

Trong hai bảng dưới, tên golden tương đối với `/home/wt-citations-engine/tests/fixtures/citations/golden/`; JSON tương ứng nằm ở `data/citation/styles/`. `__` trong tên golden tương ứng `@preset`; `--en` là ngôn ngữ tài liệu tiếng Anh. Ký hiệu `*...*` và `^...^` trong golden lần lượt biểu thị in nghiêng và số trên, không phải ký tự sẽ in vào luận văn.

| Golden đã đọc và dựng lại | Quy tắc hiện có / nhận xét | Mục cần xem |
|---|---|---|
| `vn-so.txt` | Đánh số, danh mục ABC theo nhóm; tên Việt đầy đủ/xếp tên; nhiều nguồn gộp ngoặc. Phù hợp họ truyền thống, chưa tương đương từng trường. | M01, M22; đề xuất mặc định ở §5 |
| `vn-so__tung-ngoac.txt` | Preset HVTC tách ngoặc, không nén dãy; hướng chính đúng. Nhãn danh mục khác mẫu HVTC. | M01, M10 |
| `vn-so__thu-tu-trich.txt` | Preset Hồng Đức theo lần xuất hiện, không nhóm, không nhãn trang. Không thể gắn tên toàn trường. | M01, M17 |
| `vn-so__khong-nhom.txt` | Một danh mục nhưng vẫn xếp tên Việt, khác NEU xếp họ; là biến thể kỹ thuật hợp lệ, không nên gán NEU. | M01 |
| `vn-tac-gia-nam.txt` | Tác giả–năm, nhóm ngôn ngữ/xếp tên theo quyết định sản phẩm. Không phải nguyên mẫu NEU/UEL. | M01, M02, M22 |
| `vn-tac-gia-nam__mot-danh-muc-theo-ho.txt` | Đúng hướng xếp họ/không nhóm; kết cấu còn khác NEU và UEL. | M01, M02, M11–M15 |
| `vn-tac-gia-nam__et-al.txt` | Phân biệt thuật ngữ ngoại `et al.` đúng ý nghĩa preset; vẫn kế thừa nhóm/xếp tên. | M01, M02, M22 |
| `apa-7.txt` | APA Việt hóa, tên Việt đầy đủ theo lựa chọn đã có; không tự coi lựa chọn này là lỗi. | M01, M03 |
| `apa-7__dao-ten-viet.txt` | Đúng ý tưởng tên Việt đảo/rút gọn; kế thừa APA chưa đủ thành mẫu NXB CTU. | M01, M03–M09 |
| `apa-7--en.txt` | Đã chuyển thuật ngữ sang tiếng Anh; không có lỗi “tái bản” của locale Việt. Tên Việt đầy đủ là quyết định hiện hữu. | M03 |
| `ieee.txt` | Theo lần xuất hiện, ngoặc số riêng; giữ tên Việt đầy đủ. Là nền phù hợp hướng dẫn HUST 2023. | M01; chưa thấy lệch riêng với họ quy tắc HUST đã xác minh |
| `ieee__ten-viet-bo-dau.txt` | Bỏ dấu, dùng chữ viết tắt trước họ đúng cấu hình. Chưa tái xác minh DOC HCMUS. | M01; không chứng nhận chuẩn toàn ĐH KHTN |
| `vancouver.txt` | Theo lần xuất hiện, trang rút gọn, sáu tác giả trước cộng sự. Không dùng để thay AMA khi tạp chí yêu cầu AMA. | M01, M21 |
| `ama-11.txt` | Theo lần xuất hiện, chỉ số trên, ba tác giả trước cộng sự khi vượt ngưỡng cấu hình. | M01, M21; phù hợp họ yêu cầu TCNCYH, chưa kiểm chứng toàn bộ AMA Manual |
| `harvard.txt` | Một danh mục theo họ, tác giả–năm; nhãn “Harvard” cần ghi rõ biến thể, không đồng nghĩa NEU. | M01, M02, M21 |
| `chicago-tac-gia-nam.txt` | Tác giả–năm không dấu phẩy trước năm, tên ngoại đầy đủ; có người dịch. | M01, M02 |
| `chicago-chu-thich.txt` | Rút gọn bằng tên tác phẩm nên hai sách cùng tác giả còn phân biệt được. | M01; không áp lỗi Sđd của preset lên kiểu gốc |
| `chicago-chu-thich__chu-thich-viet-nam.txt` | Mất tên tác phẩm trong lần dẫn lại, dùng Sđd theo tiếng Việt và Tlđd theo vị trí liền trước. | M01, M18–M20 |
| `mla-9.txt` | Tác giả–trang; giữ nhan đề để phân biệt hai sách cùng tác giả; có người dịch. Không ép thêm năm như tác giả–năm. | M01 |
| `iso-690-so.txt` | Theo lần xuất hiện; viết hoa họ; thiếu người dịch dù dữ liệu có. Không phải mẫu truyền thống Việt chỉ vì có số. | M01, M21 |
| `iso-690-tac-gia-nam.txt` | Một danh mục theo họ, tác giả–năm; viết hoa họ. | M01, M02, M21 |

Đã đối chiếu cả 21 mục đơn lẻ, các cụm nhiều nguồn, khoảng số, trang, dẫn lại, dẫn trong câu, cùng tác giả/cùng năm, ẩn tác giả và tiền tố của mỗi tệp. Những hàng không có lỗi đặc thù không mang nghĩa “đạt toàn bộ APA/AMA/Chicago/MLA/ISO”; phạm vi chính là quy tắc tiếng Việt và các tuyên bố về preset trường.

### 4.1. Bảng sai lệch cụ thể

**Lỗi**: mâu thuẫn nguồn áp dụng hoặc mất khả năng nhận diện. **Theo preset**: chỉ sửa trong preset có nguồn đó. **Đề xuất**: lựa chọn cải thiện, không khẳng định chuẩn hiện tại sai. Các đoạn có dấu `…` là trích phần liên quan từ chính golden, không phải một đầu ra đầy đủ mới.

| Mã / mức | Tệp, mục | Hiện tại → đề xuất | Căn cứ |
|---|---|---|---|
| M01 — lỗi ngữ nghĩa | 20 golden tài liệu tiếng Việt, `vi-book`; thêm `en-murray` ở những kiểu đang dùng term Việt; `citation_terms.py`, term `edition` | `Tái bản lần thứ 2` / `tái bản lần thứ 7` → `Xuất bản lần thứ 2` / `xuất bản lần thứ 7`, giữ hoa/thường và vị trí theo layout. `edition=2` là lần xuất bản thứ hai, không chứng minh là tái bản lần thứ hai. Không đổi các chuỗi `2nd ed.`/`7th ed.` đã đúng. | [S04], [S19] |
| M02 — đề xuất nhất quán thứ tự | Ba `vn-tac-gia-nam*.txt`, `harvard.txt`, `chicago-tac-gia-nam.txt`, `iso-690-tac-gia-nam.txt`, cụm `same-year` | `(Trần Văn Bình, 2010b, 2010a)` → `(Trần Văn Bình, 2010a, 2010b)`; với Chicago/ISO giữ việc không có dấu phẩy sau tên. Nên sắp xếp năm/hậu tố trong nhóm cùng tác giả trước khi gộp, không đổi thứ tự mọi cụm theo một quy tắc chưa chọn. | Năm/hậu tố theo danh mục [S04]; đối chứng thứ tự tăng ở [S07]; đây là đề xuất dùng chung, không tuyên bố cả sáu manual có cùng câu lệnh |
| M03 — lỗi APA | `apa-7.txt`, `apa-7--en.txt`, `apa-7__dao-ten-viet.txt`, `c-vi-translated` | `(Smith, 1997)` → `(Smith, 1776/1997)`. Danh mục hiện đã in năm gốc 1776; phần dẫn lại bỏ mất thông tin này. | [S19] |
| M04 — lỗi preset CTU | `apa-7__dao-ten-viet.txt`, `c-en-lecun`, `c-en-vaswani` và các cụm chứa chúng | `(LeCun và ctv., 2015)` → `(LeCun et al., 2015)`; tương tự Vaswani. `etAlTerm.other` đúng nhưng bị `termLanguage=document` làm vô hiệu trong tài liệu tiếng Việt. | [S07] |
| M05 — lỗi preset CTU | Cùng tệp, `multi`, `range` | `multi`: `(An & Ân, 2015; Bình, 2010b; Khai và ctv., 2021; LeCun và ctv., 2015)` → `(Bình, 2010b; An & Ân, 2015; LeCun et al., 2015; Khai và ctv., 2021)`. `range`: thứ tự Krugman–LeCun–Vaswani–Watson → Watson 1953; Krugman 2009; LeCun 2015; Vaswani 2017. | [S07] |
| M06 — theo preset CTU | Cùng tệp, thư mục `vi-chapter`, `vi-conf` | `Trong Hoa, L. T. (chủ biên), … (tr. 25–48)` → `Trong L. T. Hoa (Chủ biên). … (trang 25–48)` theo ví dụ chương sách. Bài kỷ yếu đổi `(tr. 177–184)` → `(trang 177–184)`. Cần cấu hình tên chủ biên riêng với tên tác giả chính. | [S07] |
| M07 — lỗi preset CTU | Cùng tệp, `vi-thesis`, `en-shannon` | `*Nhan đề* [Luận án Tiến sĩ Kinh tế, Trường Đại học Kinh tế Quốc dân].` → `*Nhan đề* (Luận án Tiến sĩ Kinh tế). Trường Đại học Kinh tế Quốc dân.`; tương tự `(Master's thesis). Massachusetts Institute of Technology.` | [S07] |
| M08 — lỗi preset CTU | Cùng tệp, `en-meltzer`, `en-vaswani`, `en-murray` | `Trong B. Vogelstein & K. W. Kinzler (chủ biên), … (tr. 93–113)` → `In B. Vogelstein & K. W. Kinzler (Eds.), … (pp. 93–113)`; `Trong … (tr. 5998–6008)` → `In … (pp. 5998–6008)`; `(tái bản lần thứ 7)` → `(7th ed.)` cho nguồn Anh trong preset này. | [S07]; không đổi chính sách locale của các kiểu quốc tế khác |
| M09 — theo preset CTU | Cùng tệp, thư mục `en-who` | `World Health Organization. (2023, ngày 16 tháng 3). *Hypertension*. WHO fact sheets. URL` → `World Health Organization. (2023). *Hypertension*. WHO fact sheets. URL`, theo khuôn web chỉ năm của NXB; không áp thay đổi này cho APA gốc. | [S07] |
| M10 — theo preset HVTC | `vn-so__tung-ngoac.txt`, nhãn của 21 mục thư mục; JSON preset `tung-ngoac` | `[1] Lê Văn An, Phạm Thị Ân …` → `1. Lê Văn An, Phạm Thị Ân …`; tương tự các số còn lại. Ngoặc dẫn trong bài vẫn giữ nguyên. | Mẫu danh mục [S05] |
| M11 — lỗi preset NEU | `vn-tac-gia-nam__mot-danh-muc-theo-ho.txt`, `vi-chapter` | `…, trong Lê Thị Hoa (chủ biên), *Giáo trình ngân hàng thương mại*, …` → `…, trong *Giáo trình ngân hàng thương mại*, Lê Thị Hoa (chủ biên), …`. | [S04], mục 4.3.2.1d |
| M12 — theo preset UEL riêng | Cùng tệp, `vi-chapter` | Cùng đoạn hiện tại ở M11 → `…, trong *Giáo trình ngân hàng thương mại*//Lê Thị Hoa (chủ biên), …` nếu tái hiện sát mẫu UEL. Khác biệt này là lý do tách NEU và UEL, không tìm một chuỗi thay chung. | [S02] |
| M13 — theo preset NEU/UEL | Cùng tệp, `locator-vi`, `locator` | `(Trần Văn Bình, 2010b, tr. 15)` → `(Trần Văn Bình, 2010b, 15)`; tương tự bỏ nhãn `tr.` trước `437–438`. Không bỏ nhãn trong `vn-so`. | [S02], [S04] |
| M14 — theo preset NEU | Cùng tệp, `en-nodate` và `en-who` | `from <https://docs.python.org/3/tutorial/>` → `from [https://docs.python.org/3/tutorial/]`; URL WHO tương tự. Giữ khác biệt URL ngoặc nhọn ở UEL. | [S04], mục 4.3.2.4; [S02] |
| M15 — theo preset UEL | Cùng tệp, `vi-translated` | `dịch bởi Nguyễn Văn An` → `do Nguyễn Văn An dịch`. Mẫu NEU giữ `dịch bởi`; không sửa term toàn cục theo UEL. | [S02], [S04] |
| M16 — nhãn/provenance | `vn-tac-gia-nam.json`, tên và `source`; golden gốc có `== Tiếng Việt`, bắt đầu `Lê Văn An …` | Nếu chọn NEU: bỏ nhóm, đầu danh mục là `Bộ Giáo dục và Đào tạo …` như preset theo họ, kèm M11/M13/M14. Nếu giữ mặc định đã được chủ sản phẩm chọn: giữ đầu ra, đổi mô tả thành **mẫu HST tổng hợp**, không nhận là mẫu NEU/UEL nguyên bản. | [S04]; quyết định chủ sản phẩm trong JSON |
| M17 — phạm vi preset Hồng Đức | `vn-so__thu-tu-trich.txt`, `c-vi-book`, `locator-vi`, danh mục | Hiện `[1]`, `[1, 15]`, không nhóm. Nếu mục tiêu là chương trình Khoa học cây trồng [S12], phải xếp lại theo nhóm/ABC và dùng dạng `[n; tr 15]`; không giữ số 1 sau khi đổi cách xếp. Với bộ mẫu và cùng phép xếp hiện có, `vi-book` sẽ thành số 3. Không âm thầm ghi đè biến thể theo thứ tự trích. | [S12]; tài liệu cũ của preset chưa tái xác minh |
| M18 — lỗi nhận diện nghiêm trọng | `chicago-chu-thich__chu-thich-viet-nam.txt`, `same-year`, và các lần rút gọn của Bình | `Trần Văn Bình, Sđd; Trần Văn Bình, Sđd.` → `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd; Trần Văn Bình, *Kinh tế học vi mô*, sđd.`; thêm trang riêng nếu người dùng có cung cấp. Không được để hai tác phẩm thành hai chuỗi giống nhau. | [S16] |
| M19 — lỗi loại tài liệu | Cùng tệp, `narrative`, `prefixed`, phần bài báo trong `multi` | `Nguyễn Thị Minh Khai và cộng sự, Sđd.` → `Nguyễn Thị Minh Khai và cộng sự, tlđd.`; `xem Đặng Thu Trang, Sđd, chương 3.` → `xem Đặng Thu Trang, tlđd, chương 3.`. Chọn sách/tài liệu theo loại, không chỉ theo ngôn ngữ. | [S16] |
| M20 — lỗi ngữ nghĩa Tlđd | Cùng tệp, `same-again` | `Tlđd, tr. 16.` → `Trần Văn Bình, *Kinh tế học vĩ mô*, sđd, tr. 16.` trong preset theo [S16]. Quy tắc tài liệu dẫn lại không đồng nghĩa `ibid`; viết tắt sách/tài liệu cũng không phụ thuộc hai chú thích có liền nhau hay không. | [S16] |
| M21 — đề xuất bảo toàn thông tin | `vancouver.txt`, `ama-11.txt`, `harvard.txt`, `iso-690-so.txt`, `iso-690-tac-gia-nam.txt`, `vi-translated` | Năm layout bỏ `translator` có sẵn. Ví dụ Vancouver: `Smith A. Của cải của các dân tộc. Hà Nội: Giáo dục; 1997.` → `Smith A. Của cải của các dân tộc. Nguyễn Văn An, người dịch. Hà Nội: Giáo dục; 1997.` Với Harvard/ISO/AMA bổ sung người dịch đúng vị trí riêng của kiểu sau khi kiểm tra manual. Không lấy dấu câu NEU áp hàng loạt. | Nhu cầu nhận diện bản dịch từ [S02], [S04]; **đề xuất**, chưa kết luận năm chuẩn quốc tế đều bắt buộc cùng cách ghi |
| M22 — đề xuất nhất quán thiếu năm | Ba golden `vn-tac-gia-nam*.txt`, `c-en-nodate` và thư mục `en-nodate` | Dẫn `(Python Software Foundation, không năm)` nhưng thư mục `(n.d.)`. Nếu chọn thuật ngữ theo nguồn: dẫn → `(Python Software Foundation, n.d.)`; nếu chọn locale tài liệu: thư mục → `(không năm)`. Chốt một quy tắc; không coi khác ngôn ngữ là mất dữ liệu. | Có biến thể [S17]; nguyên nhân từ `_year()` dùng locale tài liệu trong khi thư mục dùng locale nguồn |

### 4.2. Những điều không nên sửa vì một nhận xét trừu tượng

- **Shannon 1940:** giữ fixture; hồ sơ MIT xác nhận năm này. Ngày ký 1937 không đủ lý do đổi năm cấp luận văn. [S20]
- **Thông tư 18/2021:** năm, số và ngày ban hành trong fixture đúng; các kiểu `vn-*` đã in ngày 28/6/2021. Vấn đề còn thiếu là độ phủ Luật/Nghị định và định vị điều/khoản, không phải đổi ngày thành ngày hiệu lực. [L04]
- **Tên Việt đầy đủ trong APA/IEEE/AMA:** là quyết định bản địa hóa đã có. Chỉ cung cấp biến thể khi hướng dẫn cơ sở yêu cầu; không rút gọn tên hàng loạt để đạt hình thức quốc tế.
- **Trang `tr.` trong dẫn của nguồn tiếng Anh:** có thể hợp lệ khi ngôn ngữ bài viết là tiếng Việt. Chỉ M08 yêu cầu thay vì nguồn NXB CTU có ví dụ tiếng Anh cụ thể; không mở rộng thành lỗi toàn engine.
- **Không nhóm ≠ theo họ; đánh số ≠ thứ tự xuất hiện.** Không dùng một tùy chọn làm đại diện cho hai trục khác nhau.

### 4.3. Khoảng trống kiểm chứng cần bổ sung ở lần triển khai

Hiện có Thông tư nhưng chưa có Luật/Nghị định; thiếu tài liệu tiếng Việt không năm; thiếu dẫn trong câu với hai tác giả, tên kép Việt hoặc tác giả trùng tên gọi, hai tác giả ngoại trùng họ; thiếu sách dịch trong từng kiểu bị mất translator; thiếu bài báo/luận án dẫn lặp liền nhau và không liền nhau để phân biệt Sđd/Tlđd; thiếu ngày `07 tháng 5` để kiểm tra cách đệm số; thiếu tham luận chưa xuất bản so với bài trong kỷ yếu.

`LOCATOR_LABELS` hiện có `page`, `chapter`, `section`, `paragraph`… nhưng không có `article`/`clause` theo nghĩa điều/khoản; nhãn không được hỗ trợ bị rơi về `page`. Vì vậy không được hứa người dùng chọn “Điều 5” nếu thực tế thành `tr. 5`. Có thể trước mắt viết locator tự do với nhãn thích hợp, nhưng giải pháp bền vững là định nghĩa hợp đồng điều/khoản/điểm và kiểm chứng riêng, không lạm dụng `section=mục`.

<a id="mac-dinh"></a>
## 5. Hai mặc định tiếng Việt đề xuất

### 5.1. Mặc định đánh số: “Việt Nam — đánh số, danh mục theo tên và ngôn ngữ”

Đề nghị giữ họ quy tắc truyền thống hiện có: tiếng Việt trước, sau đó các ngôn ngữ đã cấu hình; đánh số liên tục qua các nhóm; tên Việt đầy đủ, xếp tên gọi, rồi dùng phần tên còn lại để phá hòa; ngoại xếp họ. Sách dịch tiếng Việt nằm trong nhóm tiếng Việt, vẫn do tác giả gốc đứng tên. Tác giả cơ quan là tên cơ quan nguyên khối. Việc xác định người Việt không nên chỉ dựa vào ngôn ngữ tài liệu; cần giữ metadata tên và cho người dùng sửa khi không rõ.

Với tài liệu mới chưa có yêu cầu cơ sở, **đề nghị lựa chọn tách ngoặc, không nén số**: `[1], [3], [7]`, và `[1, tr. 15]`. Đây là lựa chọn thận trọng được nhiều hướng dẫn khảo sát dùng, gồm HVTC, Đà Nẵng, HCMA và Huế. Dạng gộp `[1, 3, 7]` vẫn là preset hợp lệ. Nếu đổi mặc định giao diện, chỉ áp cho tài liệu mới; không đổi tài liệu đã chọn `vn-so` mà không báo người dùng. [S05], [S09], [S10], [S11]

Định dạng đề xuất của HST: danh mục nhãn `1.`, tác giả (năm), nhan đề và dữ liệu xuất bản theo bảng §3.2; `tr.` cho tài liệu Việt, `pp.` cho mẫu ngoại phù hợp; khoảng trang đầy đủ `512–520`; không rút gọn tác giả trong danh mục mặc định. Tên ngoại có thể chuẩn hóa hiển thị `Family, I. I.` trong mẫu tổng hợp, nhưng preset truyền thống đang dùng `Family I.I.` được giữ nếu có nguồn. Đây là quyết định trình bày đề xuất, không là sửa lỗi bắt buộc ở mọi golden.

### 5.2. Mặc định tác giả–năm: “Việt Nam — tác giả–năm, tên Việt đầy đủ”

Mặc định đang được chấp thuận giữ nhóm ngôn ngữ/xếp tên. Cần mô tả rõ đây là **mẫu tổng hợp của HST**. Với người dùng NEU hoặc UEL, chọn preset danh mục thống nhất theo họ; không gọi hai phương án này tương đương.

Quy tắc đề xuất cho mẫu tổng hợp: `(Nguyễn Văn A, 2020)`, `(Nguyễn Văn A & Lê Văn B, 2020)`, từ ba tác giả dùng `(Nguyễn Văn A và cộng sự, 2020)`; trong câu dùng `Nguyễn Văn A và Lê Văn B (2020)`. Nguồn ngoại dùng họ và `et al.` nếu chọn quy tắc theo nguồn. Định vị `(Nguyễn Văn A, 2020, tr. 15)`; riêng NEU/UEL dùng trang không nhãn. Danh mục ghi đầy đủ tác giả; cùng tác giả xếp năm tăng, cùng năm phân biệt a/b theo danh mục. Chọn một quy tắc thiếu năm nhất quán giữa dẫn và danh mục.

Nếu chủ sản phẩm muốn ưu tiên tương thích nhóm kinh tế thay vì quyết định hiện tại, phương án cụ thể là chọn preset NEU làm mặc định giao diện cho tài liệu mới. Lợi ích: gần nguồn có hướng dẫn đầy đủ theo loại tài liệu. Đánh đổi: tên Việt chuyển từ xếp tên sang xếp họ, bỏ nhóm ngôn ngữ. **Báo cáo này không coi đó là quyết định đã được chấp thuận.**

### 5.3. Mẫu thư mục tổng hợp và văn bản pháp luật

Các ví dụ sau là **đầu ra HST đề xuất trên dữ liệu mẫu sẵn có**, không phải bản chép ví dụ của trường hoặc xác nhận rằng các tài liệu giả định trong fixture tồn tại:

| Loại | Mẫu đề xuất |
|---|---|
| Sách | Trần Văn Bình (2010), *Kinh tế học vĩ mô*, xuất bản lần thứ 2, Nxb Giáo dục Việt Nam, Hà Nội. |
| Bài báo | Nguyễn Thị Minh Khai, Hoàng Văn Đào và Vũ Thị Hà (2021), “Ảnh hưởng của biến đổi khí hậu đến năng suất lúa”, *Tạp chí Khoa học Nông nghiệp*, 19(4), tr. 512–520. |
| Luận án | Đặng Thu Trang (2019), *Nghiên cứu tác động của tín dụng vi mô đến thu nhập hộ nông dân*, Luận án Tiến sĩ Kinh tế, Trường Đại học Kinh tế Quốc dân, Hà Nội. |
| Bài trong kỷ yếu | Bùi Quang Huy (2020), “Ứng dụng học sâu trong nhận dạng chữ viết tay tiếng Việt”, *Kỷ yếu Hội thảo Quốc gia về Công nghệ thông tin*, Trường Đại học Bách khoa, Đà Nẵng, tr. 177–184. |
| Web thiếu năm | Python Software Foundation (không năm), *The Python tutorial*, Python documentation, truy cập ngày 10 tháng 01 năm 2024, https://docs.python.org/3/tutorial/ — nếu chọn locale tài liệu; preset theo ngôn ngữ nguồn dùng `n.d.` và thuật ngữ Anh nhất quán. |
| Sách dịch | Smith, A. (1997), *Của cải của các dân tộc*, dịch bởi Nguyễn Văn An, Nxb Giáo dục, Hà Nội (Sách gốc xuất bản năm 1776). |

Đối với pháp luật, không để số/ký hiệu chỉ là phần tự do của nhan đề nếu sau này cần kiểm tra trùng và định vị. Giữ riêng cơ quan, loại, số, tên, ngày ban hành, ngày hiệu lực, URL và trạng thái văn bản. Dùng năm/ngày của chính văn bản đang trích; không thay văn bản lịch sử bằng văn bản hiện hành khi nghiên cứu diễn biến pháp luật.

Ví dụ định danh đã đối chiếu nguồn chính thức, dấu câu là đề xuất HST:

- Quốc hội (2025), *Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15*, ban hành ngày 26 tháng 6 năm 2025. [L02]
- Chính phủ (2025), *Nghị định số 356/2025/NĐ-CP quy định chi tiết một số điều và biện pháp thi hành Luật Bảo vệ dữ liệu cá nhân*, ban hành ngày 31 tháng 12 năm 2025. [L03]
- Bộ Giáo dục và Đào tạo (2021), *Thông tư số 18/2021/TT-BGDĐT ban hành Quy chế tuyển sinh và đào tạo trình độ tiến sĩ*, ban hành ngày 28 tháng 6 năm 2021. [L04]

Dẫn cụ thể có thể là `[n, Điều 9, khoản 2]` hoặc `(Quốc hội, 2025, Điều 9, khoản 2)` trong mẫu HST; đây là **đề xuất hỗ trợ locator pháp luật**, chưa phải khả năng hiện có đã kiểm chứng của engine. Không ghi người ký thay cơ quan ban hành. URL dùng bản Công báo/cơ quan ban hành; bản hợp nhất cần định danh riêng khi đó là bản thực sự được đọc.

<a id="preset"></a>
## 6. Đề xuất điều chỉnh và bổ sung preset

| Ưu tiên | Preset hiện có / đề xuất | Hành động cụ thể |
|---|---|---|
| Cao | `apa-7@dao-ten-viet` | Đổi tên hiển thị thành **NXB Đại học Cần Thơ — hướng dẫn 2023**; sửa M04–M09. Cần lựa chọn sắp cụm theo năm rồi tên; boolean `citeSort` hiện chỉ bật phép xếp theo tác giả nên chưa đủ. Cần layout thesis/chapter riêng, không chỉ sửa tên. |
| Cao | `chicago-chu-thich@chu-thich-viet-nam` | Sửa M18–M20 trước khi giới thiệu là chú thích Việt Nam. Tốt hơn có kiểu/preset **Chú thích Việt — theo Tạp chí Luật học, phiên bản nguồn cụ thể**, với quy tắc lần đầu và dẫn lại được xác minh. Giữ Chicago gốc độc lập. |
| Cao | `vn-tac-gia-nam@mot-danh-muc-theo-ho` | Giữ biến thể kỹ thuật chung; tách hai preset **NEU — thạc sĩ/đề án 2021** và **UEL — theo phụ lục SDH-TS12**. Áp M11–M15 tương ứng, ghi rõ khác biệt thay vì chung một nhãn NEU/UEL. |
| Cao | `vn-so@thu-tu-trich` | Giữ hành vi dưới tên mô tả **Đánh số theo lần xuất hiện**; chỉ giữ nhãn Hồng Đức nếu xác định lại đúng tài liệu/bậc học/khóa. Chưa thay bằng [S12] vì hai nguồn có thể khác phạm vi. |
| Vừa | `vn-so@tung-ngoac` | Bổ sung nhãn danh mục `1.` cho bản sát HVTC; tên **HVTC — hướng dẫn 2022** và nguồn đầy đủ. Có thể thêm alias theo đơn vị khác chỉ sau khi đối chiếu toàn bộ layout, không chỉ ngoặc số. |
| Vừa | `ieee@ten-viet-bo-dau` | Tên mô tả rõ hành vi; nhãn cơ sở phải là **ĐH KHTN, ĐHQG TP.HCM — biến thể IEEE**. Để trạng thái chưa xác minh lại DOC; không bật bỏ dấu mặc định cho toàn bộ tên Việt. |
| Vừa | `vn-so@khong-nhom`, `vn-tac-gia-nam@et-al` | Giữ là biến thể chức năng, mô tả những gì vẫn kế thừa; không gán tên trường khi chưa có nguồn đủ. |
| Vừa | HUST 2023 | Bổ sung lựa chọn **HUST — luận văn, hướng dẫn 2023 (IEEE)** dựa trên `ieee`; cần xác minh chi tiết tên và các loại tài liệu trước khi tuyên bố khớp hoàn toàn. |
| Vừa | VNU Journal KHXH&NV | Tạo preset theo chuyên san, không chỉ đổi nhãn IEEE: mẫu có thứ tự trường riêng. Có tùy chọn dịch nhan đề cho bài tiếng Anh; không tự dịch hoặc bịa bản dịch. [S14] |
| Vừa | TCNCYH | Preset **Tạp chí Nghiên cứu Y học — AMA** từ `ama-11`, kèm phiên bản hướng dẫn và kiểm tra tên tạp chí viết tắt. Không đặt tên “mọi luận án ĐH Y Hà Nội”. |
| Sau xác minh | UET/HNUE/Huế/Đà Nẵng/HCMA/Hồng Đức chương trình cụ thể | Tạo preset có phiên bản khi nguồn hiện hành được xác nhận; tận dụng `vn-so` nhưng không coi mọi mẫu truyền thống đồng nhất về dấu câu, nhãn và nhóm. |

Mỗi preset cần provenance đọc được: URL chính thức, cơ quan/khoa, loại tài liệu và khóa áp dụng, ngày/số văn bản nếu có, trang/mục, ngày kiểm tra và ghi chú ngoại lệ. `source` chỉ là tên tài liệu hiện nay không đủ để người dùng tự đối chiếu. Không cần nhân bản 12 layout chỉ để đổi tên trường; nhưng các khác biệt CTU/NEU/UEL không thể giải quyết chỉ bằng nhãn.

Thứ tự thực hiện hợp lý: sửa lỗi nhận diện chú thích và CTU; sửa edition/APA năm gốc; tách NEU/UEL; bổ sung provenance và ca kiểm chứng; sau cùng mới quyết định thay mặc định giao diện. Không có thay đổi nào trong danh sách này đã được thực hiện ở lượt rà soát.

<a id="quyen-rieng-tu"></a>
## 7. Đối chiếu PRIVACY với mã nguồn

Các đường dẫn dưới đây tương đối với `extensions/hst-vietnamese-tools/python/hst_office/` của checkout. Chủ thể được kiểm tra là **module tra cứu tài liệu**, không phải toàn bộ hoạt động mạng của HST Office.

| Bề mặt | Bằng chứng đã đọc | Kết luận |
|---|---|---|
| Chọn dịch vụ, query, bật/tắt | `citation_lookup.py`: `LookupConfig`, `requests_for`, `lookup`, `lookup_reference`, `_fetch` | Có giới hạn bật/tắt ở API; không có cơ chế tự quét tài liệu trong các hàm này. |
| HTTPS, redirect, header, proxy | `citation_lookup_http.py`: `allowed`, `_AllowedRedirect`, `get` | HTTPS cổng 443, danh sách 8 host; Accept và User-Agent; không cookie jar; từ chối chuyển hướng ra ngoài danh sách. |
| Dữ liệu phản hồi | `citation_lookup_convert.py`: `_finish`, các `from_*` | Nhận body rồi chuyển đổi metadata; loại trường abstract khỏi item trả về. |
| Lưu cục bộ | `citation_library.py`; `citation_model.py:for_embedding` | Có thư viện `hst-citations/library.json` và hàm chuẩn bị dữ liệu nhúng; chưa chứng minh luồng Writer đã gọi chúng. |
| Giao diện/quản trị | Tìm `citation_lookup`, `LookupConfig`, `lookup_reference`, `OnlineLookup` trong `extensions/`, bỏ chính các tệp lookup | Ngoài chú thích trong parser, không tìm thấy điểm gọi tích hợp. Chưa có bằng chứng nút, khóa cấu hình, trạng thái làm mờ, hay truyền proxy từ cài đặt cập nhật. |

### 7.1. Chính xác gửi gì, tới host nào

Tất cả yêu cầu do helper hiện tại tạo là **GET qua HTTPS**. Định danh/dòng tìm kiếm nằm trong path hoặc query URL; không gửi JSON body chứa tài liệu. Server nhận vẫn có thể thấy URL đầy đủ, IP nguồn hoặc IP proxy, thời điểm và header. HTTPS không làm query biến mất khỏi phía nhận.

| Thao tác | Đích và route hiện có | Dữ liệu riêng của thao tác |
|---|---|---|
| DOI | `https://doi.org/{DOI}`; dự phòng `https://api.crossref.org/works/{DOI}?mailto=...` | DOI đã chuẩn hóa/mã hóa URL; yêu cầu CSL-JSON ở doi.org, JSON ở Crossref. Không tìm được hoặc một số lỗi mạng/chuyển đổi có thể dẫn tới lần gọi dự phòng. |
| Redirect DOI | Cho phép `doi.org`, `api.crossref.org`, `data.crossref.org`, `api.datacite.org`, `data.datacite.org` và ba host tra cứu khác trong allowlist chung | Không có lệnh gọi DataCite dự phòng trực tiếp; DataCite là đích redirect được cho phép. Không tự tải trang nhà xuất bản ngoài allowlist. |
| PMID | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi` | `db=pubmed`, `retmode=json`, `id=<PMID>`, `tool=HSTOffice`, `email=lienhe@hasontech.vn` theo cấu hình mặc định. |
| arXiv | `https://export.arxiv.org/api/query?id_list=<ID>` | ID đã được parser chuẩn hóa; Accept Atom. Không phải gửi toàn văn bản thảo. |
| ISBN | `https://openlibrary.org/api/books?bibkeys=ISBN:<ISBN>&format=json&jscmd=data` | ISBN chuẩn hóa; hiện chỉ Open Library, **không có Google Books, ISBNdb hoặc dịch vụ ISBN Việt Nam**. |
| Dòng tham khảo đã dán | `https://api.crossref.org/works` | `query.bibliographic=<dòng>`, `rows=3` mặc định và `mailto=<contact>` nếu có. Dòng được gộp khoảng trắng rồi lấy tối đa 500 ký tự bằng phép cắt chuỗi Python; không phải bộ lọc dữ liệu cá nhân. |

**Header dùng chung:** `User-Agent: HSTOffice/<version> (mailto:lienhe@hasontech.vn)` với cấu hình mặc định hợp lệ, cùng `Accept`. Vì helper thêm email cho mọi yêu cầu, **arXiv, Open Library, doi.org và đích redirect cũng có thể nhận email dự án**, không chỉ Crossref/NCBI. `contact=None` dùng mặc định; chuỗi rỗng bỏ email; giá trị khác ghi đè. Code không tự lấy email cá nhân từ hồ sơ, nhưng không thể hứa “không bao giờ là email của bạn” khi có khả năng ghi đè.

Allowlist redirect dùng chung cho cả tám host, không tách theo provider; bảng trên mô tả route trực tiếp, không là cam kết redirect chỉ có ba registry. Nếu muốn cam kết đích theo từng thao tác chặt hơn, cần thu hẹp hợp đồng redirect và kiểm chứng trước khi đổi thông báo. Báo cáo không đề nghị mở thêm host.

### 7.2. Những câu trong bản nháp cần chỉnh

| Câu/ý hiện tại | Đánh giá theo code | Câu/ý thay thế |
|---|---|---|
| “Không bấm thì không có yêu cầu mạng nào” | Đúng mục tiêu tra cứu; không đúng nếu hiểu toàn ứng dụng vì cập nhật/banner có hoạt động tự động đã ghi trong chính sách hiện tại. UI tra cứu cũng chưa tích hợp trong branch. | “Riêng tính năng tra cứu tài liệu tham khảo chỉ gửi yêu cầu sau khi bạn chủ động bấm…”; xác minh UI trước phát hành. |
| “chính dòng chữ đó (tối đa 500 ký tự)” | Có biến đổi khoảng trắng và cắt bớt. | Nêu chuẩn hóa khoảng trắng, giới hạn 500 ký tự; giao diện nên cho xem chính phần sẽ gửi trước nút. |
| “Không gửi tên bạn, tài liệu…” | Người dùng có thể dán tên mình, tên người khác, tên luận văn, email hoặc phần nội dung tài liệu. | “Không tự đọc/gửi toàn bộ tài liệu đang mở; nội dung bạn nhập vào ô tra cứu sẽ được gửi…” |
| Email chỉ mô tả tham số Crossref/NCBI | Thiếu email trong UA mọi host; từ “yêu cầu” cũng không nên diễn đạt thành không thể dùng Crossref nếu thiếu email. | Nêu địa chỉ mặc định của dự án, gửi trong UA và tham số provider phù hợp; không tự lấy email cá nhân. |
| “không lấy tóm tắt” | Có thể nhận abstract/summary trong response rồi loại khi chuyển đổi. | “Kết quả được chuyển thành thông tin thư mục; tóm tắt có thể có trong phản hồi nhưng không được đưa vào mục tra cứu đã chuyển đổi.” |
| “cả lần chờ tối đa 20 giây” | Deadline 20 giây cho mỗi tiến trình helper, không toàn thao tác DOI có hai lượt. Timeout 15 giây của urllib không phải bảo đảm tổng mọi lượt. | Bỏ số khỏi thông báo người dùng, hoặc ghi đúng “mỗi lượt gọi dịch vụ”; không hứa cả thao tác 20 giây. |
| “tự giãn cách” | `RateGate` báo phải đợi khi gọi quá gần; không ngủ hay tự xếp hàng. | “Có giới hạn tần suất; khi quá nhanh, bạn được yêu cầu chờ rồi thử lại.” |
| “cùng cài đặt proxy với kiểm tra cập nhật” | Có đối số proxy; chưa thấy caller truyền cấu hình cập nhật. Nếu không truyền, urllib dùng cơ chế proxy mặc định của môi trường. | Không đưa vào thông báo phát hành trước khi xác minh tích hợp. |
| “quản trị viên tắt cho cả máy… nút bị làm mờ” | `enabled=False` chặn `_fetch` là thật; khóa cấu hình toàn máy và UI chưa có. | Phân biệt khả năng engine với chức năng sản phẩm; không công bố placeholder khóa hoặc cam kết làm mờ ngay lúc này. |
| “lưu … trong chính tài liệu” | Có hàm chuẩn bị nhúng, chưa có bằng chứng Writer lưu thực tế. | Chỉ công bố sau kiểm tra tích hợp; lưu trong tệp cũng có nghĩa thông tin đi cùng tệp khi người dùng chia sẻ. |

Không thấy lookup tự gửi mã cài đặt, cookie, tên người dùng hệ thống hoặc tên tệp đang mở. Không thấy module này lưu lịch sử query ra đĩa. Hai kết luận đó không bao trùm log hệ điều hành, proxy hoặc chính sách lưu của dịch vụ bên ngoài.

### 7.3. Bối cảnh pháp luật và cách diễn đạt sự đồng ý

**Tại ngày rà soát, không thể chỉ dẫn NĐ13 như pháp luật đang có hiệu lực.** Cần viện dẫn Luật 91/2025 và NĐ356; NĐ13 chỉ giải thích yêu cầu lịch sử. Điều 3 NĐ356 liệt kê họ tên là dữ liệu cá nhân cơ bản; Điều 42 xác nhận mốc thay thế. [L01], [L02], [L03]

Điều 9 Luật 91/2025 yêu cầu sự đồng ý tự nguyện, có thông tin về dữ liệu, mục đích, bên kiểm soát và quyền/nghĩa vụ; cách thể hiện phải kiểm chứng được, riêng theo mục đích, không coi im lặng là đồng ý. Điều 19 có các trường hợp không cần đồng ý; Điều 20 điều chỉnh chuyển dữ liệu xuyên biên giới và có ngoại lệ. Không kết luận một sản phẩm được miễn hay phải nộp hồ sơ chỉ từ việc dùng API. [L02b]

**Áp dụng vào luồng HST — nhận định của người rà soát:** một dòng thư mục công khai vẫn có thể chứa dữ liệu nhận diện tác giả; dòng chưa xuất bản còn có thể lẫn thông tin cá nhân ngoài mục đích tìm metadata. Việc người dùng bấm là bằng chứng lựa chọn gửi của họ, không mặc nhiên là sự đồng ý thay mặt mọi tác giả/người được nhắc. Không nên dùng câu “bấm là đã bảo đảm tuân thủ NĐ13” hoặc “dữ liệu công khai không phải dữ liệu cá nhân”.

Đề nghị hiện thông báo ngắn ngay cạnh nút, tên dịch vụ nhận và nội dung thực tế sẽ gửi; có đường nhập tay mà không bị ép gửi. Không cần tự suy ra phải có hộp thoại xác nhận lặp lại ở mỗi lượt nếu giao diện đã thể hiện rõ hành động. Nếu căn cứ pháp lý được chọn là sự đồng ý, cách lưu bằng chứng phải được thiết kế có chủ đích và công bố; **không tự thêm log nguyên văn dòng tra cứu chỉ để chứng minh đã bấm**.

HASON TECH cần xác định vai trò pháp lý của mình và đơn vị triển khai, căn cứ xử lý tên tác giả, cơ chế tiếp nhận quyền của chủ thể và trường hợp chuyển dữ liệu ra nước ngoài. Crossref công bố có thể chuyển dữ liệu sang Hoa Kỳ; thông báo HST nên nói rõ có dịch vụ bên ngoài Việt Nam, nhưng không đoán vị trí máy chủ thực tế của mọi host. Chưa có bằng chứng đủ để hứa thời hạn xóa phía provider hoặc rằng sửa PRIVACY là đã hoàn thành mọi nghĩa vụ pháp luật. [P01]

<a id="privacy-de-xuat"></a>
## 8. Câu chữ PRIVACY đề xuất

### 8.1. Sửa câu mở đầu đang mâu thuẫn

Trong `docs/PRIVACY.md`, thay đoạn mở đầu có câu tuyệt đối “HST Office không gửi dữ liệu cá nhân nào đi” bằng đoạn sau; các mục cập nhật, báo lỗi, banner vẫn là phần công bố riêng và cần giữ mô tả thực tế của chúng:

> **Dữ liệu gửi qua mạng được mô tả theo từng tính năng dưới đây.** HST Office có các hoạt động mạng phục vụ kiểm tra cập nhật, banner, báo lỗi và tra cứu tài liệu tham khảo. Tra cứu tài liệu tham khảo chỉ gửi yêu cầu khi bạn chủ động chọn tra cứu; hoạt động này không tự gửi toàn bộ tài liệu đang mở. Nội dung bạn nhập vào ô tra cứu hoặc báo lỗi có thể chứa dữ liệu cá nhân. Vui lòng đọc mục tương ứng để biết dữ liệu nào được gửi, nơi nhận và cách lựa chọn sử dụng.

Không nên giữ câu mở đầu cũ rồi chỉ thêm ngoại lệ ở cuối: người đọc vẫn sẽ nhận thông điệp tổng quát sai. Chỉ thêm “tra cứu” vào danh sách trên ở bản phát hành đã có tính năng.

### 8.2. Nội dung mục mới

**Trạng thái của đoạn dưới:** bản biên tập đề xuất cho phát hành có tích hợp giao diện. Trước khi công bố, phải kiểm chứng việc chỉ gọi mạng sau nút bấm, xem/sửa trước khi lưu và lưu vào Writer. Checkout engine hiện tại chưa chứng minh ba hành vi giao diện này. Không gắn cứng số phiên bản 1.0.2 khi chưa xác nhận bản thực sự chứa tính năng.

> **Tra cứu tài liệu tham khảo trực tuyến — chỉ khi bạn chủ động bấm.**
>
> Bạn có thể nhập tài liệu tham khảo thủ công và định dạng trích dẫn mà không dùng dịch vụ tra cứu trực tuyến. Khi bạn bấm **Tra cứu**, HST Office gửi mã DOI, PMID, arXiv hoặc ISBN trong ô tra cứu để tìm thông tin thư mục. Khi bạn bấm **Tìm theo dòng đã dán**, HST Office gửi phần dòng tham khảo dùng để tìm kiếm tới Crossref. Việc chỉ nhập hoặc dán vào ô, mở tài liệu hay cập nhật định dạng trích dẫn không tự khởi chạy tra cứu trực tuyến.
>
> **Dữ liệu và nơi nhận:**
>
> - DOI được gửi tới `doi.org`; dịch vụ có thể chuyển hướng tới Crossref (`api.crossref.org`, `data.crossref.org`) hoặc DataCite (`api.datacite.org`, `data.datacite.org`). Khi không lấy được kết quả phù hợp, HST Office có thể hỏi Crossref trực tiếp.
> - PMID được gửi tới NCBI/PubMed tại `eutils.ncbi.nlm.nih.gov`; mã arXiv tới `export.arxiv.org`; ISBN tới Open Library tại `openlibrary.org`.
> - Dòng tham khảo đã dán được gộp các khoảng trắng liên tiếp và giới hạn tối đa 500 ký tự trước khi gửi tới `api.crossref.org`. Nội dung đó có thể gồm tên tác giả, nhan đề, năm xuất bản và mọi thông tin khác bạn đã đưa vào dòng. HST Office không tự loại dữ liệu cá nhân khỏi dòng tra cứu.
>
> Các yêu cầu đi qua HTTPS tới các máy chủ nêu trên; chuyển hướng ra ngoài danh sách này bị từ chối. Yêu cầu mang tên và phiên bản HST Office cùng địa chỉ liên hệ mặc định của dự án **lienhe@hasontech.vn** trong User-Agent. Crossref còn nhận địa chỉ này qua tham số `mailto`; NCBI nhận tên công cụ `HSTOffice` và tham số `email`. HST Office không tự lấy địa chỉ email cá nhân trong hồ sơ của bạn để dùng làm địa chỉ liên hệ tra cứu. Nếu cấu hình triển khai thay đổi hoặc bỏ địa chỉ liên hệ của dự án, thông tin được gửi thay đổi tương ứng.
>
> Tính năng tra cứu không tự đọc và gửi toàn bộ tài liệu đang mở, tên tệp hoặc thư viện tài liệu tham khảo; không gửi cookie hay mã cài đặt của HST Office. Tuy nhiên, thông tin bạn chủ động nhập vào ô tra cứu sẽ được gửi theo mô tả trên, kể cả khi dòng đó có tên bạn hoặc tên người khác. Hãy kiểm tra phần tìm kiếm trước khi gửi; với thông tin riêng tư hoặc tài liệu chưa được phép chia sẻ, bạn có thể sửa dòng hoặc chọn nhập thủ công.
>
> Dịch vụ nhận có thể thấy nội dung yêu cầu, địa chỉ IP kết nối, thời điểm và thông tin ứng dụng. Đây là các dịch vụ bên ngoài HASON TECH, trong đó có dịch vụ xử lý dữ liệu ngoài Việt Nam. Việc xử lý và lưu nhật ký tại các dịch vụ đó thuộc chính sách của từng nhà cung cấp; HST Office không bảo đảm xóa được dữ liệu họ đã nhận chỉ bằng cách xóa một nguồn trong thư viện của bạn.
>
> **Kết quả và lưu trữ:** HST Office chuyển phản hồi thành thông tin thư mục như tác giả, nhan đề, năm, tạp chí, trang và định danh. Phản hồi của dịch vụ có thể kèm tóm tắt, nhưng tóm tắt không được đưa vào mục do chức năng tra cứu chuyển đổi. Bạn kiểm tra và sửa thông tin trước khi lưu. Thư viện tài liệu tham khảo được lưu trên máy trong hồ sơ người dùng. Thông tin nguồn được chèn vào tài liệu sẽ đi cùng tệp khi bạn lưu hoặc chia sẻ tệp đó.
>
> **Lựa chọn của bạn:** Nếu không muốn gửi dữ liệu cho dịch vụ tra cứu, hãy dùng nhập thủ công. Khi mất mạng, không tìm thấy hoặc đạt giới hạn tần suất, bạn vẫn có thể nhập thủ công; ứng dụng có thể yêu cầu chờ trước khi tra cứu lại. Việc không tiếp tục bấm tra cứu dừng các yêu cầu mới, nhưng không thu hồi yêu cầu đã gửi.
>
> **Liên hệ:** Gửi câu hỏi hoặc yêu cầu liên quan đến dữ liệu cá nhân trong tính năng này tới **lienhe@hasontech.vn**. HASON TECH tiếp nhận, xác định phạm vi dữ liệu mình xử lý và hướng dẫn thực hiện các quyền theo pháp luật áp dụng; yêu cầu liên quan đến dữ liệu do nhà cung cấp bên ngoài lưu có thể cần được gửi tới nhà cung cấp đó.

Đường dẫn bổ sung hữu ích ngay trong mục này: [chính sách Crossref][P01], [tài liệu API arXiv][T03], [Open Library Books API][T04]. Hai liên kết API chỉ giải thích dịch vụ, **không được gắn nhãn là chính sách quyền riêng tư**. Cần bổ sung các liên kết chính sách còn lại sau khi xác minh trang chính thức tương ứng, thay vì đoán URL hoặc hứa cùng một thời hạn lưu cho mọi provider.

### 8.3. Câu ngắn đặt ngay cạnh nút gửi dòng tham khảo

> **Gửi dòng tham khảo tới Crossref:** Khi bấm **Tìm theo dòng đã dán**, bạn yêu cầu gửi phần nội dung tìm kiếm hiển thị ở đây tới `api.crossref.org` để tìm thông tin thư mục. Nội dung có thể chứa tên tác giả hoặc thông tin cá nhân. Bạn có thể sửa nội dung hoặc chọn **Nhập thủ công** nếu không muốn gửi. [Quyền riêng tư]

Giao diện phải hiển thị **chuỗi sau chuẩn hóa/cắt độ dài**; nếu chưa làm được, không dùng cụm “hiển thị ở đây” mà không cho người dùng xem đúng chuỗi đó. Nút chỉ thể hiện yêu cầu của người sử dụng; không thêm câu họ đồng ý thay toàn bộ tác giả. Liên kết “Quyền riêng tư” phải mở được nội dung thực, không là placeholder khi triển khai.

### 8.4. Đoạn quản trị: chỉ công bố sau tích hợp

Code hiện tại cho phép caller truyền `LookupConfig(enabled=False)`, và `_fetch` từ chối trước khi gọi transport. **Đây chưa phải một công tắc toàn máy đã hoạt động.** Không đưa đường dẫn `<đường dẫn khóa — phase 05 chốt>` vào tài liệu cho người dùng.

Khi khóa quản trị và giao diện đã được triển khai, dùng đoạn sau và liên kết tới trang cấu hình thực tế đã được kiểm chứng:

> **Máy do cơ quan quản lý:** Quản trị viên có thể tắt tra cứu tài liệu tham khảo trực tuyến. Khi bị tắt, các thao tác tra cứu trực tuyến không gửi yêu cầu tới dịch vụ bên ngoài; bạn vẫn có thể nhập và định dạng tài liệu tham khảo thủ công. Giao diện thông báo rằng tra cứu đã bị đơn vị quản trị tắt.

Không cần hứa nút nhất thiết “bị làm mờ”; điều cần bảo đảm là backend chặn cả tra cứu mã lẫn dòng dán. Trước phát hành phải kiểm tra lại cả hai đường gọi, đồng thời xác nhận email mặc định vẫn là `lienhe@hasontech.vn` và không có tra cứu khi chỉ gõ/dán.

## 9. Kiểm chứng đã thực hiện và giới hạn

- Đọc hai báo cáo đầu vào; 12 JSON kiểu và 8 preset; 21 golden; mẫu dữ liệu và hàm tạo cụm; các module render/cite/notes/terms, lookup/helper/converter/library/model liên quan; chính sách hiện tại.
- Gọi `citation_golden.render_case()` cho đủ `CASES`, so từng chuỗi với tệp đang có: **21 MATCH, 0 DIFF**. Dùng `python3 -B`, không bật biến tái tạo golden, không ghi cache bytecode hoặc kết quả thử nghiệm. Không chạy bộ test có thể tạo thư viện hay tệp tạm vì yêu cầu chỉ ghi báo cáo.
- Đã tìm điểm gọi tích hợp trong extension; không tìm được UI/config cho lookup. Không gọi các API tra cứu bằng thông tin thật của người dùng; kết luận dữ liệu gửi dựa trên mã tạo request và helper, kết hợp tài liệu provider.
- Không phát hành chứng nhận tuân thủ một bộ manual quốc tế đầy đủ hoặc kết luận pháp lý cho mô hình vận hành chưa chốt. Các nguồn bị chặn/không đọc được và các văn bản lịch sử được đánh dấu tại §2.
- Chỉ tạo báo cáo này. Không sửa style, golden, fixture, code hay `docs/PRIVACY.md`; không tạo bản tải PDF/DOC hoặc báo cáo phụ trong workspace.

<a id="cau-hoi"></a>
## 10. Câu hỏi mở và bước tiếp theo

1. **Phạm vi preset cơ sở:** cần chủ sở hữu cung cấp hoặc xác nhận văn bản hiện hành đúng bậc học/khóa cho HMU, HCMUS, HCMA và Hồng Đức. Có hai hướng dẫn Hồng Đức khác nhau; không chọn một bản chỉ vì cùng tên trường.
2. **Mặc định tác giả–năm:** giữ lựa chọn nhóm ngôn ngữ/xếp tên đã chốt và gọi là mẫu HST, hay chọn NEU làm mặc định cho tài liệu mới? Báo cáo đề nghị giữ quyết định hiện tại, thêm lựa chọn NEU/UEL rõ ràng.
3. **Mức tái hiện mẫu trường:** cần chốt theo sát dấu câu ví dụ hay cho phép chuẩn hóa khoảng trắng, dấu gạch ngang và chữ hoa. Các khác biệt ngữ nghĩa/nhận diện như M03–M05 và M18–M20 phải xử lý trước những khác biệt hình thức nhỏ.
4. **Nguồn chưa quy định:** cần quy ước sản phẩm cho tiếng Việt không năm, tên kép, văn bản không có tác giả cá nhân, và locator điều/khoản/điểm; không suy ra quy tắc bắt buộc từ sự im lặng của hướng dẫn.
5. **Tích hợp privacy:** khóa quản trị, tên nút, hiển thị chuỗi gửi, proxy, lưu Writer và thời điểm gọi mạng cần được kiểm thử ở nhánh giao diện. Chưa có cơ sở công bố chúng là hành vi đã hoàn thiện của nhánh engine.
6. **Vận hành và pháp luật:** xác định pháp nhân/bên kiểm soát, đơn vị tiếp nhận yêu cầu quyền dữ liệu, cơ sở xử lý tên tác giả và trường hợp chuyển xuyên biên giới. Email liên hệ và chính sách chỉ bấm để gửi đã chốt, không cần hỏi lại; việc còn thiếu là chứng minh tích hợp và quy trình thực hiện.

Hành động tiếp theo đề nghị: dùng bảng M01–M22 làm danh sách sửa có phạm vi; hoàn thành trước lỗi CTU/chú thích/edition/APA, tách NEU và UEL, rồi kiểm chứng lại các đầu ra mới với đúng nguồn. Chỉ đưa phần PRIVACY vào bản phát hành sau khi các cam kết ở §8 có bằng chứng ở lớp giao diện/quản trị. Đây là đề xuất công việc kế tiếp, không phải thay đổi được thực hiện trong lượt nghiên cứu này.

<!-- Định nghĩa liên kết nguồn: URL trực tiếp, không dùng trang kết quả tìm kiếm. -->
[S01]: https://uet.vnu.edu.vn/wp-content/uploads/2017/09/Y%C3%AAu-c%E1%BA%A7u-tr%C3%ACnh-b%C3%A0y-LVTHS.pdf
[S02]: https://psdh.uel.edu.vn/Resources/Docs/SubDomain/psdh/Daotao/TienSi/Bieu%20mau/SDH-TS12%20THAM%20KHAO%20HUONG%20DAN%20TRINH%20BAY%20LUAN%20AN%20TOM%20TAT%20LUAN%20AN%20TS%20%28edited%29.pdf
[S03]: https://library.hust.edu.vn/sites/default/files/QUY%20%C4%90%E1%BB%8ANH%20H%C3%8CNH%20TH%E1%BB%A8C%20LU%E1%BA%ACN%20V%C4%82N%20V%C3%80%20M%E1%BA%AAU%20T%C3%93M%20T%E1%BA%AET.pdf
[S04]: https://sdh.neu.edu.vn/storage/files/Tin%20bai/QuycheThs_TT23_2021_FINAL_SCAN.pdf
[S05]: https://saudaihoc.hvtc.edu.vn/Upload/VanBan/19062026025950H%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn%20tr%C3%ACnh%20b%C3%A0y%20lu%E1%BA%ADn%20v%C4%83n,%20%C4%91%E1%BB%81%20%C3%A1n,%20lu%E1%BA%ADn%20%C3%A1n%202022.pdf
[S06]: https://tapchinghiencuuyhoc.vn/index.php/tcncyh/about/submissions
[S06a]: https://sdh.hmu.edu.vn/news/tID9979_trich-dan-tai-lieu-tham-khao.html
[S07]: https://ph.ctu.edu.vn/wp-content/uploads/2024/06/Quy-dinh-trinh-bay-trich-dan-va-TLTK_NXB-DHCT.pdf
[S07b]: https://se.ctu.edu.vn/images/upload/bmnv/2026Quydinhtrinhbayluanvanvatieuluantotnghiep
[S08]: https://hnue.edu.vn/tin-tuc/7926
[S08b]: https://gddb.hnue.edu.vn/Portals/Legals/637592337177780648-GD%20DB.%20Mau%20Khoa%20luan%20tot%20nghiep.pdf
[S09]: https://husc.hueuni.edu.vn/images/articles/Sau%20dai%20hoc/CH%20-%20Bi%E1%BB%83u%20m%E1%BA%ABu/20211228091827_Quy%20%C4%91%E1%BB%8Bnh%20m%E1%BA%ABu%20lu%E1%BA%ADn%20v%C4%83n%20KHXH.pdf
[S10]: https://dut.udn.vn/Files/daotaosdh/files/1636-Q%C4%90_%C4%90H%C4%90N%20Quy%20che%20dao%20tao%20tien%20si%20DHDN.pdf
[S11]: https://hcma.vn/SMPT_Publishing_UC/TinTuc/pPrintTinTuc.aspx?ItemID=948
[S12]: https://media.hdu.edu.vn/Media/2015_qldtsdh.hdu.edu.vn/FolderFunc/202308/Documents/ctdt-tien-si-khoa-hoc-cay-trong-2022-20230814081915-e.pdf
[S13]: https://sdh.hcmus.edu.vn/wp-content/uploads/2024/09/2026-Huong-dan-trinh-bay-TLTK-va-bieu-mau-trinh-bay-do-an-ThS-tu-khoa-2022.doc
[S14]: https://js.vnu.edu.vn/SSH/about/submissions
[S15a]: https://www.vjol.info.vn/hupes/vi/manuscript-process/
[S15b]: https://vjol.info.vn/vjfc/vi/manuscript-process/
[S16]: https://tapchi.hlu.edu.vn/Images/Post/files/Ho%E1%BA%A1t%20%C4%91%E1%BB%99ng%20%C4%91%C6%A1n%20v%E1%BB%8B/Yeu%20cau%20doi%20voi%20bai%20dang%20Tap%20chi%20Luat%20hoc.pdf
[S17]: https://sj.agu.edu.vn/storage/qui_dinh_bai_viet.pdf
[S18]: https://tapchi.ulsa.edu.vn/quy-dinh-gui-bai/36118
[S19]: https://apastyle.apa.org/style-grammar-guidelines/references/examples/book-references
[S20]: https://dspace.mit.edu/entities/publication/2dffdeb7-2862-4575-8a8e-b29fb59319e5
[L01]: https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-13-2023-nd-cp-bao-ve-du-lieu-ca-nhan-119230516104357809.htm
[L02]: https://vanban.chinhphu.vn/?docid=214590&pageid=27160
[L02b]: https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx
[L03]: https://congbaocdn.chinhphu.vn/180507251028987904/2026/1/17/cong-bao-so-18-ngay-18-01-46924signed-1768637757042330005940.pdf
[L04]: https://congbao.chinhphu.vn/van-ban/thong-tu-so-18-2021-tt-bgddt-33987.htm
[T01]: https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/
[T02]: https://www.ncbi.nlm.nih.gov/books/NBK25497/
[T03]: https://info.arxiv.org/help/api/user-manual.html
[T04]: https://openlibrary.org/dev/docs/api/books
[P01]: https://www.crossref.org/operations-and-sustainability/privacy/
