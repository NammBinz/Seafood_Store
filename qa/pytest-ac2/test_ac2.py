"""Kiểm thử cửa hàng với bộ dữ liệu cố định; không sửa dữ liệu ứng dụng."""

# Từ thư mục gốc của project, bật web QA trong PowerShell:
# powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\qa\Start-QaApp.ps1
# Đợi log Tomcat started on port 8081, giữ terminal này mở.
# Mở PowerShell thứ hai tại thư mục gốc để chạy test:
# py -m pytest qa/pytest-ac2/test_ac2.py -v `
#     --html=qa/results/pytest-ac2/report.html --self-contained-html `
#     --junitxml=qa/results/pytest-ac2/junit.xml
# Mở report.html để xem báo cáo và dùng junit.xml để nhập kết quả vào AIO.

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TOM = 'Tôm sú Cà Mau'
CATALOG = {
    TOM,
    'Tôm hùm Alaska',
    'Cua gạch Cà Mau',
    'Ghẹ xanh Phú Quốc',
    'Mực ống Nha Trang',
    'Cá hồi phi lê',
    'Nghêu Bến Tre',
    'Ốc hương',
}


# Đọc tên các sản phẩm đang hiển thị để đối chiếu với danh sách sản phẩm mong đợi.
def names(browser):
    # Tìm tất cả phần tử có class menu-ten nằm bên trong phần tử có class menu-card.
    product_elements = browser.find_elements(By.CSS_SELECTOR, '.menu-card .menu-ten')
    result = []
    # Lấy nội dung văn bản của phần tử HTML rồi xóa khoảng trắng ở đầu và cuối chuỗi
    for element in product_elements:
        product_name = element.get_attribute('textContent').strip()
        result.append(product_name)
    return result


# Điền giá trị, bấm Lọc và chờ trang kết quả tải xong.
def filter_shop(browser, **values):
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
def reset(browser):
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
def category(browser, name):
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
    category(shop, 'Tôm')
    filter_shop(
        shop,
        keyword='Tôm',
        origin='Cà Mau',
        minPrice=200000,
        maxPrice=300000,
    )

    product_names = names(shop)
    assert product_names == [TOM]

    price_element = shop.find_element(By.CSS_SELECTOR, '.menu-card .menu-gia')
    price_text = price_element.get_attribute('textContent')
    price_digits = []
    for character in price_text:
        if character.isdigit():
            price_digits.append(character)
    actual_price = ''.join(price_digits)
    assert actual_price == '280000'

    reset(shop)
    restored_products = set(names(shop))
    assert restored_products == CATALOG


# SS-TC-22: Từ khóa không khớp hiển thị thông báo không có kết quả.
# Xóa lọc khôi phục đủ 8 sản phẩm.
def test_SS_TC_22_no_result(shop):
    filter_shop(shop, keyword='khongcotensanpham_qa_987654')

    product_names = names(shop)
    assert product_names == []
    empty_result_message = shop.find_element(By.CSS_SELECTOR, '.empty-result')
    assert empty_result_message.is_displayed()

    reset(shop)
    restored_products = set(names(shop))
    assert restored_products == CATALOG


# SS-TC-23: Cửa hàng chỉ hiển thị 8 sản phẩm đang bán và còn hàng.
# Tìm riêng sản phẩm hết hàng hoặc ngừng bán vẫn không thấy.
def test_SS_TC_23_available_only(shop):
    available_products = set(names(shop))
    assert available_products == CATALOG, (
        'Kiểm tra lại tám sản phẩm và tồn kho trong dữ liệu QA.'
    )

    hidden_products = (
        'QA_261206a Tôm sú hết hàng',
        'QA_261206a Tôm sú ngừng bán',
    )
    for product_name in hidden_products:
        filter_shop(shop, keyword=product_name)
        matching_products = names(shop)
        assert matching_products == [], (
            f'Sản phẩm không đủ điều kiện đang hiển thị: {product_name}'
        )
        reset(shop)


# SS-TC-24: Tìm đúng tên Tôm sú Cà Mau trả về một sản phẩm có xuất xứ Cà Mau.
def test_SS_TC_24_exact_name(shop):
    filter_shop(shop, keyword=TOM)

    product_names = names(shop)
    assert product_names == [TOM]

    product_card = shop.find_element(By.CSS_SELECTOR, '.menu-card')
    card_column = product_card.find_element(By.XPATH, '..')
    product_details = card_column.find_element(By.CSS_SELECTOR, '.modal-body')
    details_text = product_details.get_attribute('textContent')
    assert 'Cà Mau' in details_text


# SS-TC-25: Tên viết hoa không dấu và tên đầy đủ có dấu phải trả về cùng một sản phẩm.
def test_SS_TC_25_case_and_accent_insensitive(shop):
    filter_shop(shop, keyword='TOM SU CA MAU')
    names_without_accents = names(shop)
    assert names_without_accents == [TOM], (
        'Tìm không dấu, viết hoa phải tìm được Tôm sú Cà Mau (SS-2).'
    )

    filter_shop(shop, keyword=TOM)
    names_with_accents = names(shop)
    assert names_with_accents == [TOM]


# SS-TC-26: Khoảng trắng ở đầu và cuối từ khóa, xuất xứ không làm thay đổi kết quả lọc.
def test_SS_TC_26_trim_spaces(shop):
    filter_shop(
        shop,
        keyword='  Tôm sú Cà Mau  ',
        origin='  Cà Mau  ',
    )

    product_names = names(shop)
    assert product_names == [TOM]


# SS-TC-27: Chọn loại Tôm chỉ trả về Tôm sú Cà Mau và Tôm hùm Alaska.
def test_SS_TC_27_category(shop):
    category(shop, 'Tôm')
    actual_products = set(names(shop))
    expected_products = {TOM, 'Tôm hùm Alaska'}
    assert actual_products == expected_products


# SS-TC-28: Lọc theo xuất xứ Cà Mau chỉ trả về Tôm sú Cà Mau và Cua gạch Cà Mau.
def test_SS_TC_28_origin(shop):
    filter_shop(shop, origin='Cà Mau')
    actual_products = set(names(shop))
    expected_products = {TOM, 'Cua gạch Cà Mau'}
    assert actual_products == expected_products


# SS-TC-29: Kiểm tra sản phẩm đúng hai mốc giá.
# Thu hẹp khoảng giá 1 đồng ở mỗi đầu thì hai sản phẩm ở biên bị loại.
def test_SS_TC_29_price_boundaries(shop):
    filter_shop(shop, minPrice=220000, maxPrice=380000)
    products_at_boundaries = set(names(shop))
    expected_products = {
        'Mực ống Nha Trang',
        TOM,
        'Ốc hương',
        'Cá hồi phi lê',
    }
    assert products_at_boundaries == expected_products

    filter_shop(shop, minPrice=220001, maxPrice=379999)
    products_inside_boundaries = set(names(shop))
    assert products_inside_boundaries == {TOM, 'Ốc hương'}


# SS-TC-30: Giá tối thiểu lớn hơn giá tối đa cho danh sách rỗng.
# Xóa lọc khôi phục đủ 8 sản phẩm.
def test_SS_TC_30_reversed_price_range(shop):
    filter_shop(shop, minPrice=300000, maxPrice=200000)
    product_names = names(shop)
    assert product_names == []

    reset(shop)
    restored_products = set(names(shop))
    assert restored_products == CATALOG
