import time
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


COLLECTION_URL = "COLLECTION_URL"
OUTPUT_FILE = "solutions.js"


def init_driver():
    options = Options()
    driver = webdriver.Firefox(options=options)
    driver.maximize_window()
    return driver


def wait_for_manual_login(driver):
    print("[INFO] Opening Codewars homepage...")
    driver.get("https://www.codewars.com")

    input("[ACTION REQUIRED] Log in manually, then press ENTER to continue...")


def collect_katas(driver):
    print("[INFO] Navigating to collection page...")
    driver.get(COLLECTION_URL)

    wait = WebDriverWait(driver, 20)

    print("[INFO] Waiting for kata list...")
    items = wait.until(
        EC.presence_of_all_elements_located((By.CLASS_NAME, "list-item-kata"))
    )

    katas = []

    for item in items:
        try:
            name_element = item.find_element(By.CSS_SELECTOR, "a.ml-2")
            name = name_element.text.strip()

            js_link = item.find_element(By.CSS_SELECTOR, 'a[data-language="javascript"]')
            link = js_link.get_attribute("href")

            katas.append({
                "name": name,
                "link": link
            })

        except Exception as e:
            print(f"[WARNING] Failed to parse kata: {e}")

    print(f"[INFO] Collected {len(katas)} katas")
    return katas


def open_past_solutions(driver, wait):
    try:
        tab = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, '//*[contains(text(), "Past Solutions")]')
            )
        )

        driver.execute_script("arguments[0].click();", tab)
        time.sleep(2)

        return True

    except Exception as e:
        print(f"[WARNING] Could not open 'Past Solutions': {e}")
        return False


def extract_solution(driver, url):
    wait = WebDriverWait(driver, 20)

    driver.get(url)
    print(f"[INFO] Processing: {url}")

    if not open_past_solutions(driver, wait):
        return None

    try:
        pres = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, 'pre[lang="javascript"]')
            )
        )

        if not pres:
            print("[WARNING] No JS solutions found")
            return None

        last_pre = pres[-1]
        code_element = last_pre.find_element(By.TAG_NAME, "code")
        code = code_element.text

        if not code.strip():
            print("[WARNING] Empty code block")
            return None

        return code

    except Exception as e:
        print(f"[ERROR] Failed to extract solution: {e}")
        return None


def save_results(results):
    print(f"[INFO] Writing results to {OUTPUT_FILE}...")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for i, item in enumerate(results, 1):
            f.write(f"// {i}. {item['name']}\n\n")
            f.write(item["code"] + "\n\n")

    print("[INFO] Done!")


def main():
    driver = init_driver()

    try:
        wait_for_manual_login(driver)

        katas = collect_katas(driver)

        results = []

        for idx, kata in enumerate(katas, 1):
            print(f"[INFO] ({idx}/{len(katas)}) {kata['name']}")

            code = extract_solution(driver, kata["link"])

            if code:
                results.append({
                    "name": kata["name"],
                    "code": code
                })
            else:
                print(f"[WARNING] No code extracted for: {kata['name']}")

            time.sleep(1)

        save_results(results)

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
