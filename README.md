# E-commerce Product Scraper

A Python script that extracts product information (name, price, rating, etc.) from e-commerce websites and saves the data to a CSV file.

## Features

- Scrapes product data from Amazon
- Extracts product name, price, rating, and number of reviews
- Saves data to a CSV file
- Uses random user agents to avoid blocking
- Includes error handling and rate limiting

## Prerequisites

- Python 3.6+
- Required Python packages (install using `pip install -r requirements.txt`)

## Installation

1. Clone the repository or download the files
2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the script:
   ```
   python scraper.py
   ```
2. Enter the product you want to search for
3. Enter the number of pages to scrape (1-5 recommended)
4. The script will save the results to a CSV file (default: products.csv)

## Output

The script will create a CSV file with the following columns:
- source: The e-commerce website (e.g., 'Amazon')
- name: Product name
- price: Product price
- rating: Product rating (out of 5)
- reviews: Number of reviews
- url: Product URL

## Notes

- Web scraping may be against the terms of service of some websites
- Use responsibly and consider adding delays between requests
- The script includes basic error handling, but may need adjustments for website structure changes

## License

This project is for educational purposes only. Use at your own risk.
