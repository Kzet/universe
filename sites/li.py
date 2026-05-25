import requests
import base64
import json
import time

class Li:
    

    # Конструктор (инициализатор)
    def __init__(self, browser, config):
        self.browser = browser
        self.config = config
        page = browser.new_page()
        page.goto(self.config['Ac']['mainUrl'])
        self.close_other_pages(page)
        print(f"Сайт: {self.config['Ac']['mainUrl']}")
        money_element = page.locator('a#money')
        if money_element.is_visible():
            print("Пользователь уже авторизован")
            self.start(page)
        else:
            print("Авторизация...")
            self.authorize(page)
    
    # Метод экземпляра
    def start(self, page):
        print("Начинаем работу")
        self.click_and_handle_redirect(page, '#captchaimg', self.config['Ac']['mainUrl'])
        self.getMoney(page)

    def authorize(self, page):
        # Найти элемент и дождаться его появления
        img_element = page.locator('#captchaimglogin')
        img_element.wait_for(state='visible')

        # Получить атрибут src
        src = img_element.get_attribute('src')
        code = self.getCodeByImage(src)
        
        # Заполнение email
        page.fill('input[id="usr"]', self.config['Ac']['login'])
        
        # Заполнение пароля
        page.fill('input[id="usr2"]', self.config['Ac']['password'])
        page.fill('input[name="captcha_login"]', code)
        page.wait_for_selector('button[id="loginbutton"]')
        page.click('button[id="loginbutton"]')

        error_locator = page.locator('p:has-text("Incorrect captcha")')

        if error_locator.is_visible():
            print("Капча введена неверно")
            print("Повторная авторизация...")
            self.authorize(page)

        else:
            try:
                # Ждем появления элемента
                money_element = page.wait_for_selector('a#money', timeout=5000)
                print(f"Авторизация прошла успешно")
                self.start(page)
            except:
                print("Элемент не найден в течение 5 секунд")

    def getCodeByImage(self, src):
        if not src.startswith('data:image'):
            print("src не является data:image")
            return None

        header, encoded = src.split(',', 1)
        mime_type = header.split(';')[0].split(':')[1]
        image_data = base64.b64decode(encoded)

        url = self.config['testApi']['url'] + '/recon/'
        files = {'file': (f'image.{mime_type.split("/")[1]}', image_data, mime_type)}

        for attempt in range(1, 6):
            response = requests.post(url, files=files, timeout=60)
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                response_data = response.json()
                print(f"Response Body: {response_data}")
                return response_data
            print(f"Попытка {attempt}/5, повтор через 10 сек...")
            time.sleep(10)

        print("Не удалось получить ответ от API после 5 попыток")
        return None


    def click_and_handle_redirect(self, page, selector, main_url):
        try:
            with page.expect_navigation(wait_until='load', timeout=5000):
                page.click(selector)
        except Exception:
            pass
        page.goto(main_url)
        page.wait_for_timeout(1000)

    def getMoney(self, page):
        img_element = page.locator('#captchaimg')
        try:
            img_element.wait_for(state='visible')
        except Exception:
            print("каптча не найдена")
            for p in page.context.pages:
                p.close()
            return

        src = img_element.get_attribute('src')
        code = self.getCodeByImage(src)
        page.fill('input[name="captcha_challenge"]', code)
        page.click('button[id="roll"]')
        self.checkCaptcha(page)
        

    def checkCaptcha(self, page):
        page.wait_for_timeout(2000)

        if page.locator('#numberroll').is_visible():
            if "Incorrect recaptcha" in page.locator('#numberroll').text_content():
                print("❌ Капча введена неправильно")
                self.getMoney(page)
            else:
                print("Капча принята")
                print(page.locator('#numberroll').text_content())

    def close_other_pages(self, current_page):
        context = current_page.context
        all_pages = context.pages
        
        closed_count = 0
        for p in all_pages:
            if p != current_page:
                p.close()
                closed_count += 1
        
        # Активируем оставшуюся страницу
        current_page.bring_to_front()
        print(f"Закрыто {closed_count} страниц. Активна: {current_page.url}")