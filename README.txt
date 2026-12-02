LOCAL GROUP AI V1 - WINDOWS

1. Giải nén toàn bộ ZIP vào một thư mục riêng, ví dụ E:\code\local_group_ai.
2. Máy cần Python 3.10 trở lên (https://www.python.org/downloads/). Không cần pip install.
3. Bấm đúp START.bat. Giữ cửa sổ đen mở. Trình duyệt mở http://127.0.0.1:8765.
4. Nếu không tự mở, gõ địa chỉ trên vào Chrome. Ctrl+C để dừng.

Tổng quan: 30 nhóm đọc từ 5 ảnh Facebook ngày 02/12/2026. Tên cùng nhau nhưng số thành viên khác được giữ riêng; chưa có ID/link nên không thể chắc chắn loại trùng tuyệt đối. Các số K và 90+ là số hiển thị làm tròn/ngưỡng dưới. Khu vực chính được phân thủ công, có nhóm liên khu vực. Không cộng số thành viên để suy ra cư dân duy nhất.
Đối thủ: tìm, lọc, sửa, thêm, xóa; nhập link gốc, tương tác TB và giá tham khảo kèm nguồn.
Nhập hàng loạt: dán đoạn văn bản có tên nhóm trên dòng ngay trước dòng số liệu hoặc JSON array. Bấm Phân tích, sửa JSON xem trước, bấm Lưu. Nhóm có link giống hoặc nhóm không link có tên và số liệu giống sẽ được bỏ qua khi nhập; nhóm chưa có link cần kiểm tra thủ công. Không tự động gộp tên giống khác số liệu.
Ollama (không bắt buộc): nếu đã cài và chạy Ollama với model có khả năng đọc ảnh, vào Nhập hàng loạt > Tìm model > chọn model hỗ trợ ảnh > chọn ảnh hoặc Ctrl+V > Đọc ảnh. Phải kiểm tra JSON trước khi lưu. Tính năng chưa kiểm thử với model thật; khả năng và tốc độ tùy model, RAM, GPU. Không tự tải model.
Xuất CSV để mở Excel hoặc Google Sheets. File groups.db được tạo lần đầu và lưu ngay trong thư mục. Sao lưu file khi ứng dụng đã tắt. Xóa file sẽ mất các chỉnh sửa và khởi tạo lại dữ liệu mẫu.

Giới hạn: không tự truy cập Facebook, không thu thập nền, không tự đăng bài hay tăng thành viên. Chỉ nhập dữ liệu được phép sử dụng. Chưa có mô-đun doanh thu, quản lý group, chấm điểm cơ hội tổng hợp hoặc AI viết bài. Dashboard chỉ mô tả quy mô/hoạt động quan sát được, không kết luận cơ hội kinh doanh từ số thành viên. Không yêu cầu mật khẩu, cookie hay OTP. Server chỉ nghe 127.0.0.1, không mở mạng LAN. Không chạy song song hai bản cùng cổng.
