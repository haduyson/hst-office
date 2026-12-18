# P-03: Bảng kiểm quyền tác giả HST Office 1.0.4

- Trạng thái: bản nháp để chủ dự án ký. Đây không phải ý kiến pháp lý.
- Ngày lập: 25/11/2026 (Asia/Saigon).
- Mốc đo: tag `v1.0.4`, commit `af721b12367844ddd4916f7c837d4a81de79c5cb`.
- Bảng: [authorship-v1.0.4.csv](authorship-v1.0.4.csv), UTF-8, có dòng tiêu đề, 4.507 dòng dữ liệu. Bảng chỉ có siêu dữ liệu, không chép nội dung tệp hay patch.
- Script lập bảng: [scripts/build-authorship-table.py](scripts/build-authorship-table.py).

## 1. Phạm vi

| Phần | Số tệp | Ghi chú |
|---|---:|---|
| (1) Tệp mới do patch tạo ra trong `patches/libreoffice/` | 577 | `series` có 586 patch. Có 580 hunk `--- /dev/null`; 3 tệp bị patch sau xóa (`sfx2/source/notebookbar/HstBannerGeometry.hxx`, `HstRibbonBanner.cxx`, `HstRibbonBanner.hxx`) nên còn 577. Báo cáo cũ trên rc/1.0.3 đếm được khoảng 464 tệp. Cột `nguon` ghi tên patch tạo ra tệp. Nội dung tệp là kết quả sau khi áp mọi patch trong series. |
| (2) `extensions/hst-vietnamese-tools/**` | 552 | |
| (3) Các tài sản HST khác trong repo | 3.378 | `assets/`, `branding/`, `data/`, `scripts/`, `build-config/`, `config/`, `tests/`, `l10n/`, `icon-themes-src/`, `templates/`, `tools/`, `upstream/`, `.github/`, `docs/`, các tệp ở gốc repo, `LICENSES/presentation-backgrounds.md`, `LICENSES/historical/README.md` |
| **Tổng** | **4.507** | |

Không đưa vào bảng:

- `patches/` (587 tệp): đã tách ra thành từng tệp mới ở phần (1). Phần còn lại của các patch là sửa đổi trên tệp LibreOffice, vẫn theo giấy phép của tệp gốc.
- `website/` (316 tệp): chỉ ghi tổng theo thư mục, theo đề xuất. Website do HST viết, độc lập với LibreOffice.

  | Thư mục | Số tệp |
  |---|---:|
  | `website/office.hasontech.vn` (tệp ở gốc) | 9 |
  | `…/assets` | 86 |
  | `…/cai-dat` | 30 |
  | `…/diem-moi` | 1 |
  | `…/huong-dan` | 158 |
  | `…/quyen-rieng-tu` | 1 |
  | `…/scripts` | 24 |
  | `…/tai` | 1 |
  | `…/update` | 6 |

- `plans/` (74 tệp): hồ sơ quá trình (kế hoạch, báo cáo), không phải tài sản sản phẩm. Các báo cáo chỉ được dùng làm bằng chứng tác giả.
- `LICENSES/upstream/**`, `LICENSES/historical/AGPL-3.0.txt`: văn bản giấy phép của bên thứ ba và văn bản AGPL. Đây không phải tác phẩm của HST.
- Các tệp `.ui` ribbon (notebookbar) không có trong bảng vì chúng không phải tệp mới. Patch sửa thẳng các tệp notebookbar có sẵn của LibreOffice, nên toàn bộ các tệp này là tệp LO đã sửa, theo MPL-2.0. Nếu muốn mang bố cục ribbon sang lõi mới thì phải viết lại từ `data/ribbon/*.json`, không lấy từ `.ui`.

## 2. Số liệu

### Theo loại

| loai | Patch (577) | Repo (3.930) | Tổng |
|---|---:|---:|---:|
| ma | 486 | 1.731 | 2.217 |
| anh | 0 | 1.708 | 1.708 |
| du-lieu | 36 | 250 | 286 |
| tai-lieu | 10 | 118 | 128 |
| cau-hinh | 18 | 68 | 86 |
| chuoi | 7 | 47 | 54 |
| giao-dien-ui | 20 | 8 | 28 |

### Thuần HST và lẫn LibreOffice

| | Patch | Repo | Tổng |
|---|---:|---:|---:|
| Thuần HST (`lan_libreoffice=khong`, không phải bên thứ ba) | 351 | 3.748 | **4.099** |
| Lẫn LibreOffice (`lan_libreoffice=co`) | 226 | 177 | **403** |

Lý do của 226 tệp patch lẫn LO:

- 136 tệp có header MPL kèm dòng "This file is part of the LibreOffice project", nhưng nội dung không giống tệp LO nào (dưới 20% dòng trùng).
- 64 tệp chỉ có header MPL, nội dung cũng không giống tệp LO nào. Đa số là tệp `hst*` (backstage, set-as-default, keytips…).
- 12 tệp có header MPL và trùng 20–50% dòng với một tệp LO.
- 14 tệp trùng ≥50% dòng với một tệp LO: 8 tệp `.fods` kiểm thử lambda (56–87%), 2 tệp `.rtf` kiểm thử (72–94%), 1 tệp `.fodt` (80%), và 3 tệp `.ui` (`hstprintpanel.ui` 67% so với `printdialog.ui`, `fontnameboxribbon.ui` 62%, `fontsizeboxribbon.ui` 57%).

Lý do của 177 tệp repo lẫn LO:

- 100 ảnh mẹo trong ngày `l10n/vi-tipoftheday/` dùng tên của ảnh LO để thay thế.
- 41 tệp chuỗi `l10n/vi/*.jsonl` và `vi-overrides.jsonl`: khóa là msgid gốc của LO.
- 23 ảnh thu nhỏ của nền trình chiếu LO.
- 7 tệp có header MPL.
- 6 icon Colibre (CC0) ghép hình HST.
- 2 tệp dữ liệu tên icon Colibre.
- 1 tệp mô tả nền trình chiếu.
- `config/hst-template-paths.xcu` trùng 50% dòng với `Paths.xcu` của LO.

### Theo người viết

| nguoi_viet_hoac_nguon | Patch | Repo | Tổng |
|---|---:|---:|---:|
| tac-tu-AI | 219 | 1.158 | 1.377 |
| chua-ro | 351 | 2.731 | 3.082 |
| ben-thu-ba | 7 | 37 | 44 |
| nhan-vien-HST | 0 | 4 | 4 |

Chi tiết 44 tệp bên thứ ba:

- 23 ảnh thu nhỏ nền trình chiếu LO.
- 9 tệp phần lớn là của LO (MPL-2.0), trùng ≥80% dòng hoặc trùng byte với một tệp LO:
  - 7 tệp kiểm thử `.fods`, `.rtf`, `.fodt`;
  - `icon-themes-src/hst/metadata/upstream-links.txt` (danh sách alias Colibre);
  - `l10n/vi-tipoftheday/printnote.svg`.
- 6 icon Colibre (CC0-1.0).
- 4 tệp phông Be Vietnam Pro (OFL-1.1): 3 tệp `.ttf` và `OFL.txt`.
- 1 tệp mô tả nền trình chiếu (CC BY-SA 4.0).
- 1 tệp `encoding-maps.json`.

Chỉ có 4 tệp `nhan-vien-HST`: logo HASON TECH do chủ dự án cung cấp (`assets/brand/source/hasontech-logo-original.png`, `banners/logos/hasontech.png`), và `hst-office-logo.png`, `hst-office-mark.png` dẫn xuất tự động từ logo đó.

### Theo đề xuất cho lõi mới

| de_xuat_lo_moi | Patch | Repo | Tổng |
|---|---:|---:|---:|
| co | 34 | 2.727 | 2.761 |
| can-viet-lai | 543 | 347 | 890 |
| khong | 0 | 856 | 856 |

Ngày tạo theo git nằm trong khoảng từ 29/10/2026 đến 23/11/2026. Tệp nào cũng có ngày.

## 3. Rủi ro

1. **Phần lớn tệp có người viết `chua-ro` (3.082 trên 4.507).** Tất cả commit đều do tài khoản chủ dự án đẩy lên. Không commit nào có trailer `Co-Authored-By`. Chỉ có 8 merge từ nhánh `codex/*`. Bằng chứng tác tử AI chỉ đến từ báo cáo tác tử trong `plans/**/reports` và tài liệu nguồn gốc. Nhóm `chua-ro` lớn nhất: `icon-themes-src` (1.099 tệp; glyph do script HST dựng, người viết script chưa ghi), `tests` (593), `extensions` (343), `assets` (196), `scripts` (173), `l10n` (134). Nếu chủ dự án xác nhận toàn bộ mã do tác tử AI viết thì cập nhật cả nhóm một lần.
2. **Header MPL trên tệp HST viết mới (200 tệp patch).** Các tệp C++ `hst*` mang header MPL hoặc header "part of the LibreOffice project", nhưng nội dung không giống tệp LO nào. Có thể đây là mã HST tự viết, chỉ dùng header mẫu của LO. Dù vậy, theo header thì các tệp này đang theo MPL-2.0, không phải `LicenseRef-HST-Proprietary`. NOTICE.md và LICENSE_AUDIT §2.1 có quy tắc cho trường hợp này. Bảng ghi `lan_libreoffice=co` theo quy tắc, và ghi rõ ở cột lý do là nội dung không giống.
3. **Tệp lẫn LO quan trọng:**
   - `vcl/uiconfig/ui/hstprintpanel.ui` (67% `printdialog.ui`), `svx/uiconfig/ui/fontnameboxribbon.ui` và `fontsizeboxribbon.ui` (chép từ `.ui` của LO).
   - `oovbaapi/ooo/vba/word/XComment*.idl` và `XInlineShape*.idl` (dựng theo IDL Excel của LO, 20–50%).
   - `sc/source/ui/inc/hsttextnumberbutton.hxx` (37% `PageBreakWin.hxx`).
   - `svx/source/table/HstSlidesTableStyle.cxx` (28% `tablecontroller.cxx`).
   - `config/hst-template-paths.xcu`.
   - Các tệp ribbon notebookbar `.ui` (là tệp LO đã sửa, nằm ngoài bảng).
   - Chuỗi `l10n/vi/*.jsonl` (khóa là msgid LO).
4. **Bên thứ ba thiếu hoặc chưa rõ giấy phép:**
   - `data/vietnamese/encoding-maps.json`: lấy từ vietunicode, Wikipedia (CC BY-SA) và glibc; docs/ENCODING_SOURCES.md ghi "cần rà soát pháp lý".
   - 18/23 ảnh thu nhỏ nền trình chiếu: THIRD_PARTY_NOTICES chỉ liệt kê giấy phép của 5 nền, 18 nền còn lại chỉ ghi "theo LO".
   - Logo và linh vật sản phẩm (AIOS, eChatbot, eSpace, HST SEO, AI Dễ Lắm, HST Post) tải từ website sản phẩm. Chủ sở hữu là HASON TECH, nhưng người vẽ không được ghi nên bảng để `chua-ro`.
   - 100 ảnh `vi-tipoftheday` và 57 ảnh chụp màn hình trong `help/images` hiển thị giao diện dựng trên LO.
5. **Tệp chỉ trùng tên với LO.** 976 dòng có ghi chú "trùng tên tệp LO", chủ yếu là glyph icon đặt theo tên lệnh LO, còn byte thì khác. Bảng không coi những tệp này là lẫn LO, nhưng tên lệnh `.uno:` vẫn gắn chúng với LO.
6. Tác tử chỉ "dựng" một số tệp từ tài sản chủ dự án cung cấp, ví dụ app icon vẽ lại dấu HST hay ảnh MSI dán dấu HST. Phần dấu là của chủ dự án, nhưng bảng ghi người viết là `tac-tu-AI`.

## 4. Cách lập bảng (chạy lại được)

```bash
python3 -I plans/261125-1559-p03-authorship-audit/scripts/build-authorship-table.py \
  --repo /home/office --commit af721b12 \
  --lo /data/hst-upstream/libreoffice-26.8.3.1-pristine \
  --reports /home/office/plans \
  --out plans/261125-1559-p03-authorship-audit/authorship-v1.0.4.csv \
  --stats <scratch>/stats.json --work <scratch>/run
```

Script chỉ đọc repo, không build, không tạo worktree. Một lần chạy mất khoảng 6 phút. Các bước:

1. **Tệp mới do patch tạo.** Đọc `series` bằng `git show af721b12:…`. Tách từng patch theo từng tệp, có đếm số dòng trong hunk. Tệp có hunk `--- /dev/null` là tệp mới; trừ tệp bị patch sau xóa (`+++ /dev/null`). Nội dung cuối của tệp có được bằng cách áp, theo thứ tự series, mọi hunk của tệp đó vào một thư mục trống bằng `patch -p1`. Không có lỗi áp patch nào.
2. **`ngay_tao_git`.**
   - Tệp từ patch: lấy ngày của commit đầu tiên mà `git log -p --reverse --no-renames -- patches` thêm dòng `+++ b/<path>` ngay sau dòng `--- /dev/null`.
   - Tệp repo: lấy commit đầu tiên `--diff-filter=A --no-renames` cho đường dẫn đó. Với tệp đã đổi tên thì đây là ngày đổi tên.
3. **`spdx_header`.** Đọc 40 dòng đầu, chỉ lấy định danh: `SPDX:<id>`, `MPL-2.0` (câu "This Source Code Form is subject to the terms of the Mozilla Public License"), `header-LibreOffice-project`, `Copyright HASON TECH`, `Copyright khac:<tên>`, `khong-co`. Tệp nhị phân ghi `khong-ap-dung (nhi-phan)`.
4. **`lan_libreoffice`.**
   - So từng tệp với cây LibreOffice 26.8.3.1 nguyên gốc (bản do `upstream/libreoffice-lock.json` khóa). Băm từng dòng đã chuẩn hóa: bỏ dòng ngắn hơn 10 ký tự, bỏ dòng giấy phép, bỏ dòng xuất hiện ở hơn 25 tệp LO.
   - Trùng ≥50% dòng với một tệp LO thì ghi `co`; trùng 20–50% thì chỉ ghi chú. Header MPL hay "part of the LibreOffice project" thì ghi `co`. Tệp nhị phân trùng byte với tệp LO thì ghi `co`.
   - Có quy tắc theo đường dẫn cho chuỗi `l10n`, ảnh mẹo trong ngày, ảnh nền trình chiếu và Colibre.
   - Chỉ trùng tên thì chỉ ghi chú.
   - `.ui` notebookbar thì ghi `co`. Không có tệp `.ui` mới nào thuộc loại này.
5. **`nguoi_viet_hoac_nguon`.** Xét theo thứ tự:
   - (a) Quy tắc theo đường dẫn, dựa trên tài liệu nguồn gốc trong repo: NOTICE.md, THIRD_PARTY_NOTICES.md, docs/BRAND.md, `assets/banners/SOURCES.md`, `branding/icons/app/README.md`, `branding/windows/installer/README.md`, `assets/marketing/README.md`, `icon-themes-src/*/LICENSE.md|README.md|metadata/provenance.json`, `docs/ENCODING_SOURCES.md`, `docs/user-guide/codex-brief.md`.
   - (b) Tệp trùng ≥80% với LO thì ghi `ben-thu-ba:LibreOffice+MPL-2.0`.
   - (c) Commit tạo tệp nằm trên nhánh `codex/*`.
   - (d) Báo cáo tác tử nhắc tới đường dẫn tệp, tên patch tạo ra tệp, hoặc tên tệp nếu tên đó là duy nhất. Báo cáo tác tử là các tệp trong `plans/**/reports/` có tên bắt đầu bằng `fullstack-developer`, `fullstack`, `debugger`, `opus`, `codex`, `fable52`, `ui-ux-designer`, `general-purpose`, `docs-manager`. Loại báo cáo review/audit. Loại báo cáo nhắc tới hơn 150 tệp hoặc báo cáo đổi giấy phép hàng loạt (`fullstack-261122-1330-relicense-proprietary.md`), vì việc đổi header không cho biết ai viết tệp. Có 200 báo cáo được dùng.
   - (e) Còn lại ghi `chua-ro`. Không đoán.
   - Lưu ý: phần lớn báo cáo tác tử là tệp chưa commit trong main checkout. Lần chạy sau có thể khác nếu thư mục `plans/` thay đổi.
6. **`de_xuat_lo_moi`.**
   - Tệp lẫn LO thì ghi `can-viet-lai`.
   - Tệp mới trong cây LO là mã, `.ui` hoặc cấu hình thì ghi `can-viet-lai`. Ảnh, dữ liệu, tài liệu, tệp kiểm thử `.fods`/`.rtf`/`.pdf` thì ghi `co`.
   - `scripts/`, `tests/`, `tools/`, `.github/`, `build-config/`, `config/`, `upstream/`: có dấu hiệu UNO hoặc build LO (`soffice`, `instdir`, `officecfg`, `patches/libreoffice`, `LibreOffice`…) thì ghi `khong`, nếu không thì `co`. Riêng generator trong `scripts/brand` và `scripts/templates` ghi `co`.
   - Extension có `import uno`/`com.sun.star`, hoặc là `.xcu`/`.xdl`/`.idl`/`.rdb`, thì ghi `can-viet-lai`. Logic Python thuần, chuỗi, dữ liệu, trợ giúp, ảnh thì ghi `co`.
   - `docs/` nhắc LO từ 3 lần trở lên thì ghi `khong`.
   - Đây là heuristic. Lõi Rust mới sẽ audit lại mọi thứ.

## 5. Câu hỏi còn mở

1. Chủ dự án có xác nhận toàn bộ mã và ảnh không có bằng chứng riêng (3.082 tệp `chua-ro`) là do tác tử AI viết theo chỉ đạo của mình không? Có tệp nào do người viết tay không?
2. Với 200 tệp C++ `hst*` có header MPL nhưng nội dung không giống LO: giữ MPL-2.0 như header đang ghi, hay coi là tệp HST mới và đổi sang `LicenseRef-HST-Proprietary`? Việc này cần luật sư xem, theo LEG-06.
3. Giấy phép của 18 nền trình chiếu LO chưa liệt kê, và của `encoding-maps.json`: có cần ghi bổ sung vào THIRD_PARTY_NOTICES không?
4. Logo các sản phẩm HASON TECH (AIOS, eChatbot, eSpace, HST SEO, AI Dễ Lắm) do ai vẽ? Công ty đã có quyền đầy đủ với các logo này chưa?
5. Ảnh chụp màn hình (`help/images`, `vi-tipoftheday`) hiển thị giao diện dựng trên LO: có dùng lại cho sản phẩm mới không, hay chụp lại?

---

Chủ dự án ký: ________________________ ngày ____/____/________
