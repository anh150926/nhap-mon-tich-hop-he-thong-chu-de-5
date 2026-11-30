# Dữ liệu sinh khi chạy

TV1 chốt đường dẫn ở CFG01, TV3 tạo thư mục/DB qua RUN01.

Khi triển khai, mỗi profile có một thư mục riêng:

```text
runtime/
├── p2p_3app/
├── p2p_4app/
├── hub_3app/
└── hub_4app/
```

Các thư mục con/DB/log này **chưa được tạo bởi demo**; sinh khi script chạy thật. Mỗi app sở hữu academic.db, lms.db, finance.db hoặc notification.db; Hub sở hữu hub_logs.db. Không đọc chéo DB.

Chỉ README này được giữ trong Git. Dữ liệu runtime bị ignore; bằng chứng cần nộp phải xuất thành JSON/TXT/ảnh dưới evidence. Không sao chép file DB rỗng để coi là seed/test đã đạt. reset_demo.py hiện chỉ là khung và không xóa dữ liệu.
