# Bộ nhớ và thời gian khi mở/lưu tệp 100–200 MB: dừng theo quyết định của chủ sở hữu, chuyển sang 1.0.3

Ngày 2026-11-15, từ 10:50 đến 11:05 (giờ Asia/Saigon). Công việc dừng sớm vì coordinator báo quyết định của chủ sở hữu: việc tối ưu cho tệp 100–200 MB chuyển sang 1.0.3. Không có build nào được gửi, không push nhánh, không `train add`.

## Đã làm

- Đọc báo cáo trước ([debugger-261115-0035-large-office-open.md](debugger-261115-0035-large-office-open.md)), quy tắc chung và README.
- Viết bộ đo theo từng giai đoạn và bộ sinh tệp tổng hợp 100/200 MB. Hiện để ở `/data/hst-agents/large-file-memory/keep/`, chưa commit vào nhánh nào:
  - `large_file_fixtures_huge.py` sinh tệp ở cỡ mục tiêu bằng `sized()` của large_file_fixtures_sized.py. Có 5 loại:
    - `xlsx-ketoan`: kiểu xuất kế toán/nhân sự, 20 cột, phần lớn là chuỗi khác nhau, mỗi trang tính tối đa 500 000 dòng, có một dòng SUM;
    - `xlsx-congthuc`: 7 công thức mỗi dòng (gồm VLOOKUP, IF, TEXT), có kết quả lưu sẵn và công thức dùng chung;
    - `docx-images`, `docx-text`, `pptx-images`: dùng lại bộ sinh đã có.
  - `large-file-memory.py` cùng `large_file_memory_client.py` đo cho mỗi tệp:
    - thời gian và RSS đỉnh theo từng giai đoạn: mở, rảnh, nghỉ 5 s, cuộn/gõ, AutoRecovery, lưu bằng định dạng gốc, lưu ODF;
    - trên Windows thêm commit (PagefileUsage);
    - trên Linux, `--memory-max 8G` chạy văn phòng trong một systemd scope có MemoryMax và không swap, rồi báo `memory.peak` và `oom_kill`.
  - `run-lin.sh` chạy bộ đo dưới Xvfb :88 với nice 19, dùng gói của train/1.0.2-020 (job q261115-092330-8174).
- Chạy thử trên Linux (gói train-020, xlsx-sheets 10 MB):

  | Giai đoạn | Kết quả |
  |---|---|
  | Mở | 4,3 s, RSS 722 MB |
  | Cuộn/gõ | trung vị 0,02/0,03 s |
  | AutoRecovery | 1,0 s, ghi 11,9 MB, RAM lên 750 MB, nhưng giao diện đứng **20,8 s** |

  Con số 20,8 s khớp với mức 11–21 s mà báo cáo trước đã đo.
- Sinh được `xlsx-ketoan-100mb.xlsx` (99 MB, 604 842 dòng, khoảng 12 triệu ô) trước khi dừng. Tệp chưa được mở để đo.

## Lỗi bộ đo cần sửa trước khi dùng lại

Bước lưu ra `.xlsx` bị lỗi `IOException 0x81a`. Nguyên nhân: driver truyền đường dẫn tương đối (`runs/smoke/...`) cho `systemPathToFileUrl`. Cách sửa là dùng `os.path.abspath` cho `--out`/`--save-dir`. Vì lỗi này, chưa có số đo nào cho giai đoạn lưu.

## Đã dọn

- Đã dừng bộ sinh tệp. Không còn tiến trình nào của tôi (không còn Xvfb :88, không còn soffice).
- Đã xóa tệp 100 MB, tệp .tmp 132 MB, gói đã bung (693 MB) và các thư mục chạy. `/data/hst-agents/large-file-memory` chỉ còn `keep/` (52 KB).
- Đã gỡ worktree và nhánh cục bộ `fix/large-file-memory`. Nhánh này chưa có commit nào và chưa từng được push.
- Không đụng tới HST1, HST3, HST4, HST5. Không tạo tệp nào trên các máy Windows.
- Đã cài gói `heaptrack` (apt) trên máy dev để phân rã bộ nhớ. Gói vẫn còn trên máy.

## Kế hoạch cho 1.0.3 (để người sau tiếp tục)

1. **Đo**
   - Sửa lỗi đường dẫn ở trên, đưa 3 tệp trong `keep/` vào `scripts/perf/`, rồi sinh 10 tệp (5 loại × 100/200 MB, khoảng 1,5 GB, đặt trên /data).
   - Linux: chạy một lần không giới hạn và một lần với `--memory-max 8G`, chỉ cho những tệp có đỉnh vượt 6 GB.
   - Windows: chạy trên HST1/HST3 bằng MSI của train và báo commit đỉnh. Khi HST3 đang build thì không đo trên đó.
   - Ước lượng khoảng 1 ngày máy.
2. **Phân rã bộ nhớ**
   - Gói phát hành đã bị strip. heaptrack chỉ gán được bộ nhớ theo thư viện và theo các hàm export, ví dụ ScColumn, ScFormulaCell, ScDocumentImport.
   - Muốn tính hệ số chi tiết thì cần một trong hai: một bản build có symbol trên VM103 (phải xin coordinator), hoặc đo theo kiểu thay đổi từng biến: số ô, số chuỗi khác nhau, số công thức, số ảnh, số slide, mỗi lần đo chênh lệch RSS.
   - Các nghi vấn cần kiểm:
     - ảnh 12 MP sau khi giải nén chiếm khoảng 48 MB mỗi ảnh (giới hạn GraphicMemoryLimit, swap-out ảnh);
     - preview cho mọi slide;
     - các bản sao tạo ra khi lưu/autosave;
     - chuỗi dùng chung (shared strings);
     - xlsx-sheets 10 MB đã chiếm 722 MB, tức khoảng 70 lần cỡ tệp.
3. **Sửa (thiết kế gửi coordinator trước khi làm)**
   - AutoRecovery/lưu không chặn giao diện. Bằng chứng hiện có: đứng 20,8 s dù chỉ ghi trong 1 s, và mẫu gdb trước đó nằm ở SvXMLExport trên luồng chính.
   - Giải nén ảnh lười.
   - Không tạo preview cho mọi slide.
   - Thông báo "Tệp rất lớn, cần khoảng X GB RAM" khi dự đoán vượt RAM trống. Đây là thay đổi giao diện, cần coordinator duyệt.

## Câu hỏi mở

1. Ở 1.0.3 có được cấp một bản build Linux có symbol (không strip) trên VM103 để chạy heaptrack không?
2. Có gỡ `heaptrack` khỏi máy dev không, hay giữ lại cho 1.0.3?
3. Có commit 3 script trong `keep/` vào một nhánh 1.0.3 ngay bây giờ (chỉ thêm tệp trong scripts/perf, không cần build) không, hay để nguyên cho đến khi bắt đầu 1.0.3?

Status: DONE_WITH_CONCERNS
Summary: Đã dừng theo quyết định của chủ sở hữu. Đã có bộ đo theo giai đoạn và bộ sinh tệp 100/200 MB (lưu ở keep/), và một số đo thử xác nhận AutoRecovery làm đứng giao diện 20,8 s; tệp lớn và tiến trình đã dọn, không build, không push.
Concerns/Blockers: Chưa có số đo cho tệp 100–200 MB. Bộ đo còn lỗi đường dẫn tương đối ở bước lưu. heaptrack vẫn cài trên máy dev.
