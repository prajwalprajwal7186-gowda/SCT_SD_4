import requests
from bs4 import BeautifulSoup
import pandas as pd
from fake_useragent import UserAgent
import time
import random
import json
import re

class EcommerceScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.products = []
        
    def get_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
    
    def scrape_amazon(self, search_query, max_pages=1):
        """Scrape product data from Amazon"""
        base_url = 'https://www.amazon.in/s'
        
        for page in range(1, max_pages + 1):
            print(f"\nScraping Amazon page {page}...")
            
            params = {
                'k': search_query,
                'page': page,
                'ref': f'sr_pg_{page}'
            }
            
            try:
                headers = self.get_headers()
                headers.update({
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'TE': 'Trailers',
                    'sec-ch-ua': '"Chromium";v="122", "Not(A:Brand";v="24", "Google Chrome";v="122"',
                    'sec-ch-ua-mobile': '?0',
                    'sec-ch-ua-platform': '"Windows"',
                })
                
                response = requests.get(
                    base_url,
                    params=params,
                    headers=headers,
                    timeout=15
                )
                response.raise_for_status()
                
                # Save the response to a file for debugging
                with open('amazon_page.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                
                soup = BeautifulSoup(response.content, 'lxml')
                
                # Find product containers - try different selectors
                products = []
                # Try multiple selectors that match Amazon's current product grid items
                selectors = [
                    'div[data-component-type="s-search-result"]',
                    'div.s-result-item',
                    'div[data-asin]',
                    'div[data-index]',
                    'div.s-card-container',
                    'div.a-section.a-spacing-base'
                ]
                
                for selector in selectors:
                    products = soup.select(selector)
                    if products:
                        print(f"Found {len(products)} products using selector: {selector}")
                        break
                else:
                    print("Warning: No products found with any selector")
                    continue
                
                print(f"Found {len(products)} products on page {page}")
                
                for idx, product in enumerate(products, 1):
                    try:
                        if not product.get('data-asin'):
                            continue  # Skip if it doesn't have an ASIN (likely not a product)
                            
                        # Debug: Save the first few products for inspection
                        if idx <= 3:
                            with open(f'product_{idx}.html', 'w', encoding='utf-8') as f:
                                f.write(str(product))
                        
                        # Extract product data with more flexible selectors
                        title_elem = None
                        price_elem = None
                        rating_elem = None
                        review_count_elem = None
                        url_elem = None
                        
                        # Try multiple title selectors
                        title_selectors = [
                            'h2 a span',
                            'span.a-text-normal',
                            'span.a-size-base-plus',
                            'span.a-color-base',
                            'h2',
                            'h1',
                            'span#productTitle',
                            'span#title'
                        ]
                        
                        for selector in title_selectors:
                            title_elem = product.select_one(selector)
                            if title_elem and title_elem.text.strip():
                                break
                        
                        # Try multiple price selectors
                        price_selectors = [
                            '.a-price .a-offscreen',
                            '.a-price-symbol + .a-price-whole',
                            '.a-price-whole',
                            'span.a-price',
                            'span.a-color-price',
                            'span[data-a-color="price"]',
                            'span[data-a-size="l"]',
                            'span[data-a-color="base"]'
                        ]
                        
                        for selector in price_selectors:
                            price_elem = product.select_one(selector)
                            if price_elem and price_elem.text.strip():
                                break
                        
                        # Try multiple rating selectors
                        rating_selectors = [
                            'i.a-icon-star-small span.a-icon-alt',
                            'i.a-icon-star span.a-icon-alt',
                            'span[aria-label*="out of"]',
                            'i[class*="a-icon-star"]',
                            'span[data-rating]',
                            'span[data-a-popover*="rating"]'
                        ]
                        
                        for selector in rating_selectors:
                            rating_elem = product.select_one(selector)
                            if rating_elem and rating_elem.text.strip():
                                break
                        
                        # Try multiple review count selectors
                        review_selectors = [
                            'span.a-size-base.s-underline-text',
                            'span.a-size-base:not(.a-color-base)',
                            'span[aria-label*="ratings"]',
                            'span[data-hook="total-review-count"]',
                            'span[data-hook="review-total"]',
                            'span[class*="review"]',
                            'span[class*="rating"]',
                            'a[href*="reviews"]',
                            'a[class*="review"]'
                        ]
                        
                        for selector in review_selectors:
                            review_count_elem = product.select_one(selector)
                            if review_count_elem and review_count_elem.text.strip():
                                break
                        
                        # Try multiple URL selectors
                        url_selectors = [
                            'h2 a.a-link-normal',
                            'a.a-link-normal.s-no-outline',
                            'a.s-product-image-container',
                            'a[href*="/dp/"]',
                            'a[href*="/gp/"]',
                            'a[href*="/product/"]',
                            'a[class*="link"]',
                            'a[href^="/"]'
                        ]
                        for selector in url_selectors:
                            url_elem = product.select_one(selector)
                            if url_elem and url_elem.get('href'):
                                break
                        
                        # Skip if essential data is missing
                        if not title_elem or not url_elem:
                            if idx <= 5:  # Only print debug for first few products
                                print(f"\n--- Product {idx} ---")
                                print(f"Title found: {bool(title_elem)}")
                                print(f"Price found: {bool(price_elem)}")
                                print(f"Rating found: {bool(rating_elem)}")
                                print(f"Reviews found: {bool(review_count_elem)}")
                                print(f"URL found: {bool(url_elem)}")
                                
                                if not title_elem:
                                    print("Skipping: No title found")
                                if not url_elem:
                                    print("Skipping: No URL found")
                            continue
                            
                        # Clean and prepare the data
                        name = self._clean_text(title_elem.text) if title_elem else 'N/A'
                        price = self._clean_price(price_elem) if price_elem else 'N/A'
                        rating = self._clean_rating(rating_elem) if rating_elem else 'N/A'
                        reviews = self._clean_reviews(review_count_elem) if review_count_elem else '0'
                        
                        # Clean and prepare URL
                        url = 'N/A'
                        if url_elem and 'href' in url_elem.attrs:
                            url = url_elem['href']
                            if not url.startswith(('http://', 'https://')):
                                url = 'https://www.amazon.in' + url.split('?')[0]  # Remove query params
                        
                        product_data = {
                            'source': 'Amazon',
                            'name': name,
                            'price': price,
                            'rating': rating,
                            'reviews': reviews,
                            'url': url
                        }
                        
                        # Add the product if we have at least a name
                        if product_data['name'] != 'N/A':
                            self.products.append(product_data)
                            if len(self.products) <= 10:  # Only print first 10 added products
                                print(f"Added: {product_data['name'][:50]}...")
                            elif len(self.products) == 11:
                                print("... and more (showing first 10)")
                        
                    except Exception as e:
                        import traceback
                        print(f"Error processing a product: {str(e)}")
                        print(traceback.format_exc())
                        continue
                
                # Random delay to avoid being blocked
                time.sleep(random.uniform(2, 5))
                
            except Exception as e:
                print(f"Error scraping Amazon page {page}: {str(e)}")
                # Save error response for debugging
                if 'response' in locals():
                    try:
                        with open(f'error_page_{page}.html', 'w', encoding='utf-8') as f:
                            f.write(response.text)
                    except:
                        pass
                break
    
    def _clean_text(self, text):
        """Clean and normalize text"""
        if not text:
            return 'N/A'
        return ' '.join(text.strip().split())
    
    def _clean_price(self, price_element):
        """Extract and clean price"""
        if not price_element:
            print("No price element")
            return 'N/A'
            
        try:
            if isinstance(price_element, str):
                price_text = price_element
            else:
                price_text = price_element.text.strip()
                
            print(f"Raw price text: {price_text}")
                
            # Handle different price formats and currencies
            price_match = re.search(r'[\u20b9₹$]?\s*([\d,.]+)', price_text)
            if price_match:
                price = price_match.group(1).replace(',', '')
                print(f"Extracted price: {price}")
                return price
                
            print(f"No price match in: {price_text}")
            return 'N/A'
            
        except Exception as e:
            print(f"Error cleaning price: {e}")
            return 'N/A'
    
    def _clean_rating(self, rating_element):
        """Extract and clean rating"""
        if not rating_element:
            return 'N/A'
            
        if isinstance(rating_element, str):
            rating_text = rating_element
        else:
            rating_text = rating_element.text.strip()
            
        rating_match = re.search(r'([\d.]+) out of 5', rating_text)
        if rating_match:
            return rating_match.group(1)
        return 'N/A'
    
    def _clean_reviews(self, review_element):
        """Extract and clean number of reviews"""
        if not review_element:
            return '0'
            
        if isinstance(review_element, str):
            review_text = review_element
        else:
            review_text = review_element.text.strip()
            
        # Extract numbers with commas
        review_match = re.search(r'([\d,]+)', review_text.replace('\u2022', '').strip())
        if review_match:
            return review_match.group(1).replace(',', '')
        return '0'
    
    def save_to_csv(self, filename='products.csv'):
        """Save scraped data to CSV file"""
        if not self.products:
            print("No products to save!")
            return False
            
        try:
            df = pd.DataFrame(self.products)
            # Ensure directory exists
            import os
            os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
            # Save to CSV with proper encoding
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"\nSuccessfully saved {len(df)} products to {os.path.abspath(filename)}")
            print("\nFirst few products:")
            print(df[['name', 'price']].head().to_string(index=False))
            return True
        except Exception as e:
            print(f"Error saving to CSV: {str(e)}")
            return False

if __name__ == "__main__":
    scraper = EcommerceScraper()
    
    print("E-commerce Product Scraper")
    print("==========================")
    
    search_query = input("Enter product to search: ")
    max_pages = int(input("Enter number of pages to scrape (1-5 recommended): ") or "1")
    
    print("\nStarting scraping...")
    scraper.scrape_amazon(search_query, max_pages)
    
    if scraper.products:
        output_file = input("\nEnter output filename (default: products.csv): ") or "products.csv"
        df = scraper.save_to_csv(output_file)
        print(f"\nScraping complete! Found {len(scraper.products)} products.")
        print("\nSample data:")
        print(df.head() if not df.empty else "No data to display")
    else:
        print("No products were scraped. Please check your search query and try again.")
