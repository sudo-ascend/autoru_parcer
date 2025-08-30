from selenium import webdriver
from selenium_stealth import stealth
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
import urllib.request
from bs4 import BeautifulSoup

brands = []
models = []
deeplevel = 1
href_brand = ""
href_model = ""
href_seller = ""
search_radius = 0

#

def main():
    driver.get(url)
    choose_deeplevel()
    get_brands()
    get_brands_toplist()
    search_brand()

    driver.get(href_brand)
    get_models()
    get_models_toplist()
    search_model()

    driver.get(href_model)
    choose_generation()
    choose_search_radius()
    set_filters()
    get_links()

    get_specifications()





def get_brands():
    global brands
    global deeplevel


    divs = []
    if deeplevel == 1:
        divs1 = driver.find_element(By.CLASS_NAME, "IndexMarks-bHhd6").find_elements(By.CLASS_NAME, "IndexMarks__col-bsFFW")
        for div in divs1:
            divs.append(div.find_elements(By.TAG_NAME, "a"))
        divs = divs[0][0:40]
    elif deeplevel == 2:
        driver.find_element(By.CLASS_NAME, "IndexMarks__show-all").click()
        divs = driver.find_element(By.CLASS_NAME, "IndexMarks__marks-with-counts").find_elements(By.TAG_NAME, "a")
    elif deeplevel == 3:
        driver.find_element(By.CLASS_NAME, "IndexMarks__show-all").click()
        divs = driver.find_element(By.CLASS_NAME, "IndexMarks__marks-with-counts").find_elements(By.TAG_NAME, "a") + driver.find_element(By.CLASS_NAME, "IndexMarks__marks-without-counts").find_elements(By.TAG_NAME, "a")
    for brand in divs:
        if len(brand.text) != 0:
            try:
                brands.append((brand.text.split("\n")[0], int(brand.text.split("\n")[1]), brand.find_element(By.XPATH, ".").get_attribute("href")))

            except IndexError:
                brands.append((brand.text.split("\n")[0], 0))

    brands = sorted(brands, key=lambda item: item[1], reverse=True)

def choose_deeplevel():
    while True:
        try:
            global deeplevel
            deeplevel = int(input("1 - самые популярные(рекомендуется)\n2 - больше брендов\n3 - все бренды\nУстановите глубину поиска: "))
            if deeplevel == 1 or deeplevel == 2 or deeplevel == 3:
                break
        except:
            print("Некорректный код")

def get_brands_toplist():
    print(f"Топ популярных брендов(всего{len(brands)}): ")
    n = 0
    for i in brands[0:5]:
        n += 1
        print(str(n) + ".", i[0], "-", i[1])

def search_brand():
    global href_brand
    while True:
        search_input = str(input("Введите марку авто: "))
        for brand in brands:
            if search_input.lower() == brand[0] or search_input.capitalize() == brand[0] or search_input.upper() == brand[0]:
                href_brand = brand[2]
            elif search_input in brand[0] or search_input.capitalize() in brand[0] or search_input.upper() in brand[0]:
                href_brand = brand[2]
        if href_brand != "":
            break
        else:
            print("По запросу ничего не найдено")

def get_models():
    global models
    links = driver.find_element(By.CLASS_NAME, "PageListing__popularMMM").find_elements(By.CLASS_NAME, "Link")
    for i in links:
        href = i.get_attribute("href")
        try:
            model = href.split("/")[-3:-2][0]
            models.append((model, href))
        except:
            pass

def get_models_toplist():
    global models
    print(f"Топ популярных моделей(всего{len(models)}): ")
    n = 0
    for i in list(models)[0:5]:
        n += 1
        print(str(n) + ".", i[0])

def search_model():
    global href_model
    while True:
        search_input = str(input("Введите модель авто: "))
        for model in models:
            if search_input.lower() == model[0] or search_input.capitalize() == model[0] or search_input.upper() == model[0]:
                href_model = model[1]
            elif search_input in model[0] or search_input.capitalize() in model[0] or search_input.upper() in model[0]:
                href_model = model[1]
        if href_model != "":
            break

def choose_generation():
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
    driver.find_elements(By.CLASS_NAME, "Select__button_blue")[2].click()
    time.sleep(0.3)
    generations = driver.find_elements(By.CLASS_NAME, "PopupGenerationItem")
    n = 0
    for generation in generations:
        n += 1
        src = generation.find_element(By.TAG_NAME, "img").get_attribute("src")
        generation_name = generation.find_element(By.CLASS_NAME, "PopupGenerationItem__name").text
        generation_years = generation.find_element(By.CLASS_NAME, "PopupGenerationItem__years").text
        try:
            urllib.request.urlretrieve(src, f"minicards/{href_model.split("/")[-4:-2][0]} {href_model.split("/")[-4:-2][1]} {generation_name}.png")
        except Exception as e:
            print(e)
        print(f"{n}. {generation_years}, {generation_name},")
    while True:
        try:
            generation = int(input("Введите номер поколения: "))
            if 0<=generation<=20:
                break
        except:
            print("Некорректный код")

    driver.find_elements(By.CLASS_NAME, "Select__button_blue")[2].click()
    time.sleep(0.3)
    driver.find_elements(By.CLASS_NAME, "PopupGenerationItem")[generation - 1].click()
    time.sleep(0.3)
    driver.find_element(By.CLASS_NAME, "ListingHead__title").click()
    time.sleep(0.3)
    driver.find_element(By.CLASS_NAME, "ButtonWithLoader__inner").click()
    time.sleep(0.3)

def choose_search_radius():
    global search_radius
    advertisements = []
    carosel = driver.find_element(By.CLASS_NAME, "ListingGeoRadiusCounters__carousel").find_elements(By.CLASS_NAME,"ListingGeoRadiusCounters__item")
    for item in carosel:
        advertisements.append((item.find_element(By.CLASS_NAME, "ListingGeoRadiusCounters__itemRadius").text,
                               item.find_element(By.CLASS_NAME, "ListingGeoRadiusCounters__itemCount").text))
    n = 0
    print(f"0. Москва - {advertisements[0][1]}")
    for i in carosel:
        n += 1
        if n < len(carosel):
            print(f"{n}. {advertisements[n][0]} - {advertisements[n][1]}")
    search_radius = int(input(f"Выберите радиус поиска(1-{len(carosel) - 1}): "))
    if search_radius <= len(carosel) - 1:
        if search_radius > 4:
            driver.find_element(By.CLASS_NAME, "NavigationButton_next").click()
            time.sleep(0.3)
        carosel[search_radius].click()
        time.sleep(0.3)

def set_filters():
    print("""0. за все время
             1. за сутки
             2. за 2 дня
             3. за 3 дня
             4. за неделю
             5. за 2 недели
             6. за 3 недели
             7. за месяц""")
    while True:
        try:
            published_time = int(input("Время размещения(0-7): "))
            if 0<=published_time<=7:
                break
            else:
                print("Некорректное количество")
        except:
            print("Некорректный код")
    print("""0. По актуальности
             1. По дате размещения
             2. По возрастанию цены
             3. По убыванию цены
             4. По году: новее
             5. По году: старше
             6. По пробегу
             7. По названию
             8. По уникальности
             9. По оценке стоимости
             10. Сначала от собственников""")
    while True:
        try:
            filter = int(input("Фильтр(0-10): "))
            if 0<=filter<=10:
                break
            else:
                print("Некорректное количество")
        except:
            print("Некорректный код")

    driver.find_element(By.CLASS_NAME, "ListingFilterPanel__controls_sortFilter").find_element(By.TAG_NAME,"button").click()
    time.sleep(0.3)
    driver.find_element(By.CLASS_NAME, "Select__menu").find_elements(By.TAG_NAME, "div")[filter].click()
    time.sleep(0.3)
    driver.find_element(By.CLASS_NAME, "ListingFilterPanel__controls_topDaysFilter").find_element(By.TAG_NAME,"button").click()
    time.sleep(0.3)
    driver.find_element(By.CLASS_NAME, "Select__menu").find_elements(By.TAG_NAME, "div")[published_time].click()
    time.sleep(0.3)

def get_links():
    global href_seller
    cars_data = []
    html_content = driver.page_source
    soup = BeautifulSoup(html_content, "lxml")

    max_page = int(driver.find_element(By.CLASS_NAME, "ListingCarsPagination").find_elements(By.CLASS_NAME, "Button__text")[-3].text)
    while True:
        try:
            pages_count = int(input(f"Введите количество страниц(всего{max_page}): "))
            if 1<=pages_count<=max_page:
                break
            else:
                print("Некорректное количество")
        except:
            print("Некорректный код")
    for page in range(pages_count):
        divs = soup.find("div", class_="ListingCars ListingCars_outputType_list").find_all("div", class_="ListingItem")
        if len(divs) == 0:
            print("По запросу ничего не найдено!")
            return
        n = 0
        for div in divs:
            n += 1
            engine = soup.find("div", class_="ListingItem__summary").find_all("div", class_="ListingItemTechSummaryDesktop__cell")[0].text.replace(" ", "")
            transmission = soup.find("div", class_="ListingItem__summary").find_all("div", class_="ListingItemTechSummaryDesktop__cell")[1].text.replace(" ", "")
            bodywork = soup.find("div", class_="ListingItem__summary").find_all("div", class_="ListingItemTechSummaryDesktop__cell")[2].text.replace(" ", "")
            href_ = div.find("div", class_="ListingItem__title").find("a").get("href")
            name = div.find("div", class_="ListingItem__title").find("a").text
            kmage = div.find("div", class_="ListingItem__kmAgeAndActionsBlock").find("div", class_="ListingItem__kmAge").text
            price = div.find("div", class_="ListingItem__description").find("div", class_="ListingItem__priceBlock").text.split("₽")[0]
            cars_data.append((n, name, price, kmage, engine, transmission, bodywork, href_))
            print(f"""
            {n}: {name}
            цена: {price}₽
            пробег: {kmage}
            двигатель: {engine}
            коробка: {transmission}
            кузов: {bodywork}
            ссылка: {href_}""")
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.CONTROL + Keys.ARROW_RIGHT)

    while True:
        try:
            seller = int(input("Введите номер карточки: "))
            if 0<=seller<=len(cars_data):
                break
        except:
            print("Некорректный код")
    for car in cars_data:
        if seller == car[0]:
            href_seller = car[-1]
            print(href_seller)

    # divs = driver.find_element(By.CLASS_NAME, "ListingCars_outputType_list").find_elements(By.CLASS_NAME, "ListingItem")
    # n = 0
    # for div in divs:
    #     n += 1
    #     try:
    #         engine = driver.find_element(By.CLASS_NAME, "ListingItem__summary").find_elements(By.CLASS_NAME, "ListingItemTechSummaryDesktop__cell")[0].text.replace(" ", "")
    #         transmission = driver.find_element(By.CLASS_NAME, "ListingItem__summary").find_elements(By.CLASS_NAME, "ListingItemTechSummaryDesktop__cell")[1].text.replace(" ", "")
    #         bodywork = driver.find_element(By.CLASS_NAME, "ListingItem__summary").find_elements(By.CLASS_NAME, "ListingItemTechSummaryDesktop__cell")[2].text.replace(" ", "")
    #         href_ = div.find_element(By.CLASS_NAME, "ListingItemTitle__link").get_attribute("href")
    #         name = div.find_element(By.CLASS_NAME, "ListingItemTitle__link").text
    #         src = driver.find_element(By.CLASS_NAME, "Brazzers_forceShowButtons").find_element(By.CLASS_NAME, "Brazzers__page").find_element(By.TAG_NAME, "img").get_attribute("src")
    #         try:
    #             urllib.request.urlretrieve(src, f"sellers_cards/{href_.split("/")[-2:-1][0]}.png")
    #         except Exception as e:
    #             print(e)
    #         try:
    #             price = div.find_element(By.CLASS_NAME, "ListingItem__priceBlock").find_element(By.TAG_NAME, "a").text
    #         except:
    #             try:
    #                 price = div.find_element(By.CLASS_NAME, "ListingItemPrice__content").text
    #             except:
    #                 try:
    #                     price = div.find_element(By.CLASS_NAME, "ListingItemPriceNew__content-HAVf2").text
    #                 except:
    #                     price = "не удалось спарсить"
    #         kmage = div.find_element(By.CLASS_NAME, "ListingItem__kmAgeAndActionsBlock").find_element(By.CLASS_NAME, "ListingItem__kmAge").text
    #         cars_data.append((name, price, kmage, engine, transmission, bodywork, href_))
    #         print(f"""
    #         {n}: {name}
    #         цена: {price}
    #         пробег: {kmage}
    #         двигатель: {engine}
    #         коробка: {transmission}
    #         кузов: {bodywork}
    #         ссылка: {href_}""")
    #     except:
    #         print("ОШИБКА")

def get_specifications():
    global href_seller
    driver.get(href_seller)
    ul = driver.find_element(By.CLASS_NAME, "CardInfo__list-MZpc1").find_elements(By.TAG_NAME, "li")
    print("характеристики:")
    for li in ul:
        row = li.find_elements(By.CLASS_NAME, "CardInfoRow__cell")
        print(row[0].text, row[1].text)
    try:
        driver.find_element(By.CLASS_NAME, "CardDescription__cutLink").click()
    except:
        pass
    comment = driver.find_element(By.CLASS_NAME, "CardDescription__textInner").text
    src = driver.find_element(By.CLASS_NAME, "ImageGalleryDesktop").find_element(By.CLASS_NAME, "ImageGalleryDesktop__image-container").find_element(By.TAG_NAME, "img").get_attribute("src")
    try:
        urllib.request.urlretrieve(src, f"sellers_cards/{href_seller.split("/")[-2:-1][0]}.png")
    except Exception as e:
        print(e)
    print(f"фото: {src}")
    print(f"\nкомментарий: {comment}")






if __name__ == "__main__":
    url = "https://auto.ru/"
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-features=AutomationControlled")
    # options.add_argument("--headless")
    # options.page_load_strategy = 'eager'        # еще normal или none
    # options.add_argument("--incognito")
    driver = webdriver.Chrome(options=options)
    stealth(driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True,
            )
    try:
        main()
    except KeyboardInterrupt as e:
        print(e)
    finally:
        driver.close()
        driver.quit()





# html_content = driver.page_source
    # soup = BeautifulSoup(html_content, "lxml")

