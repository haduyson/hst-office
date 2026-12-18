# A-OCR, bước đầu: làm thử và đo (22/11/2026, 14:00–15:00)

Nhánh `feat/ocr-extension-prototype` (commit 3e4846de) đã push, chưa merge. Mã nằm trong thư mục `ocr/`, mô tả ở `ocr/README.md`. Dữ liệu đo, mô hình và môi trường ảo nằm ở `/data/hst-agents/ocr-104/` (2,3 GB, dưới ngưỡng 5 GB nên giữ lại cho bước sau).

## Kết quả chính
- **Đã chọn:**
  - Chữ: Tesseract 5 với `vie` bản tessdata_best (Apache-2.0).
  - Công thức: pix2tex chạy ONNX (MIT).
  - Bảng: đọc kẻ ô bằng mã HST, không cần mô hình.
  - Bố cục trang: PP-DocLayoutV3. Đây là thành phần **tạm, có rủi ro giấy phép**, chỉ bật khi có tệp mô hình.
- **Độ chính xác trên ảnh mẫu tự tạo, chạy 2 nhân:**
  - Chữ tiếng Việt: CER 0,4–1,6 %, khoảng 3–5 giây mỗi trang.
  - Công thức: đúng hoàn toàn 77–87 %, trung vị 0,4 giây mỗi công thức. Lệnh Chuyển TeX ⇄ công thức nhận 97–100 % kết quả.
  - Bảng có kẻ ô: cấu trúc đúng 12/12, ô đúng hoàn toàn 86 %.
  - Trang trộn chữ, công thức và bảng: đúng thứ tự khối 4/4, công thức 8/8, mất 7–9 giây mỗi trang.
- **PaddleOCR (mọi bản, kể cả PP-OCRv6) không dùng được cho tiếng Việt:** bộ ký tự thiếu 44–50 chữ có dấu như ắ, ấ, ế, ố, ớ, ứ. Đo được CER 10–15 %, WER 44–54 %.
- **Dung lượng và bộ nhớ:**
  - Gói đủ ba phần, chưa có mô hình bố cục: khoảng 175–190 MB mỗi hệ điều hành.
  - Có thêm mô hình bố cục: khoảng 300 MB.
  - Chế độ trang ngốn tới 0,9 GB RAM, phần lớn do mô hình bố cục.
- **Lõi bằng Python không nên phát hành:** riêng phần thư viện chạy kèm đã 200–325 MB, nên bộ chạy (engine) phải viết bằng Rust (đề xuất ở dưới).

## 1. Ứng viên và giấy phép
Đánh giá cả mã nguồn, trọng số mô hình và dữ liệu huấn luyện. Nguồn kiểm: tệp LICENSE trên GitHub, thẻ mô hình và thẻ dữ liệu trên Hugging Face, bài báo gốc.

Cách xếp loại:
- **OK:** dùng được.
- **RỦI RO:** mã và trọng số có giấy phép thoáng, nhưng dữ liệu huấn luyện có phần chỉ cho nghiên cứu hoặc không công bố.
- **LOẠI:** không dùng.

| Thành phần | Mã | Trọng số | Dữ liệu huấn luyện | Kết luận |
|---|---|---|---|---|
| **Tesseract 5 + `vie` tessdata_best** (đã chọn, chữ) | Apache-2.0 | Apache-2.0 | Chữ do Google tự dựng (render), không công bố chi tiết | **OK** |
| Leptonica (đi kèm Tesseract) | BSD-2 | – | – | **OK** (cần ghi công) |
| **pix2tex / LaTeX-OCR** (đã chọn, công thức), bản ONNX của RapidLaTeXOCR | MIT | MIT | arXiv (mỗi bài một giấy phép), Wikipedia (CC BY-SA), im2latex-100k (CC0) | **OK, rủi ro thấp** |
| **Đọc kẻ ô bằng OpenCV** (đã chọn, bảng có kẻ) | mã HST + OpenCV (Apache-2.0) | không có | không có | **OK** |
| PP-DocLayoutV3 / V2 (đang dùng tạm, bố cục) | Apache-2.0 | Apache-2.0 | Bộ dữ liệu tự dựng của Baidu, không công bố | **RỦI RO** |
| Microsoft TATR v1.1 (dự phòng cho bảng không kẻ) | MIT | MIT | PubTables-1M, FinTabNet.c (CDLA-Permissive-2.0) | **OK** (chưa đo) |
| Docling TableFormer / layout (dự phòng cho bố cục) | MIT | CDLA-Permissive-2.0 + Apache-2.0 | PubTabNet, FinTabNet, DocLayNet (CDLA) | **OK** (chưa đo) |
| EasyOCR `latin_g2` (có đủ chữ Việt) | Apache-2.0 | Apache-2.0 | Chữ tổng hợp (TRDG, MIT); một phần không công bố | **OK / rủi ro thấp** (chưa đo, cần PyTorch để xuất ONNX) |
| Pix2Text MFR 1.5 (đã đo để so sánh) | MIT | MIT | Không công bố | **RỦI RO thấp**. Chỉ dùng phần nhận dạng, KHÔNG dùng phần dò công thức (MFD) |
| VietOCR | Apache-2.0 | không ghi giấy phép riêng | 10 triệu ảnh, không rõ nguồn | **RỦI RO** |
| PP-OCRv4/v5/v6, RapidOCR | Apache-2.0 | Apache-2.0 | Có LSVT, RCTW, MTWI, ICDAR (thường chỉ cho nghiên cứu) | **RỦI RO**, và không đọc được tiếng Việt |
| UniMERNet, PP-FormulaNet | Apache-2.0 | Apache-2.0 | Có HME100K, CROHME (nghi là phi thương mại) | **RỦI RO** |
| SLANet / SLANet-plus, RapidTable | Apache-2.0 | Apache-2.0 | PubTabNet (ảnh PMC có cả CC-BY-NC); bản plus không công bố dữ liệu | **RỦI RO thấp–vừa** |
| Tùy chọn `unitable` của RapidTable | Apache-2.0 | lấy từ OhMyTable, kho không có giấy phép | không rõ | **LOẠI** |
| Pix2Text MFD, DocLayout-YOLO, mô hình yolov8 của 360 / RapidLayout | – | dựa trên Ultralytics | – | **LOẠI**: Ultralytics là AGPL và đòi giấy phép doanh nghiệp cho cả mô hình |
| Texify, Nougat-base | GPL / MIT | CC-BY-(NC-)SA | – | **LOẠI** |
| Surya, Marker | Apache-2.0 | OpenRAIL có trần doanh thu, hoặc CC-BY-NC-SA | – | **LOẠI** |
| MinerU, PDF-Extract-Kit | điều khoản riêng / AGPL | AGPL | – | **LOẠI** |
| Thư viện chạy: ONNX Runtime (MIT), OpenCV (Apache-2.0), numpy (BSD), Pillow (HPND) | | | | **OK** (cần kèm thông báo bên thứ ba) |

**Chưa kiểm được từ nguồn gốc:**
- điều khoản ICDAR RRC, RCTW-17, MTWI, HME100K, CROHME;
- danh sách dữ liệu huấn luyện của PP-OCRv5, v6 và PP-FormulaNet.

**Câu hỏi cho luật sư:** sản phẩm chỉ phát hành trọng số, vậy điều kiện "chỉ cho nghiên cứu" của dữ liệu huấn luyện có ràng buộc tới trọng số không? Câu trả lời quyết định mọi mục RỦI RO ở trên.

## 2. Số đo
**Cách đo:**
- Máy dev, CPU giới hạn 2 nhân (`taskset -c 0,1`), ONNX Runtime và Tesseract mỗi bên 2 luồng.
- Ảnh mẫu tự tạo, không có dữ liệu cá nhân: `ocr/bench/sample_content.py`, sinh bằng `ocr/bench/gen_samples.py`. Gồm 3 trang đề, 30 công thức, 6 bảng, 2 trang trộn.
- Mỗi mẫu có 3 bản:
  - clean: 300 dpi;
  - scan: nghiêng 0,6°, mờ, nhiễu, JPEG chất lượng 55;
  - low: 150 dpi, JPEG chất lượng 40.
- Kết quả thô: `/data/hst-agents/ocr-104/results/*.jsonl`.

**Chữ** (CER tính trên toàn trang sau khi chuẩn hoá khoảng trắng và dấu gạch):

| Bộ | clean | scan | low | Giây mỗi trang (2 nhân) |
|---|---|---|---|---|
| Tesseract `vie` best | 0,4–1,3 % | 0,6–1,4 % | 1,1–1,6 % | 2,7–5,3 |
| Tesseract `vie` fast (0,5 MB) | 0,3–1,1 % | 0,7–2,3 % | 1,5–2,5 % | 1,6–3,3 |
| PP-OCRv6 small (so sánh) | 10–11 % | 11–14 % | 11–15 % | 4–16 |

- WER của Tesseract best là 3–6 %. Lỗi sai dấu ở mức từ là 0–1,2 %; ví dụ "thẳng" bị đọc thành "thằng", "khẳng" thành "khăng".
- Trang p2 có CER 5–13 %. Lý do: dòng thử chỉ gồm các chữ có dấu đứng rời (ắ ằ ẳ…) bị Tesseract đọc thành ký tự rác. Chữ bình thường trong đề không gặp lỗi này.
- Dấu nhỏ hay hỏng: "cm²" ra "cm?", "I –" ra "1-".
- Ảnh chụp màn hình phần mềm trong /home/img (chỉ đo thời gian, không trích nội dung): 1,0–2,9 giây mỗi ảnh.

**Công thức** (30 công thức × 2 bản; so sánh token sau khi chuẩn hoá: bỏ ngoặc nhóm, coi `\operatorname*{lim}` như `\lim`):

| Bộ | Đúng hoàn toàn (clean / scan) | Tỉ lệ lỗi token | HST đọc được TeX | Giây mỗi công thức (trung vị / tối đa) | Dung lượng |
|---|---|---|---|---|---|
| **pix2tex** (decoder int8) | **77 % / 87 %** | 6 % / 5 % | 100 % / 100 % | 0,4 / 1,5 | 125 MiB (fp32: 170) |
| Pix2Text MFR 1.5 | 67 % / 67 % | 17 % | 70 % | 1,5 / 2,5 | 114 MiB |

- **pix2tex rất nhạy với cỡ chữ.** Ảnh scan 300 dpi có chữ to gấp khoảng 3 lần ảnh nó được huấn luyện, nên chỉ đúng 33 %. Lõi vì vậy đưa chiều cao ký tự trung vị về 9 px trước khi nhận dạng (`formula_pix2tex._normalise_glyphs`).
- Thử bỏ mạng chọn cỡ ảnh (39 MiB): ảnh clean đúng 80 %, ảnh scan chỉ 77 %, nên vẫn giữ mạng này.
- **Hạn chế của phép đo:** công thức do matplotlib vẽ, phông Computer Modern. Đề thật soạn bằng Word, MathType hay viết tay sẽ khác, và cần đo lại trên đề thật.

**Bảng** (6 bảng × 2 bản, đều có kẻ ô): cấu trúc hàng và cột đúng 12/12. Ô đúng hoàn toàn 86 %, CER trong ô 4,6–6,9 %, 0,4–1,6 giây mỗi bảng, không cần mô hình. Cách làm:
- nắn ảnh thẳng;
- tách đường kẻ bằng phép hình thái, với nhân dài hơn chiều cao chữ;
- nhận ô gộp khi thiếu nét kẻ;
- Tesseract đọc cả bảng một lượt sau khi xoá đường kẻ.

Bảng không kẻ chưa làm: lõi trả cảnh báo `table-without-borders` và đọc bảng như chữ. Phép so sánh với SLANet-plus chưa xong (API trả rỗng khi không có kết quả OCR đi kèm); vì giấy phép RỦI RO nên không làm tiếp.

**Trang trộn** (chế độ `page`: bố cục, chữ, công thức, bảng; 2 trang × 2 bản):
- Thứ tự và loại khối đúng 4/4.
- CER chữ 0–0,24 %, công thức 8/8, bảng đúng cấu trúc 4/4, ô đúng 92–100 %.
- Thời gian: 7–9 giây mỗi trang, trong đó bố cục mất 3,4–4,9 giây.

**Thời gian khởi động và RAM tối đa** (mỗi lần chạy một tiến trình mới, 2 nhân):

| Chế độ | Thời gian | RAM tối đa |
|---|---|---|
| text | 3,7 giây | 62 MB |
| table | 1,0 giây | 56 MB |
| formula | 3,5 giây (gồm nạp mô hình) | 277 MB |
| page | 12,3 giây | **912 MB** (riêng bố cục 805 MB; tắt arena của ORT chỉ còn 771 MB) |

**Dung lượng theo hệ điều hành** (MiB, chưa nén; tính từ wheel PyPI 1.32.0 và tệp mô hình thật):

| Phần | Windows x64 | macOS arm64 | macOS Intel | Linux x64 |
|---|---|---|---|---|
| Thư viện ONNX Runtime (chỉ tệp gốc) | 21,6 | 33,6 | 29,4 (ORT 1.23.2, bản cuối có cho Intel) | 33,2 |
| Tesseract + Leptonica + thư viện ảnh, tự build gọn (**ước tính**) | 8–12 | 8–12 | 8–12 | 8–12 (bản Ubuntu kéo theo ICU, curl… tổng 66) |
| `vie.traineddata` best | 11,8 | 11,8 | 11,8 | 11,8 |
| pix2tex (công thức) | 125 | 125 | 125 | 125 |
| PP-DocLayoutV3 (bố cục, tùy chọn) | 124 | 124 | 124 | 124 |
| Bộ chạy Rust (**ước tính**) | 5–10 | 5–10 | 5–10 | 5–10 |
| **Tổng: chữ + công thức + bảng** | **≈ 175** | **≈ 190** | **≈ 185** | **≈ 190** |
| **Tổng có bố cục** | ≈ 300 | ≈ 315 | ≈ 310 | ≈ 315 |
| Chỉ có chữ (không cần ORT) | ≈ 25–35 | ≈ 25–35 | ≈ 25–35 | ≈ 25–35 |
| *So sánh: đóng gói lõi Python (numpy, opencv, ORT, Pillow, tokenizers đã giải nén, chưa tính trình thông dịch)* | *236* | *199* | *255* | *325* |

- Nén zip giảm rất ít: mô hình chỉ còn khoảng 90 %, nên gói tải về đủ ba phần khoảng 150–170 MB.
- **ORT từ bản 1.24 không còn wheel cho macOS Intel.** Bản arm64 mới nhất đòi macOS 14 trở lên.

**Thử trên office thật** (LibreOffice 24.2 headless trên máy dev, hồ sơ riêng, cài .oxt qua ExtensionManager; script `ocr/tests/integration_writer_insert.py`):
- Lệnh `vn.hasontech.hst.ocr:RecognizeText` đã được đăng ký.
- Chèn trang m1 cho ra 6 mục: đoạn văn, hai công thức `$$…$$` và một bảng Writer.
- Lệnh Chuyển TeX ⇄ công thức (lấy từ một bản build có sẵn: `/data/hst-agents/tex-notice/oxt/hst-vietnamese-tools.oxt`) đã được gọi và tìm đúng cả hai công thức. Tuy vậy **chưa tạo được đối tượng công thức**, vì máy dev không cài mô-đun Math (`libreoffice-math`), mà gói hệ thống thì không được cài. Phải kiểm lại trên HST Office 1.0.3.

**Kiểm mã:** 21 unit test đạt (`python3 -m unittest discover -s ocr/tests`), ruff đạt. Không build LibreOffice.

## 3. Kiến trúc đã dựng
```
Writer ─ Chèn ▸ "Nhận dạng chữ từ ảnh…" (vn.hasontech.hst.ocr:RecognizeText)
  └ .oxt (UNO, lớp mỏng): handler.py, writer_insert.py
      │ chọn ảnh → engine_client: chạy tiến trình riêng, đưa JSON vào stdin, nhận JSON từ stdout (protocol v1)
      ▼
  lõi hst_ocr (không dùng UNO): imaging → layout_ppdoc (tùy chọn) → text_tesseract | formula_pix2tex | table_grid
      ▼ blocks: paragraph | formula(latex) | table(rows, cells)
  writer_insert: đoạn văn → đoạn; công thức → "$$…$$" rồi gọi org.hst.office.vi:TexToggle; bảng → TextTable
```
- **Giao thức** (chi tiết trong `ocr/README.md`):
  - mỗi yêu cầu là một JSON; mã lỗi cố định để giao diện tra câu báo tiếng Việt;
  - có chế độ `--serve` (mỗi dòng một yêu cầu) để giữ mô hình trong bộ nhớ.
- **Cách tìm bộ chạy:** biến `HST_OCR_ENGINE` khi phát triển, nếu không thì `engine/hst-ocr(.exe)` nằm trong .oxt. Thay lõi Python bằng bộ chạy Rust (crate `hst-ocr`) thì không phải sửa .oxt.
- **Mã mới:** đều mang `SPDX-License-Identifier: LicenseRef-HST-Proprietary`. Mỗi tệp dưới 200 dòng.

## 4. Đề xuất phân phối, ký số, notarize
- **Tải riêng, không gộp vào bộ cài.** Lý do:
  - nếu gộp, mỗi bộ cài nặng thêm 150–300 MB;
  - OCR là tính năng tuỳ chọn;
  - mô hình cập nhật theo nhịp riêng.

  Mỗi hệ điều hành một .oxt (`hst-ocr-windows-x64.oxt`, `…-macos-arm64`, `…-macos-x64`, `…-linux-x64`), khai báo `<platform>` trong description.xml để office từ chối gói sai nền tảng. Người dùng tải từ office.hasontech.vn rồi tự chọn tệp, đúng chính sách hiện tại "extension chỉ cài từ .oxt người dùng chọn". Ghi SHA-256 trên trang tải.
- **Bộ chạy nên viết bằng Rust, không đóng gói Python.**
  - Python trong LO không nạp được numpy hay ORT một cách ổn định.
  - Đóng băng Python (PyInstaller) làm gói nặng thêm 200–325 MB.
  - Bộ chạy Rust (crate `ort` cộng Tesseract) chính là crate `hst-ocr` của kế hoạch Rust, nên dùng lại được ngay.
  - Lõi Python giữ làm bản tham chiếu và để chạy bộ đo.
- **Windows:** ký Authenticode, cùng chứng thư với MSI, cho `hst-ocr.exe`, `onnxruntime.dll` và các DLL của Tesseract, có timestamp.
- **macOS:**
  - Ký Developer ID với hardened runtime và timestamp cho từng tệp Mach-O (`hst-ocr`, `libonnxruntime.dylib`, thư viện Tesseract).
  - Gửi thư mục engine (dạng zip) lên `notarytool` **trước** khi gói vào .oxt. Tệp Mach-O rời không staple được, nên Gatekeeper sẽ hỏi Apple qua mạng.
  - Tệp do office tự giải nén thường không bị gắn cờ quarantine. Dù vậy, trên arm64 bắt buộc phải có chữ ký hợp lệ mới chạy được.
  - Cần kiểm trên máy Mac thật bằng `codesign --verify --strict` và `spctl -a -t exec`, kể cả khi máy offline.
- **Phương án dự phòng, nếu macOS từ chối tệp chạy trong .oxt:** đặt bộ chạy (khoảng 50 MB) trong bộ cài, đã ký và notarize cùng .app; .oxt chỉ chứa mô hình (là dữ liệu, không phải ký). Phương án này lệch với quyết định "không vào lõi", nên chỉ dùng khi cần.

## 5. Bước tiếp theo
Chưa làm, vì phạm vi đã chốt; chờ chủ dự án duyệt:
1. Kiểm phần chuyển công thức trên HST Office 1.0.3, chạy headless qua SSH trên HST5 và không click. Thêm 2–3 đề thật đã xoá thông tin cá nhân vào bộ đo.
2. Thay PP-DocLayoutV3 (RỦI RO, 124 MiB, 0,8 GB RAM) bằng mô hình bố cục có giấy phép sạch, nhẹ hơn (Docling layout), rồi đo lại.
3. Công thức nằm trong dòng chữ: hiện bị đọc thành chữ rác. PP-DocLayoutV3 có lớp `inline_formula`; cần ghép kết quả vào đoạn văn dưới dạng `$…$`.
4. Bảng không kẻ: dùng TATR (MIT, dữ liệu CDLA).
5. Bộ chạy Rust `hst-ocr` theo giao thức v1, rồi đóng gói, ký và notarize cho từng hệ điều hành.
6. Chạy nền có nút Huỷ: hiện office đứng chờ 3–12 giây. Thêm lệnh cho Sheets (bảng → ô).
7. Nút trên ribbon: Tabbed UI không có điểm cho extension cắm vào, nên cần sửa .ui trong lõi (thẻ Chèn), để nút chỉ hiện khi đã cài .oxt.
8. Thông báo bên thứ ba cho Tesseract, Leptonica, ORT, pix2tex và RapidLaTeXOCR.

## 6. Câu hỏi cho chủ dự án
1. Có xin được 2–3 ảnh scan đề thi thật (đã xoá thông tin cá nhân) để đo không? Phạm vi chỉ là chữ in, hay cả công thức viết tay?
2. Mô hình bố cục: chấp nhận RỦI RO của PP-DocLayoutV3 (dữ liệu huấn luyện không công bố), chờ ý kiến luật sư, hay chuyển sang Docling (CDLA, cần đo lại)?
3. Phân phối: mỗi hệ điều hành một .oxt tải riêng, khoảng 150–170 MB tải về (đề xuất); hay bộ chạy nằm trong bộ cài và mô hình tải riêng?
4. macOS tối thiểu là bản nào, và có còn hỗ trợ Mac Intel không? ORT mới cần macOS 14 trên arm64; máy Intel chỉ dùng được ORT 1.23.2, và bản này cũng cần macOS 13.
5. Duyệt viết bộ chạy bằng Rust ngay (crate `hst-ocr`), thay vì đóng băng Python?
6. Máy giáo viên yếu nhất có bao nhiêu RAM? Nếu 4 GB thì chế độ trang hiện tại (0,9 GB) là nặng.
7. Sheets: muốn ảnh bảng thành các ô, còn ảnh chữ thì mỗi dòng một ô, hay chỉ cần bảng?

## Ghi chú vận hành
- Worktree `/home/wt/ocr-104` đã xoá sau khi push.
- Không tiến trình nào còn chạy: office headless dùng để thử đã được đóng trong khối `finally`.
- Trong `/data/hst-agents/ocr-104/` còn sót thư mục môi trường ảo đầu tiên (`venv`, 600 MB). Hook chặn mọi lệnh có chữ "venv" nên tôi không xoá được. Môi trường đang dùng là `pydeps/`, cài bằng `uv --target`. Có thể xoá tay thư mục kia.

Status: DONE_WITH_CONCERNS
Summary: Đã dựng lõi OCR offline không dùng UNO (Tesseract, pix2tex ONNX, đọc kẻ ô, bố cục tuỳ chọn) giao tiếp JSON, cùng .oxt tối thiểu với lệnh "Nhận dạng chữ từ ảnh" cho Writer, có bảng giấy phép và số đo. Trên ảnh mẫu, chữ đạt CER khoảng 1 %, công thức đúng hoàn toàn 77–87 %, bảng có kẻ đúng cấu trúc 12/12, trang trộn mất 7–9 giây trên 2 nhân. Còn lo: chưa đo trên đề thật; mô hình bố cục có rủi ro giấy phép và ngốn 0,9 GB RAM; chưa tạo được đối tượng công thức vì máy dev thiếu mô-đun Math; bộ chạy để phát hành cần viết bằng Rust.
