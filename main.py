import cloudscraper
import fake_useragent
import json
import time
import random


ua = fake_useragent.UserAgent()
scraper = cloudscraper.create_scraper()
max_backoff = 60

patterns_1 = [511, 550, 897]
patterns_2 = [302,487,508,597,639,800,936]
patterns_3 = [245,255,298,314,346,361,379,391,396,399,455,460,514,572,583,584,636,648,
              651,654,690,703,714,752,758,774,786,829,835,860,872,911,944,990]
patterns_4 = [481,500,519,521,536,558,563,575,599,604,615,665,726,735,760,771,783,801,
              821,823,827,830,831,837,849,910,960,961,984,991]


def collect_data(name_skin):
    result = []
    offset = 0
    page = 1

    headers = {
        'User-Agent': ua.random
    }

    while True:
        url = f'https://cs.money/2.0/market/sell-orders?limit=60&offset={offset}&name={name_skin}'
        print(f"\n[INFO] Загрузка страницы {page}, offset={offset}")

        try:
            response = scraper.get(url, headers=headers, timeout=15)
        except Exception as e:
            backoff = min((2 ** random.randint(1, 3)) + random.random(), max_backoff)
            print(f"[ERROR] Ошибка соединения: {e}, жду {backoff:.2f} сек...")
            time.sleep(backoff)
            continue

        if response.status_code != 200:
            backoff = min((2 ** random.randint(1, 3)) + random.random(), max_backoff)
            print(f"[WARN] Ответ {response.status_code}, жду {backoff:.2f} сек...")
            time.sleep(backoff)
            continue

        data = response.json()
        items = data.get('items', [])

        if not items:
            print("[INFO] Конец списка — больше предметов нет.")
            break

        for item in items:
            if item.get('asset', {}).get('pattern', {}) in patterns_1:
                name = item.get('asset', {}).get('names', {}).get('full')
                pattern = item.get('asset', {}).get('pattern', {})
                price = item.get('pricing', {}).get('basePrice')
                link = item.get('links', {}).get('3d')

                result.append({
                    'name': name,
                    'pattern': pattern,
                    'price': price,
                    'link': link
                })

                print(f'[INFO] Найден предмет: {name} — {price}')

        if len(items) < 60:
            print("[INFO] Достигнут конец списка (меньше 60 элементов).")
            break

        offset += 60
        page += 1

        delay = random.uniform(3.0, 5.5)
        print(f"[INFO] Пауза {delay:.2f} сек...\n")
        time.sleep(delay)

        if result:
            with open(f"reports/result.json", "w", encoding="utf-8") as file:
                json.dump(result, file, indent=4, ensure_ascii=False)
            print(f"[SUCCESS] Сохранено {len(result)} предметов в reports/result.json")


def main():
    name_skin = input('Enter skin name: ').strip().split()
    name_skin = '%20'.join(name_skin)
    collect_data(name_skin)


if __name__ == '__main__':
    main()
