"""Kiểm thử cửa hàng với bộ dữ liệu cố định; không sửa dữ liệu ứng dụng."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TOM = 'Tôm sú Cà Mau'
CATALOG = {TOM, 'Tôm hùm Alaska', 'Cua gạch Cà Mau', 'Ghẹ xanh Phú Quốc',
           'Mực ống Nha Trang', 'Cá hồi phi lê', 'Nghêu Bến Tre', 'Ốc hương'}


def names(browser):
    return [e.get_attribute('textContent').strip() for e in browser.find_elements(By.CSS_SELECTOR, '.menu-card .menu-ten')]


def filter_shop(browser, **values):
    form = browser.find_element(By.CSS_SELECTOR, 'form[method="get"]')
    for field, value in values.items():
        entry = form.find_element(By.NAME, field)
        entry.clear()
        entry.send_keys(str(value))
    form.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
    WebDriverWait(browser, 15).until(EC.staleness_of(form))
    WebDriverWait(browser, 15).until(EC.visibility_of_element_located((By.NAME, 'keyword')))


def reset(browser):
    old = browser.find_element(By.NAME, 'keyword')
    browser.find_element(By.LINK_TEXT, 'Xóa lọc').click()
    WebDriverWait(browser, 15).until(EC.staleness_of(old))
    WebDriverWait(browser, 15).until(EC.visibility_of_element_located((By.NAME, 'keyword')))


def category(browser, name):
    old = browser.find_element(By.NAME, 'keyword')
    browser.find_element(By.XPATH, f"//a[contains(concat(' ', normalize-space(@class), ' '), ' filter-tab ') and normalize-space()='{name}']").click()
    WebDriverWait(browser, 15).until(EC.staleness_of(old))
    WebDriverWait(browser, 15).until(EC.visibility_of_element_located((By.NAME, 'keyword')))


def test_SS_TC_21_combined_filters(shop):
    category(shop, 'Tôm')
    filter_shop(shop, keyword='Tôm', origin='Cà Mau', minPrice=200000, maxPrice=300000)
    assert names(shop) == [TOM]
    price = shop.find_element(By.CSS_SELECTOR, '.menu-card .menu-gia').get_attribute('textContent')
    assert ''.join(c for c in price if c.isdigit()) == '280000'
    reset(shop)
    assert set(names(shop)) == CATALOG


def test_SS_TC_22_no_result(shop):
    filter_shop(shop, keyword='khongcotensanpham_qa_987654')
    assert names(shop) == []
    assert shop.find_element(By.CSS_SELECTOR, '.empty-result').is_displayed()
    reset(shop)
    assert set(names(shop)) == CATALOG


def test_SS_TC_23_available_only(shop):
    assert set(names(shop)) == CATALOG, 'Kiểm tra lại tám sản phẩm và tồn kho trong dữ liệu QA.'
    for hidden in ('QA_261206a Tôm sú hết hàng', 'QA_261206a Tôm sú ngừng bán'):
        filter_shop(shop, keyword=hidden)
        assert names(shop) == [], f'Sản phẩm không đủ điều kiện đang hiển thị: {hidden}'
        reset(shop)


def test_SS_TC_24_exact_name(shop):
    filter_shop(shop, keyword=TOM)
    assert names(shop) == [TOM]
    card_column = shop.find_element(By.CSS_SELECTOR, '.menu-card').find_element(By.XPATH, '..')
    assert 'Cà Mau' in card_column.find_element(By.CSS_SELECTOR, '.modal-body').get_attribute('textContent')


def test_SS_TC_25_case_and_accent_insensitive(shop):
    filter_shop(shop, keyword='TOM SU CA MAU')
    assert names(shop) == [TOM], 'Tìm không dấu, viết hoa phải tìm được Tôm sú Cà Mau (SS-2).'
    filter_shop(shop, keyword=TOM)
    assert names(shop) == [TOM]


def test_SS_TC_26_trim_spaces(shop):
    filter_shop(shop, keyword='  Tôm sú Cà Mau  ', origin='  Cà Mau  ')
    assert names(shop) == [TOM]


def test_SS_TC_27_category(shop):
    category(shop, 'Tôm')
    assert set(names(shop)) == {TOM, 'Tôm hùm Alaska'}


def test_SS_TC_28_origin(shop):
    filter_shop(shop, origin='Cà Mau')
    assert set(names(shop)) == {TOM, 'Cua gạch Cà Mau'}


def test_SS_TC_29_price_boundaries(shop):
    filter_shop(shop, minPrice=220000, maxPrice=380000)
    assert set(names(shop)) == {'Mực ống Nha Trang', TOM, 'Ốc hương', 'Cá hồi phi lê'}
    filter_shop(shop, minPrice=220001, maxPrice=379999)
    assert set(names(shop)) == {TOM, 'Ốc hương'}


def test_SS_TC_30_reversed_price_range(shop):
    filter_shop(shop, minPrice=300000, maxPrice=200000)
    assert names(shop) == []
    reset(shop)
    assert set(names(shop)) == CATALOG
