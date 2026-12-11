# Kiểm thử AC2 bằng pytest

10 kiểm thử tương ứng SS-TC-21 đến SS-TC-30. Bộ test chỉ đọc trang cửa hàng, không tạo hay sửa dữ liệu. Chuẩn bị 8 sản phẩm theo bộ dữ liệu AC2; hai sản phẩm hết hàng và ngừng bán phải tồn tại để kiểm tra chúng bị ẩn. Những thay đổi giá hoặc danh mục sẽ cần cập nhật dữ liệu chuẩn và kết quả mong đợi.

Trên Windows, chạy ứng dụng QA ở cổng 8081, sau đó từ thư mục project:

    py -m pip install -r qa/pytest-ac2/requirements.txt
    py -m pytest qa/pytest-ac2 -v --html=qa/results/pytest-ac2/report.html --self-contained-html --junitxml=qa/results/pytest-ac2/junit.xml

Mở `qa/results/pytest-ac2/report.html`; ảnh chụp lúc thất bại nằm trong `qa/results/pytest-ac2/screenshots`. Có thể đặt `QA_BASE_URL` khi dùng địa chỉ khác. Kiểm thử SS-TC-25 sẽ báo lỗi nếu chức năng tìm không dấu chưa được sửa; không sửa trạng thái test chỉ để báo cáo xanh.

Nếu Selenium không tự tìm được ChromeDriver, đặt biến `CHROMEDRIVER_PATH` tới tệp ChromeDriver tương thích với phiên bản Chrome trước khi chạy.

GitHub Actions tạo SQL Server và dữ liệu riêng trên máy CI mới, không kết nối cơ sở dữ liệu trên máy cá nhân. Mỗi lần push, workflow chạy test và lưu báo cáo HTML cùng junit.xml trong mục Artifacts của lần chạy. Chạy thất bại nếu có case không đạt.

File junit.xml là kết quả chạy pytest, có tên các hàm chứa mã case SS_TC_21 đến SS_TC_30. Có thể nhập vào AIO Tests theo định dạng JUnit sau khi đối chiếu mã. Chọn tạo run mới để giữ run thủ công; không chọn tạo case mới khi không khớp mã. Nên thử trước trên cycle riêng, vì thêm run có thể thay đổi số liệu run mới nhất trên dashboard. Kết quả GitHub phản ánh mã đã commit và dữ liệu CI, có thể khác web QA cục bộ.
