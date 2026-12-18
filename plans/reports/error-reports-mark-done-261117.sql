\set ON_ERROR_STOP 1
BEGIN;
CREATE TEMP TABLE plan(id bigint PRIMARY KEY, old_status text, new_status text, new_note text, old_rev int) ON COMMIT DROP;
INSERT INTO plan
SELECT r.id, r.status,
       CASE WHEN r.id IN (2,20,21,22) THEN 'ignored' ELSE 'resolved' END,
       CASE WHEN r.id IN (2,20,21,22)
            THEN 'Bản cũ (beta/1.0.1), không đủ dữ liệu chẩn đoán; nếu còn gặp trên 1.0.2 xin gửi lại báo lỗi.'
            ELSE 'Đã sửa trong HST Office 1.0.2 (phát hành 16/11/2026)' END,
       r.revision
FROM error_reports r
WHERE r.id IN (1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24)
  AND ((r.id = 1 AND r.status = 'resolved') OR (r.id IN (2,3) AND r.status = 'in_progress')
       OR (r.id BETWEEN 4 AND 24 AND r.status = 'new'))
FOR UPDATE OF r;
DO $$ BEGIN IF (SELECT count(*) FROM plan) <> 24 THEN RAISE EXCEPTION 'plan rows %, expected 24', (SELECT count(*) FROM plan); END IF; END $$;

INSERT INTO error_report_events(report_id, at, actor_email, from_status, to_status)
SELECT id, now(), 'claude-agent (chủ sở hữu duyệt 17/11)', old_status, new_status FROM plan WHERE old_status <> new_status;

INSERT INTO audit_log(at, actor_id, actor_email, action, target_type, target_id, target_label, changes, result, ip, request_id)
SELECT now(), NULL, 'claude-agent (chủ sở hữu duyệt 17/11)', 'error-reports.update', 'error_report', p.id::text,
       'HSTO-' || lpad(p.id::text, 6, '0'),
       (CASE WHEN p.old_status <> p.new_status THEN jsonb_build_array(jsonb_build_object('key','status','label','Trạng thái',
             'before', CASE p.old_status WHEN 'new' THEN 'Mới' WHEN 'in_progress' THEN 'Đang xử lý' WHEN 'resolved' THEN 'Đã xử lý' END,
             'after', CASE p.new_status WHEN 'resolved' THEN 'Đã xử lý' ELSE 'Bỏ qua' END)) ELSE '[]'::jsonb END)
         || jsonb_build_array(jsonb_build_object('key','note','label','Ghi chú nội bộ','after','Đã sửa')),
       'success', NULL, 'claude-261117-triage'
FROM plan p;

DO $$
DECLARE n int;
BEGIN
  UPDATE error_reports r SET
    status = p.new_status,
    handled_at = CASE WHEN p.new_status = 'resolved' THEN coalesce(CASE WHEN p.old_status = 'resolved' THEN r.handled_at END, now()) ELSE NULL END,
    note = p.new_note,
    revision = r.revision + 1
  FROM plan p WHERE r.id = p.id AND r.status = p.old_status AND r.revision = p.old_rev;
  GET DIAGNOSTICS n = ROW_COUNT;
  IF n <> 24 THEN RAISE EXCEPTION 'updated %, expected 24', n; END IF;
  RAISE NOTICE 'updated % rows', n;
END $$;
SELECT (SELECT count(*) FROM error_report_events WHERE at = now()) AS new_events, (SELECT count(*) FROM audit_log WHERE request_id = 'claude-261117-triage') AS new_audit;
COMMIT;
