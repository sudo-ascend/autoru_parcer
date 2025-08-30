from selenium import webdriver
from threading import Thread
from queue import Queue
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

tasks_queue = Queue()

def run_worker():
    while True:
        task = tasks_queue.get()
        if task is None:
            break

        # Создаем экземпляр WebDriver'а
        options = webdriver.ChromeOptions()
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        browser = webdriver.Chrome(options=options)

        browser.get(task)
        time.sleep(10)
        browser.quit()

        tasks_queue.task_done()

# Создаем и запускаем несколько потоков
num_workers = 2
for i in range(num_workers):
    t = Thread(target=run_worker)
    t.start()

# Добавляем задания в очередь
urls = ["https://bot.sannysoft.com/", 'https://ru.stackoverflow.com/questions']
for url in urls:
    tasks_queue.put(url)

# Дожидаемся завершения всех заданий
tasks_queue.join()

# Останавливаем все потоки
for i in range(num_workers):
    tasks_queue.put(None)






# url_1 = "https://bot.sannysoft.com/"
# option = webdriver.FirefoxOptions()
#
# option.set_preference('useAutomationExtension', False)
# option.set_preference("general.useragent.override", "Mozilla/5.0 (Linux x86_64) Gecko/20130401 Firefox/55.5")
# option.set_preference("dom.webdriver.enabled", False)
# browser = webdriver.Firefox(options=option)
# browser.get(url_1)