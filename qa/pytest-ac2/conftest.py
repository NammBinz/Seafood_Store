import os
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# Mở Chrome ở chế độ ẩn cho từng test, giữ lại driver để chụp ảnh khi lỗi rồi đóng Chrome sau test.
@pytest.fixture
def browser(request):
    # Tạo cấu hình cho Chrome khi chạy test.
    options = Options()
    # Chạy Chrome ẩn và đặt kích thước cửa sổ cho trang kiểm thử.
    options.add_argument('--headless=new')
    options.add_argument('--window-size=1920,1080')
    # Cấu hình Chrome để chạy trên môi trường CI và kết nối trực tiếp tới web QA.
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--no-proxy-server')
    # Tiếp tục khi DOM sẵn sàng, sau đó chờ phần tử cần thiết ở fixture shop.
    options.page_load_strategy = 'eager'
    # Lấy đường dẫn ChromeDriver nếu đã cấu hình trong biến môi trường.
    driver_path = os.environ.get('CHROMEDRIVER_PATH')
    # Mở Chrome bằng driver được chỉ định hoặc cấu hình mặc định của Selenium.
    driver = webdriver.Chrome(options=options, service=Service(driver_path) if driver_path else Service())
    # Giới hạn thời gian tải trang và lưu driver để chụp ảnh khi test thất bại.
    driver.set_page_load_timeout(30)
    request.node.browser = driver
    # Cung cấp trình duyệt cho test; sau khi test kết thúc thì đóng Chrome.
    yield driver
    driver.quit()


# Mở /shop và chờ ô từ khóa hiển thị trước khi test.
@pytest.fixture
def shop(browser):
    # Lấy địa chỉ QA từ biến môi trường, mặc định dùng localhost cổng 8081.
    base = os.environ.get('QA_BASE_URL', 'http://localhost:8081').rstrip('/')
    # Mở trang cửa hàng và chờ tối đa 15 giây cho ô từ khóa hiển thị.
    browser.get(base + '/shop')
    WebDriverWait(browser, 15).until(EC.visibility_of_element_located((By.NAME, 'keyword')))
    # Trả trình duyệt đã mở cửa hàng cho từng test case.
    return browser


# Đọc kết quả pytest và lưu ảnh theo tên test nếu phần thực thi của test thất bại.
# Lưu vào qa/results/pytest-ac2/screenshots/
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Đợi pytest tạo báo cáo cho giai đoạn hiện tại rồi lấy kết quả.
    outcome = yield
    report = outcome.get_result()
    # Nếu bước thực thi test thất bại và có trình duyệt thì chụp ảnh.
    if report.when == 'call' and report.failed and hasattr(item, 'browser'):
        # Chọn thư mục ảnh theo cấu hình hoặc dùng thư mục báo cáo mặc định.
        folder = Path(os.environ.get('QA_REPORT_DIR', 'qa/results/pytest-ac2')) / 'screenshots'
        # Tạo thư mục nếu chưa có, đổi ký tự đặc biệt trong tên test rồi lưu ảnh PNG.
        folder.mkdir(parents=True, exist_ok=True)
        name = re.sub(r'[^A-Za-z0-9_-]', '_', item.name)
        item.browser.save_screenshot(str(folder / (name + '.png')))
