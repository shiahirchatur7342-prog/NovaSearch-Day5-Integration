import requests

import time

USER_AGENT = (
    "NovaSearchBot/1.0 "
    "(NovaSearch Educational Project)"
)
def crawl_pages(urls):

    results = {}

    for url in urls:

        print("Crawling:", url)

        html = fetch_page(url)

        if html is not None:
            results[url] = html
            print("Successfully Crawled")

        else:
            results[url] = None
            print("Crawling Failed")

        time.sleep(1)

    return results
def fetch_page(url):

    try:
        response = requests.get(
            url,
    headers={"User-Agent": USER_AGENT},
    timeout=10
        )
        if response.status_code == 200:
            return response.text

        else:
            print("HTTP Error:", response.status_code)
            return None

    except requests.exceptions.Timeout:
        print("Error: Request Timeout")
        return None

    except requests.exceptions.ConnectionError:
        print("Error: Connection Failed")
        return None

    except requests.exceptions.RequestException as e:
        print("Request Error:", e)
        return None