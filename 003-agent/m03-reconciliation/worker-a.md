Nên giữ `write_file` ở mức `ask`.
- `permissions.json:13` yêu cầu người duyệt trước mọi ghi file.
- `hooks.py:26-30` chặn đường dẫn ngoài workspace và protected paths, nhưng không loại bỏ mọi rủi ro ghi nhầm.
- `hooks.py:42-45` chỉ giới hạn nội dung quá lớn rồi vẫn yêu cầu phê duyệt; đổi sang `auto` sẽ bỏ lớp kiểm soát cuối này.
