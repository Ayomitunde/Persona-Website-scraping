import httpx
from selectolax.parser import HTMLParser
from dataclasses import dataclass, asdict, fields
import json
import csv


@dataclass
class Unit:
    brand: str |None
    name : str |None
    sku : str | None
    price: str | None
    availability : str | None
    category : str | None
    description : str | None



def get_html(url, **kwargs):
    
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"}
    if kwargs.get("page"):
        resp = httpx.get(url + str(kwargs.get("page")), headers = headers, follow_redirects = True, timeout = 60.0)
    else:
        resp = httpx.get(url, headers = headers, follow_redirects = True, timeout = 60.0)
    try:
        
        resp.raise_for_status()
    except httpx.HTTPStatusError as exc:
        print(f"Error response {exc.response.status_code} while requesting {exc.request.url!r} Page Limite exceeded.")
        return False
    html = HTMLParser(resp.text)
    return html


def parse_info_page(html):
    products = html.css("div.rey-productInner")
    for product in products:
        yield product.css_first("a").attributes["href"]
       
def extract_json(products):
    with open("skinProducts.json", "w", encoding = "utf-8") as f:
        json.dump(products, f, indent = 4)

    print("saved to json")

def export_csv(products):
    field_names = [field.name for field in fields(Unit)]
    with open("skinproducts.csv", "w") as f:
        writer = csv.DictWriter(f, field_names)
        writer.writeheader()
        writer.writerows(products)
    print("saved to csv")

def append_csv(product):
    field_names = [field.name for field in fields(Unit)]
    with open("appendskinProducts.csv", "a") as f:
        writer = csv.DictWriter(f, field_names)
        writer.writerow(product)

    
def parse_item_page(html):
    new_unit = Unit(
        brand = extract_info(html, "div.pwb-single-product-brands.pwb-clearfix"),
        name = extract_info(html, "h1.product_title.entry-title"),
        sku = extract_info(html, "span.sku"),
        price = extract_info(html, "span.woocommerce-Price-amount.amount"),
        availability = extract_info(html, "p.stock.in-stock"),
        category = extract_info(html, "span.posted_in"),
        description= extract_info(html, "div.__inner")
    )
    return asdict(new_unit)
def extract_info(html, sel):
    try:
        return html.css_first(sel).text()
    
    except AttributeError:
        return None

def main():
    products = []
    baseurl = "https://ibadan.peronabeauty.com/shop/page//"
    for x in range(1,45):
        print(f"Gathering page {x}")
        html = get_html(baseurl, page = x)
        if html is False:
            break
        product_urls = parse_info_page(html)
        for url in product_urls:
            print(url)
            html = get_html(url)
            products.append(parse_item_page(html))
            append_csv(parse_item_page(html))
    extract_json(products)
    export_csv(products)
if __name__ == "__main__":
    main()