import json
from scraping.reddit_scraper import scrape_reddit
from scraping.stack_scraper import scrape_stackoverflow
from scraping.quora_scraper import scrape_quora  # new Quora scraper

def main():
    results = []

    # Collect from Reddit
    try:
        reddit_qs = scrape_reddit()
        results.extend(reddit_qs)
    except Exception as e:
        print(f"Error scraping Reddit: {e}")

    # Collect from StackOverflow
    try:
        stack_qs = scrape_stackoverflow()
        results.extend(stack_qs)
    except Exception as e:
        print(f"Error scraping StackOverflow: {e}")

    # Collect from Quora
    try:
        quora_qs = scrape_quora()
        results.extend(quora_qs)
    except Exception as e:
        print(f"Error scraping Quora: {e}")

    # Ensure results is list of dicts
    output = [
        {
            "title": q.get("title", ""),
            "url": q.get("url", ""),
            "author": q.get("author", "unknown"),
            "source": q.get("source", "")  # optional field to identify site
        }
        for q in results
    ]

    # Print JSON for n8n
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
