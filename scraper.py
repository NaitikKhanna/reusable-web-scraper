import requests
from bs4 import BeautifulSoup
import csv
import argparse
import time

def scrape_page(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Failed to fetch {url}: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    books = []

    for p in soup.find_all("article", class_="product_pod"):
        title_tag = p.find('h3').find('a')            
        price_tag = p.find('p', class_='price_color')
        if not title_tag or not price_tag:         
            print("Skipped one item — missing title or price")
            continue                                    

        books.append({
            'name': title_tag['title'].strip(),
            'price': price_tag.text.strip()
        })

    return books


def scrape_all_pages(base_url, max_pages=1):
    all_books = []

    for page_num in range(1, max_pages + 1):
        url = f"{base_url}/catalogue/page-{page_num}.html"
        print(f"Scraping page {page_num}...")

        books = scrape_page(url)
        if not books:
            break

        all_books.extend(books)
        time.sleep(1) 
    return all_books


def main():
    parser = argparse.ArgumentParser(description="Scrape book titles and prices.")
    parser.add_argument('--url', required=True)
    parser.add_argument('--output', default='products.csv')
    parser.add_argument('--pages', type=int, default=1)
    args = parser.parse_args()

    data = scrape_all_pages(args.url, max_pages=args.pages)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'price'])
        writer.writeheader()
        writer.writerows(data)

    print(f"Saved {len(data)} rows to {args.output}")


if __name__ == "__main__":
    main()