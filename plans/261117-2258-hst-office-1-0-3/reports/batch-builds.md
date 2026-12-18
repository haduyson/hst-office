# Build theo đợt 1.0.3 (tích hợp viên batch, 21/11/2026)

Quy tắc: /data/hst-agents/batch-build-rule.md. Chi tiết từng đợt (job, kết quả từng target): /data/hst-agents/batch-0{1,2,3}.md.
Nhánh build là nhánh dùng một lần, không gộp vào rc/1.0.3 hay main. Worktree: /home/wt/batch-01, batch-02, batch-03, macos-01, ribbon-equation-buttons.
Không dùng train của build-queue: train ráp trên feat/lo-26.8.3.1, còn các đợt phải là rc/1.0.3 + nhánh.

## batch-01 — build/batch-01 @e418f62b (đỏ build/batch-01-red @ce45d96c)
- Thành phần: rc b1b94421 + image-align c71b79d1, templates-dialog 9124fbe5, vi-insert-table-title 023b1e6f, backstage test 342474a9, ribbon-125 f69e0c1c, table Backspace 23c3b461 (tôi thêm dòng series cuối), bigsave ac98ab2b.
- Fuzz 0: 545/545 (đỏ 539/539).
- Job: MSI q261121-064500-6e28 (hst5); Linux xanh q261121-064504-1d1d; đỏ q261121-064533-8899; gói Linux q261121-074512-7e6c (gửi bù).
- Kết quả: Backspace ĐẠT, templates-dialog ĐẠT, image-align c71b79d1 CHƯA ĐẠT (3 ca căn giữa). shells/uiwriter2/uiwriter11 lỗi giống hệt trên nền.
- MSI (pin): /data/hst-build-queue/out/q261121-064500-6e28/HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi

## batch-02 — build/batch-02 @951f526c (đỏ build/batch-02-red @c539adfe)
- Thành phần: rc + clear-fmt 401d590f, ribbon-equation 8eea8b9a, image-edits 87771636, tex 21506c3c, border 480ce3cd, uno-store fee65cd5, ctrl-alt-q 69f7a66f.
- Ribbon: fix/ribbon-equation-buttons-1.0.3 do tôi sửa, theo phương án (A) S0 chốt 06:5x. Nút có sẵn đổi thành "Công thức mới" ở 4 ứng dụng, kèm 7 chuỗi vi (phím truy cập "Công t~hức mới"). Nút "Chuyển TeX ⇄ công thức" chỉ có ở Writer. Đã sinh lại hst-ribbon-v3-ui.patch. gla11y: 0 fatal; ribbon layout và parity: 0 lỗi.
- Xung đột makefile: image-edits và ctrl-alt-q cùng thêm một dòng vào sw/Module_sw.mk. Trên nhánh batch, tôi đổi ngữ cảnh hunk của patch ctrl-alt-q (chỉ ở nhánh batch).
- Fuzz 0: 539/539 (đỏ 539/539).
- Job: MSI q261121-071801-8349 (hst4); xanh q261121-071648-5edb; đỏ q261121-071651-d450; gói Linux q261121-074515-2780.
- MSI (pin): /data/hst-build-queue/out/q261121-071801-8349/HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi
- Đỏ đúng kỳ vọng: border lỗi "boundary line around…", equation_shortcut lỗi 2/2, image_edits lỗi 22/23.

## batch-03 — build/batch-03 @40bc7b55 (đỏ build/batch-03-red @c941773a)
- Thành phần: rc + modal-dialog 83f5b27f, win-altgr fb74907d, ctrl-alt-q 952cf53a, image-align 43378535 (quick check ecb2 đạt).
- Fuzz 0: 539/539.
- Job: MSI q261121-080951-a579 (hst4); xanh q261121-080956-e569; gói Linux q261121-081001-4876; đỏ q261121-081007-7688.

## macOS thử — build/macos-01 @f68a75eb
- Thành phần: rc + 16 nhánh của 3 đợt (bản READY mới nhất), không có coat. Fuzz 0: 549/549.
- Xung đột đã giải: dòng series; vi-overrides.jsonl (gộp cả hai, không trùng khoá); một dòng import trong dispatch.py (tex × modal-dialog); hunk Module_sw.mk.
- GitHub run 44849216324 (desktop-macos.yml mode=full, arm64 + x86_64).
- Kết quả: THÀNH CÔNG (arm64 + x86_64, Verify dmg đạt; sign bỏ qua). Artifact: hst-office-macos-arm64-dmg-44849216324, hst-office-macos-x86_64-dmg-44849216324.

## Kết quả các đợt
- batch-01: Backspace, templates-dialog ĐẠT; image-align c71b79d1 lỗi 3 ca (sửa ở 43378535, đạt trong batch-03).
- batch-02: ctrl-alt-q ĐẠT; border lỗi 1 ca (độ dung sai test, sửa 5cc3819c → batch-05); image-edits lỗi 1 ca (→ batch-06); 9 test hồi quy và core_layout ĐẠT. Gói: MSI q261121-071801-8349, Linux q261121-074515-2780 (pin). Kiểm tĩnh tooltip Writer: "Công thức mới (Ctrl+Alt+Q)".
- batch-03: cả 4 ĐẠT (image-align 43378535, win-altgr, ctrl-alt-q 952cf53a, modal-dialog). Gói: MSI q261121-080951-a579, Linux q261121-081001-4876 (pin).
- batch-04: guard 30f49464 và OMML add8c20f ĐẠT. Gói: MSI q261121-091526-f05b, Linux q261121-091530-c467 (pin).
- shells/uiwriter2/uiwriter11: lỗi có sẵn trên nền, không do batch.

## Gộp vào rc/1.0.3 (chủ dự án duyệt 09:34 và 10:05; S0 push vì phiên này bị chặn push rc)
- d154ae2a: 13 nhánh + image-align 076326ee (sửa harness: script Windows dùng uno_main_thread_load). Tạm bỏ uno-store vì test của nó làm hỏng các test update khi chạy chung bộ.
- 66dfcabf: + uno-store a1462ffb (chủ nhánh sửa theo bản nháp addCleanup của tôi).
- 01189e31: + guard 30f49464 + OMML add8c20f (job e4c1 4/4 đạt).
- Mỗi bước: fuzz 0, gla11y 0 fatal, bộ unit chỉ lỗi test_pdf_open hold (giống nền).
- Job trên rc d154ae2a: xanh q261121-100557-152b 5/5; MSI q261121-100559-d0e5; Linux q261121-100601-2a96 (pin).

## batch-05 (gửi 11:59) — build/batch-05 @234f790e, đỏ @7ac8888a
- OMML 659ea57e, border 5cc3819c, statusbar 189fbdad (chứa tex-notice). Job: MSI 005d, xanh 43e5, gói 66a9, đỏ fb3d.
- Kết quả: cả 3 ĐẠT. Đỏ lỗi đúng chỗ. MSI q261121-115935-005d và Linux q261121-115946-66a9 (pin).
- Đã gộp tại máy thành 4affbbe9 (rc 01189e31 + 3 merge), nằm trên build/rc-1.0.3-next; chờ S0 push.
## batch-06 (đang gom): image-edits a45600f6 (đỏ bba706e3); chờ web-paste, autosave.

## Dọn dẹp
- Đã xoá 6 thư mục out đã bỏ pin (batch-02/03/04); /data còn 21 GB. Vẫn pin: rc d154ae2a (d0e5, 2a96), batch-05 (005d, 66a9).
- Đã gỡ các worktree của tôi dưới /home/wt; mọi nhánh build đều đã push.

Status: DONE_WITH_CONCERNS
Summary: Đã build và kiểm 5 đợt cùng 1 lần macOS. rc/1.0.3 tiến từ b1b94421 lên 01189e31 (S0 push); 4affbbe9 (batch-05) chờ push. Batch-06 đang gom.
Concerns/Blockers:
- Phiên này bị chặn push rc/1.0.3 và push lên nhánh của agent khác; S0 push thay theo SHA.
- test_pdf_open hold lỗi khi chạy cả bộ, cả trên nền.
- shells/uiwriter2/uiwriter11 lỗi có sẵn trên nền.
- /data sát sàn 17 GB.

## Tiếp sau (21/11 chiều – 22/11 sáng)
- batch-06 (build/batch-06 @bb1532c9): image-edits a45600f6 + web-paste c4ce9eae. Xanh d288 48/49; lỗi sc testFunctionsODS cũng có y hệt trên nền (đối chứng e506) → ĐẠT. Đỏ f656 lỗi đúng chỗ. Khoảng trống: sd_import_tests-smartart không chạy được vì regex tên test của hàng đợi không nhận "-" (một dòng trong queue_store.py của hạ tầng; tôi không sửa).
- Gộp sẵn batch-06 lên rc 4efb9498 (đã có coat): b784955a, fuzz 0 571/571.
- batch-07 = ỨNG VIÊN PHÁT HÀNH, SHA 864eb920 = b784955a + autosave c789dfb5 + docs/readme 3021b789. Xanh af27 7/7, đỏ 0ef5 lỗi đúng chỗ, fuzz 0 574/574, unit giống nền. Gói phát hành (pin):
  - MSI q261121-174033-3b16 (sha256 c2fec310…af72);
  - Linux q261121-174039-4ce4 (.deb b72eb21b…, .rpm 94dc9bc0…, .AppImage 526c2646…).
- macOS:
  - Trên build/batch-07 (run 44895476520): arm64 đạt; x86 lượt 1 chạm trần 5 giờ, lượt 2 S0 huỷ. Ref không phải main nên job sign bị bỏ qua.
  - Trên main @e49bc7fb (run 44922609657): build và sign đều đạt cả 2 kiến trúc, đã notarize, staple và qua spctl. dmg sha256: arm64 9ac13e35…5e70, x86_64 8189a195…c158.
- Tab probe 44922182163 (guard): cửa sổ thường ĐẠT; toàn màn hình KHÔNG ĐẠT (wizard onscreen=false sau khi mở tab mới).
- macOS main @3690dce0 (có bản sửa toàn màn hình của guard), run 44930120051: build và sign ĐẠT cả 2 kiến trúc (Developer ID, notarize Accepted, staple, spctl). Info.plist 1.0.3. dmg đã ký: arm64 sha256 740acb91f64a568b16f4658509c67b992748d0c0c15125f2073e6e8ed9c3cb9e, x86_64 1389c256f0116f0bf4513b89688ce1063d13350007b9d50028bae986419476ac. Artifact của 44922609657 không dùng để phát hành.
- Tab probe 44956207481 trên 44930120051: cửa sổ thường và toàn màn hình đều ĐẠT. Lưu ý: probe tự chọn dmg arm64 CHƯA ký (pattern '*macos*arm64*' và lấy tệp đầu tiên tìm thấy); app bên trong giống hệt bản đã ký.

Status: DONE_WITH_CONCERNS
Summary: Đã build, kiểm và gộp 7 đợt. Ứng viên 864eb920 đã vào rc/1.0.3 với gói Windows/Linux đã pin. macOS 3690dce0 đã ký và notarize cả 2 kiến trúc, tab probe đạt cả cửa sổ thường lẫn toàn màn hình.
Concerns/Blockers:
- Phiên này không được push rc; S0 push theo SHA tôi gửi.
- sd_import_tests-smartart chưa chạy (regex của hàng đợi).
- Tab probe chưa chạy trên dmg đã ký (do pattern của workflow).
- /data còn 19 GB.
