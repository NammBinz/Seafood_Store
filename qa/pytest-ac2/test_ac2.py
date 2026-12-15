# Từ thư mục gốc của project, bật web QA trong PowerShell:
# powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\qa\Start-QaApp.ps1
# Đợi log Tomcat started on port 8081, giữ terminal này mở.
# Mở PowerShell thứ hai tại thư mục gốc để chạy test:
# py -m pytest qa/pytest-ac2/test_ac2.py -v `
#     --html=qa/results/pytest-ac2/report.html --self-contained-html `
#     --junitxml=qa/results/pytest-ac2/junit.xml
# Mở report.html để xem báo cáo và dùng junit.xml để nhập kết quả vào AIO.

# git add qa/pytest-ac2/test_ac2.py qa/pytest-ac2/ci-seed.sql
# git commit -m "Cập nhật kiểm thử và dữ liệu AC2"
# git push origin test/pytest-ac2


"""Kiểm thử cửa hàng với bộ dữ liệu cố định; không sửa dữ liệu ứng dụng."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TOM = 'Tôm sú Cà Mau'
DANH_MUC_SAN_PHAM = {
    TOM,
    'Tôm hùm Alaska',
    'Cua gạch Cà Mau',
    'Ghẹ xanh Phú Quốc',
    'Mực ống Nha Trang',
    'Cá hồi phi lê',
    'Nghêu Bến Tre',
    'Ốc hương',
}


# Đọc tên các sản phẩm đang hiển thị
def lay_ten_san_pham(browser):
    # Tìm tất cả phần tử có class menu-ten nằm bên trong phần tử có class menu-card.
    product_elements = browser.find_elements(By.CSS_SELECTOR, '.menu-card .menu-ten')
    result = []
    # Lấy nội dung văn bản của phần tử HTML rồi xóa khoảng trắng ở đầu và cuối chuỗi
    for element in product_elements:
        product_name = element.get_attribute('textContent').strip()
        result.append(product_name)
    return result


# Điền giá trị, bấm Lọc và chờ trang kết quả tải xong.
def loc_san_pham(browser, **values):
    form = browser.find_element(By.CSS_SELECTOR, 'form[method="get"]')

    for field, value in values.items():
        # Tìm ô nhập liệu bên trong form, dựa vào tên field hiện tại.
        input_field = form.find_element(By.NAME, field)
        input_field.clear()
        # Nhập dữ liệu tương ứng vào ô nhập liệu
        input_field.send_keys(str(value))

    # Tìm nút Lọc và bấm
    filter_button = form.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
    filter_button.click()

    # Chờ tối đa 15 giây cho mỗi lần gọi until().
    wait = WebDriverWait(browser, 15)
    # Chờ phần tử của trang cũ mất hiệu lực
    wait.until(EC.staleness_of(form))
    # Chờ ô nhập từ khóa được tìm thấy và hiển thị trên trang.
    wait.until(EC.visibility_of_element_located((By.NAME, 'keyword')))


# Xóa lọc và chờ ô từ khóa của trang mới hiển thị.
def xoa_bo_loc(browser):
    old_keyword_input = browser.find_element(By.NAME, 'keyword')
    # Tìm liên kết có nội dung chữ là Xóa lọc và click.
    reset_link = browser.find_element(By.LINK_TEXT, 'Xóa lọc')
    reset_link.click()

    # Chờ tối đa 15 giây cho mỗi lần gọi until().
    wait = WebDriverWait(browser, 15)
    # Chờ phần tử của trang cũ mất hiệu lực
    wait.until(EC.staleness_of(old_keyword_input))
    # Chờ ô từ khóa của trang mới hiển thị.
    wait.until(EC.visibility_of_element_located((By.NAME, 'keyword')))


# Chọn tab loại hải sản theo tên hiển thị và chờ trang cập nhật.
def chon_loai_san_pham(browser, name):
    old_keyword_input = browser.find_element(By.NAME, 'keyword')
    # Tạo biểu thức XPath để tìm đúng nút danh mục.
    tab_xpath = (
        "//a[contains(concat(' ', normalize-space(@class), ' '), ' filter-tab ') "
        f"and normalize-space()='{name}']"
    )
    # Selenium tìm danh mục bằng XPath rồi click
    category_link = browser.find_element(By.XPATH, tab_xpath)
    category_link.click()

    # Chờ tối đa 15 giây cho mỗi lần gọi until().
    wait = WebDriverWait(browser, 15)
    # Chờ phần tử của trang cũ mất hiệu lực
    wait.until(EC.staleness_of(old_keyword_input))
    # Chờ ô từ khóa của trang mới hiển thị.
    wait.until(EC.visibility_of_element_located((By.NAME, 'keyword')))


#################### TEST CASES ####################

# SS-TC-21: Lọc kết hợp chỉ ra Tôm sú Cà Mau giá 280.000đ.
# Xóa lọc khôi phục đủ 8 sản phẩm.
def test_SS_TC_21_loc_ket_hop(shop):
    # Click tab danh mục Tôm và chờ trang cập nhật
    chon_loai_san_pham(shop, 'Tôm')
    # Tìm các ô nhập liệu, xóa nội dung cũ, nhập nội dung mới và bấm Lọc.
    loc_san_pham(
        shop,
        keyword='Tôm',
        origin='Cà Mau',
        minPrice=200000,
        maxPrice=300000,
    )

    # Gọi hàm lay_ten_san_pham() để lấy danh sách tên sản phẩm sau khi lọc.
    product_names = lay_ten_san_pham(shop)
    # So sánh -> tiếp tục / thất bại.
    assert product_names == [TOM]

    # Tìm phần tử HTML chứa giá sản phẩm rồi lấy nội dung lưu vào price_text.
    price_element = shop.find_element(By.CSS_SELECTOR, '.menu-card .menu-gia')
    price_text = price_element.get_attribute('textContent')
    
    # Biến đổi giá hiển thị tìm được thành chuỗi số nguyên để so sánh.
    actual_price = price_text.replace('.', '').replace('đ', '').strip()
    assert actual_price == '280000'

    # Bấm xóa lọc
    xoa_bo_loc(shop)
    # Lấy danh sách tên sản phẩm chuyển thành tập hợp
    restored_products = set(lay_ten_san_pham(shop))
    assert restored_products == DANH_MUC_SAN_PHAM


# SS-TC-22: Từ khóa không khớp hiển thị thông báo không có kết quả.
# Xóa lọc khôi phục đủ 8 sản phẩm.
def test_SS_TC_22_khong_co_ket_qua(shop):
    # Nhập từ khóa không tồn tại trong dữ liệu QA rồi bấm Lọc.
    loc_san_pham(shop, keyword='khongcotensanpham_qa_987654')

    product_names = lay_ten_san_pham(shop)
    # Nếu thấy sản phẩm thì case fail
    assert product_names == []

    # Tìm phần tử HTML có class empty-result.   <div class="empty-result">Không tìm thấy sản phẩm</div>
    empty_result_message = shop.find_element(By.CSS_SELECTOR, '.empty-result')
    # Kiểm tra phần tử empty-result có đang hiển thị không.
    assert empty_result_message.is_displayed()

    xoa_bo_loc(shop)


# SS-TC-23: Cửa hàng chỉ hiển thị 8 sản phẩm đang bán và còn hàng.
# Tìm riêng sản phẩm hết hàng hoặc ngừng bán vẫn không thấy.
def test_SS_TC_23_san_pham_con_ban(shop):
    # Lấy tập hợp tên sản phẩm đang hiển thị
    available_products = set(lay_ten_san_pham(shop))

    # Kiểm tra tập hợp sản phẩm thực tế có đúng với mong đợi không.
    # Nếu không thì case fail và in ra thông báo lỗi
    assert available_products == DANH_MUC_SAN_PHAM, (
        'Kiểm tra lại tám sản phẩm và tồn kho trong dữ liệu QA.'
    )

    # Tên sản phẩm không được phép hiển thị
    hidden_products = (
        'QA_261206a Tôm sú hết hàng',
        'QA_261206a Tôm sú ngừng bán',
    )
    for product_name in hidden_products:
        # Nhập tên sản phẩm đang được duyệt vào ô từ khóa và bấm Lọc.
        loc_san_pham(shop, keyword=product_name)

        # Lấy danh sách sản phẩm tìm thấy.
        matching_products = lay_ten_san_pham(shop)

        # Kiểm tra danh sách kết quả phải rỗng.
        assert matching_products == [], (
            f'Sản phẩm không đủ điều kiện đang hiển thị: {product_name}'
        )
        xoa_bo_loc(shop)


# SS-TC-24: Tìm đúng tên Tôm sú Cà Mau trả về một sản phẩm có xuất xứ Cà Mau.
def test_SS_TC_24_tim_dung_ten(shop):
    # Tìm kiếm từ khóa Tôm sú Cà Mau
    loc_san_pham(shop, keyword=TOM)

    # Lấy danh sách tên sản phẩm tìm thấy
    product_names = lay_ten_san_pham(shop)
    assert product_names == [TOM]


# SS-TC-25: Tên viết hoa không dấu và tên đầy đủ có dấu phải trả về cùng một sản phẩm.
def test_SS_TC_25_tim_khong_dau(shop):
    # Tìm sản phẩm bằng từ khóa không dấu, viết hoa.
    loc_san_pham(shop, keyword='TOM SU CA MAU')
    # Lấy danh sách tên sản phẩm tìm thấy và so sánh với tên đầy đủ có dấu.
    names_without_accents = lay_ten_san_pham(shop)
    assert names_without_accents == [TOM], (
        'Tìm không dấu, viết hoa phải tìm được Tôm sú Cà Mau (SS-2).'
    )

    # Tìm sản phẩm bằng từ khóa đầy đủ có dấu.
    loc_san_pham(shop, keyword=TOM)
    # Lấy danh sách tên sản phẩm tìm thấy và so sánh với tên đầy đủ có dấu.
    names_with_accents = lay_ten_san_pham(shop)
    assert names_with_accents == [TOM]


# SS-TC-26: Khoảng trắng ở đầu và cuối từ khóa, xuất xứ không làm thay đổi kết quả lọc.
def test_SS_TC_26_bo_khoang_trang(shop):
    # Tìm sản phẩm bằng từ khóa có khoảng trắng ở đầu và cuối.
    loc_san_pham(
        shop,
        keyword='  Tôm sú Cà Mau  ',
        origin='  Cà Mau  ',
    )

    # Lấy danh sách tên sản phẩm tìm thấy và so sánh với tên đầy đủ có dấu.
    product_names = lay_ten_san_pham(shop)
    assert product_names == [TOM]


# SS-TC-27: Chọn loại Tôm chỉ trả về Tôm sú Cà Mau và Tôm hùm Alaska.
def test_SS_TC_27_loc_loai(shop):
    # Chọn tab danh mục Tôm
    chon_loai_san_pham(shop, 'Tôm')

    # Lưu danh sách tên sản phẩm tìm thấy thành tập hợp
    actual_products = set(lay_ten_san_pham(shop))
    # Tạo tập hợp tên sản phẩm mong đợi
    expected_products = {TOM, 'Tôm hùm Alaska'}
    # So sánh tập hợp thực tế với tập hợp mong đợi, nếu khác nhau thì case fail.
    assert actual_products == expected_products


# SS-TC-28: Lọc theo xuất xứ Cà Mau chỉ trả về Tôm sú Cà Mau và Cua gạch Cà Mau.
def test_SS_TC_28_loc_xuat_xu(shop):
    # Lọc theo xuất xứ Cà Mau
    loc_san_pham(shop, origin='Cà Mau')

    # Lưu danh sách tên sản phẩm tìm thấy thành tập hợp
    actual_products = set(lay_ten_san_pham(shop))
    # Tạo tập hợp tên sản phẩm mong đợi
    expected_products = {TOM, 'Cua gạch Cà Mau'}
    # So sánh tập hợp thực tế với tập hợp mong đợi, nếu khác nhau thì case fail.
    assert actual_products == expected_products


# SS-TC-29: Kiểm tra sản phẩm đúng hai mốc giá.
# Thu hẹp khoảng giá 1 đồng ở mỗi đầu thì hai sản phẩm ở biên bị loại.
def test_SS_TC_29_gia_tri_bien(shop):
    # Lọc sản phẩm theo khoảng giá
    loc_san_pham(shop, minPrice=220000, maxPrice=380000)

    # Lấy tập hợp tên sản phẩm đang hiển thị
    products_at_boundaries = set(lay_ten_san_pham(shop))
    # Tạo tập hợp tên sản phẩm mong đợi
    expected_products = {
        'Mực ống Nha Trang',
        TOM,
        'Ốc hương',
        'Cá hồi phi lê',
    }
    # So sánh tập hợp thực tế với tập hợp mong đợi, nếu khác nhau thì case fail.
    assert products_at_boundaries == expected_products

    # Thu hẹp khoảng giá 1 đồng ở mỗi đầu thì hai sản phẩm ở biên bị loại.
    loc_san_pham(shop, minPrice=220001, maxPrice=379999)
    products_inside_boundaries = set(lay_ten_san_pham(shop))
    # Tạo tập hợp tên sản phẩm mong đợi
    expected_products_inside = {TOM, 'Ốc hương'}
    # So sánh tập hợp thực tế với tập hợp mong đợi, nếu khác nhau thì case fail.
    assert products_inside_boundaries == expected_products_inside


# SS-TC-30: Giá tối thiểu lớn hơn giá tối đa cho danh sách rỗng.
# Xóa lọc khôi phục đủ 8 sản phẩm.
def test_SS_TC_30_gia_min_lon_hon_max(shop):
    # Lọc sản phẩm theo khoảng giá
    loc_san_pham(shop, minPrice=300000, maxPrice=200000)
    # Lấy tập hợp tên sản phẩm đang hiển thị
    product_names = lay_ten_san_pham(shop)
    # Nếu thấy sản phẩm thì case fail
    assert product_names == []

    xoa_bo_loc(shop)
    # Lấy tập hợp tên sản phẩm đang hiển thị
    restored_products = set(lay_ten_san_pham(shop))
    # So sánh tập hợp thực tế với danh mục sản phẩm, nếu khác nhau thì case fail.
    assert restored_products == DANH_MUC_SAN_PHAM