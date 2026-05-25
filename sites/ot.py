import requests
import base64
import json

class Ot:

    # Конструктор (инициализатор)
    def __init__(self, browser, config):
        self.browser = browser
        self.config = config
        page = browser.new_page()
        page.goto(self.config['Ac']['mainUrl'])
        self.close_other_pages(page)
        print(f"")
        print(f"Сайт: {self.config['Ac']['mainUrl']}")
        money_element = page.locator('a#cryptovalue')
        if money_element.is_visible():
            print("Пользователь уже авторизован")
            self.start(page)
        else:
            print("Авторизация...")
            self.authorize(page)
    
    # Метод экземпляра
    def start(self, page):
        print("Начинаем работу")
        self.getMoney(page)

    def authorize(self, page):
        # Найти элемент и дождаться его появления
        img_element = page.locator('.captchaownhomepage').nth(2)
        img_element.wait_for(state='visible')

        checkErr = page.locator('div.flash.info', has_text="Incorrect captcha")
        if checkErr.is_visible():
            print("ошибка уже видна")

        # Получить атрибут src
        src = img_element.get_attribute('src')
        code = self.getCodeByImage(src)
        
        # Заполнение email
        emailInput = page.locator('[name="email"]').nth(1)
        emailInput.fill(self.config['Ac']['login'])
        
        # Заполнение пароля
        page.fill('input[name="password"]', self.config['Ac']['password'])
        capthaInput = page.locator('input[name="captchaour"]').nth(1)
        capthaInput.fill(code)
        page.wait_for_selector('button[id="loginbutton"]')
        page.click('button[id="loginbutton"]')

        error_locator = page.locator('div.flash.info', has_text="Incorrect captcha")

        if error_locator.is_visible():
            print("Капча введена неверно")
            print("Повторная авторизация...")
            self.authorize(page)
        else:
            try:
                # Ждем появления элемента
                money_element = page.wait_for_selector('a#cryptovalue', timeout=5000)
                print(f"Авторизация прошла успешно")
                self.start(page)
            except:
                print("Элемент не найден в течение 5 секунд")
        

        # save_cookies("data/Litecookies.json")

    def getCodeByImage(self, src):
        # Проверим, что это data:image
        if src.startswith('data:image'):
            # Извлекаем MIME-тип и данные
            header, encoded = src.split(',', 1)
            mime_type = header.split(';')[0].split(':')[1]
            image_data = base64.b64decode(encoded)

            # Отправляем POST-запрос с изображением
            url = self.config['testApi']['url'] + '/recon/'
            files = {'file': (f'image.{mime_type.split("/")[1]}', image_data, mime_type)}
            response = requests.post(url, files=files)

            print(f"Status Code: {response.status_code}")
            response_data = response.json()
            print(f"Response Body: {response_data}")
            return response_data
        else:
            print("src не является data:image")

    def getMoney(self, page):
        img_element = page.locator('#captchaimg')
        try:
            img_element.wait_for(state='visible', timeout=5000)
        except:
            print("каптча не найдена")
            self.close_other_pages(page)
            page.close()
            return

        src = img_element.get_attribute('src')
        code = self.getCodeByImage(src)
        page.fill('input[id="captchainput"]', code)
        page.evaluate("roll()")
        self.checkCaptcha(page)


    def checkCaptcha(self, page):
        page.wait_for_timeout(2000)

        if page.locator('#info').is_visible():
            if "Incorrect recaptcha" in page.locator('#info').text_content():
                print("❌ Капча введена неправильно")
                self.getMoney(page)
            else:
                print("Капча принята")
                print(page.locator('#info').text_content())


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