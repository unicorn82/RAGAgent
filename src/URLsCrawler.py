import argparse
import requests
import xml.etree.ElementTree as ET
import time
import os
import datetime

def get_sitemap_links(sitemap_url, filter_path=""):
    """Parse `sitemap.xml` and return filtered page links"""
    try:
        response = requests.get(sitemap_url, timeout=10)
        if response.status_code != 200:
            print(f"Failed to fetch sitemap: {sitemap_url}")
            return []

        sitemap_xml = response.text
        print(sitemap_xml)
        root = ET.fromstring(sitemap_xml)
        namespaces = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}

        # Extract all links
        urls = [elem.text for elem in root.findall(".//ns:loc", namespaces)]
        
        # Apply filter if specified
        filtered_urls = [url for url in urls if filter_path in url] if filter_path else urls
        
        return filtered_urls
    except Exception as e:
        print(f"Error parsing sitemap {sitemap_url}: {e}")
        return []

def main():
    parser = argparse.ArgumentParser(description="Scrape sitemap links from a website")
    parser.add_argument("--url", type=str, required=True, help="Sitemap URL to crawl")
    parser.add_argument("--filter", type=str, default="", help="Filter URLs containing this substring")
    parser.add_argument("--topic", type=str, default="", help="Topic of the sitemap links")

    args = parser.parse_args()
    
    # Get sitemap links
    filtered_pages = get_sitemap_links(args.url, args.filter)

    # Save to file into directory

    parent_folder = "data"
    os.makedirs(f"{parent_folder}/{args.topic}", exist_ok=True)
    
    sitemap_path = f"{parent_folder}/{args.topic}/sitemap_links.txt"
    file_mode = "a" if os.path.exists(sitemap_path) else "w"
    with open(sitemap_path, file_mode) as f:

        for url in sorted(filtered_pages):
            f.write(url + "\n")
            # save page content  as html to a file
            with open(f"{parent_folder}/{args.topic}/{url.split('/')[-1]}.html", "w") as f2:
                try:
                    # add header
                    headers = {
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
                    }
                    response = requests.get(url, timeout=10, headers=headers)
                    if response.status_code == 200:
                        f2.write(response.text)
                    else:
                        print(f"Failed to fetch page: {url}")
                        f2.write("")
                except Exception as e:
                    print(f"Error fetching page {url}: {e}")
                    f2.write("")



if __name__ == "__main__":
    main()