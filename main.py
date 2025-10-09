import cloudscraper
import fake_useragent
import json
import time
import random

ua = fake_useragent.UserAgent()
scraper = cloudscraper.create_scraper()

def collect_data():
    for num in range(2, 22):
        result = []
        offset = 0
        page = 0

        while True:
            headers = {
                'User-Agent': ua.random
            }

            url = f'https://cs.money/2.0/market/sell-orders?limit=60&offset={offset}&type={num}'
            response = scraper.get(url, headers=headers)

            if response.status_code == 200:
                data = response.json()
                items = data.get('items')

                print(f'\n[INFO] Page: {page}')

                for item in items:
                    if item['pricing'].get('discount') >= 0.2:
                        name = item['asset']['names'].get('full')
                        image = item['asset']['images'].get('steam')
                        price = item['pricing'].get('basePrice')
                        link_steam = item['links'].get('inspectLink')

                        result.append(
                            {
                                'name': name,
                                'image': image,
                                'price': price,
                                'link_steam': link_steam
                            }
                        )

                        print(f'[INFO] Item: {name} - {price}')

                if len(items) < 60:
                    break
            else:
                print(f'response.status_code: {response.status_code}')
                print(f'url: {url}')
                break

            offset += 60
            page += 1

            time.sleep(random.randint(3, 5))

        with open(f"result_{num}.json", "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4, ensure_ascii=False)
            result.clear()


def main():
    collect_data()


if __name__ == '__main__':
    main()