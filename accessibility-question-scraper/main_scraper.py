import json
from scrape_questions import scrape_reddit, scrape_stackoverflow, scrape_ux_stackexchange

def main(return_results=False):
    results = []

    # scrape Reddit
    try: 
        reddit_results = scrape_reddit()
        for title, url in reddit_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "reddit"
            })
    except: pass

    # scrape StackOverflow
    try: 
        stack_results = scrape_stackoverflow()
        for title, url in stack_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "stackoverflow"
            })
    except: pass

    # scrape UX Stack Exchange
    try: 
        ux_results = scrape_ux_stackexchange()
        for title, url in ux_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "ux_stackexchange"
            })
    except: pass

    if return_results: return results
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
