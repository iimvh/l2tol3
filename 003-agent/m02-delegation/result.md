003-agent/agent/loop.py:274,262-264 — cao — timeout của `ask_model` có thể vượt thời gian deadline còn lại; deadline chỉ được kiểm tra sau khi model trả về. (quan sát, suy luận)  
003-agent/agent/loop.py:305-321 — vừa — mọi `stop_reason` lạ đều bị coi như `end_turn`, khiến stop reason từ provider bị bỏ sót và agent có thể kết thúc sai. (quan sát, suy luận)  
003-agent/agent/loop.py:256-280 — vừa — chỉ kiểm tra ngân sách token trước lượt; prompt/output của lượt hiện tại có thể làm tổng token vượt `max_tokens`. (quan sát, suy luận)  
Đã kiểm tra xong `003-agent/agent/loop.py` và `003-agent/agent/hooks.py`; không sửa file.
