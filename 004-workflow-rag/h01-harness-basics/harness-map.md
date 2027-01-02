# Sơ đồ harness và phần nào do ai làm

Harness là chương trình bao quanh model: model chỉ đề xuất text hoặc tool call, còn harness quyết định chạy hay không, chạy thế nào, ghi lại gì và dừng khi nào.

```
Người dùng
   |
   v
[Loop controller] --gửi request--> [Context manager] --> (Model: đề xuất text/tool call)
      ^                                                      |
      |                                                      v
      +---- kết quả tool <---- [Permissions + hooks] <---- [Tool registry + executor]
      |                                                      |
      +---- dừng khi hết lượt/token/thời gian <---- [Limits] |
      +---- ghi từng bước <-------------------------- [Tracer]
                                     [State + memory] lưu plan, ghi chú, kết quả cũ
```

| Phần | Model đề xuất | Harness thực thi / kiểm soát | Chỗ trong repo |
|---|---|---|---|
| Loop controller | Chọn gọi tool hay trả lời cuối | Gọi model theo lượt, đọc stop reason, quyết định tiếp tục hay dừng | `003-agent/agent/loop.py` |
| Tool registry + executor | Gửi tên tool và tham số | Kiểm tra tham số, thực thi thật, trả kết quả hoặc lỗi | `003-agent/agent/tools.py` |
| Context manager | Không tự sửa lịch sử | Dựng prompt mỗi lượt, cắt bớt kết quả cũ khi vượt ngưỡng, ghi `NOTES.md` | `build_prompt`, `clean_context` trong `003-agent/agent/loop.py` |
| Skill loader | Chọn skill theo tên/mô tả | Quét thư mục skill lúc khởi động, nạp `SKILL.md` và file phụ khi được chọn | Codex CLI `.agents/skills` (xem H02) |
| Permissions + hooks | Đề xuất hành động, không tự cấp quyền | Chặn/cho phép/hỏi người duyệt trước mỗi tool; deny thắng ask thắng allow | `003-agent/agent/hooks.py`, `permissions.json` |
| Limits | Không quyết định giới hạn | Cắt theo `max_turns`, `max_tokens`, `deadline`, repeat guard | `003-agent/agent/loop.py` |
| State + memory | Đọc lại phần được đưa vào prompt | Lưu plan, ghi chú, lịch sử ra `state.json` và `NOTES.md` | `003-agent/a05-context-memory/` |
| Tracer | Không tự ghi log | Ghi model call, permission, tool result, limit, stop reason | `trace.jsonl`, `003-agent/a08-observability/` |

## Cấu hình quyền và giới hạn đã thử

- `harness-config.json`: mode `execute`, không bật `--approve write_file`, giới hạn 3 lượt/30.000 token/240 giây; `permissions.json` của harness chặn `delete_file`, chặn path ra ngoài workspace, chặn ghi file test/`.git`, chỉ cho `run_shell` chạy `pytest`.
- `logs/permission-matrix.txt`: gọi trực tiếp `pre_tool_use` với 8 ca (đọc file, ghi file cần duyệt, xoá file, shell pytest, shell `rm -rf`, path ra ngoài, file test được bảo vệ, mode plan) và in đúng decision/reason.
- `logs/limit-run.jsonl`: chạy thật `003-agent/agent/loop.py` với `--max-turns 1`, dừng `max_turns` sau lượt đầu và không tuyên bố hoàn thành.
- Log model thật gọi `write_file` 4 lần không có `--approve` bị chặn `needs_human_approval` nằm ở `../../003-agent/a06-guardrails/logs/write-without-approval.jsonl`; lần có duyệt ghi được file ở `../../003-agent/a01-agent-loop/logs/normal-run.jsonl`.
