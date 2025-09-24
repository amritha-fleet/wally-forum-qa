#!/usr/bin/env python3
"""
Scheduled scraper for accessibility questions with time-based intervals
Runs at 10 AM and 5 PM with different time ranges
"""

import sys
import os
from datetime import datetime, timedelta
import json
from scrape_questions import scrape_reddit, scrape_stackoverflow, scrape_ux_stackexchange
from ses import send_email

def get_time_range_for_current_run():
    """
    Determine the time range based on current time
    Returns tuple of (start_time, end_time, description)
    """
    now = datetime.now()
    current_hour = now.hour
    
    if current_hour >= 10 and current_hour < 17:  # 10 AM to 5 PM
        # Morning run (10 AM) - crawl from 5 PM previous day to 10 AM current day
        start_time = now.replace(hour=17, minute=0, second=0, microsecond=0) - timedelta(days=1)
        end_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
        description = "Morning Report (5 PM previous day to 10 AM current day)"
    else:  # Evening run (5 PM) - crawl from 10 AM to 5 PM current day
        start_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
        end_time = now.replace(hour=17, minute=0, second=0, microsecond=0)
        description = "Evening Report (10 AM to 5 PM current day)"
    
    return start_time, end_time, description

def scrape_questions_with_time_filter():
    """
    Scrape questions from all sources
    Note: The current scraper doesn't support time filtering,
    so we'll scrape all recent questions and let the email system handle it
    """
    results = []
    
    # Scrape Reddit
    try:
        reddit_results = scrape_reddit()
        for title, url in reddit_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "reddit",
                "scraped_at": datetime.now().isoformat()
            })
    except Exception as e:
        print(f"Error scraping Reddit: {e}")
    
    # Scrape StackOverflow
    try:
        stack_results = scrape_stackoverflow()
        for title, url in stack_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "stackoverflow",
                "scraped_at": datetime.now().isoformat()
            })
    except Exception as e:
        print(f"Error scraping StackOverflow: {e}")
    
    # Scrape UX Stack Exchange
    try:
        ux_results = scrape_ux_stackexchange()
        for title, url in ux_results:
            results.append({
                "title": title,
                "url": url,
                "author": "unknown",
                "source": "ux_stackexchange",
                "scraped_at": datetime.now().isoformat()
            })
    except Exception as e:
        print(f"Error scraping UX Stack Exchange: {e}")
    
    return results

def generate_email_content(questions, time_range_info):
    """
    Generate HTML email content with the scraped questions
    """
    start_time, end_time, description = time_range_info
    
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #f4f4f4; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .question {{ margin-bottom: 20px; padding: 15px; border-left: 4px solid #007cba; background-color: #f9f9f9; }}
            .question-title {{ font-weight: bold; color: #333; margin-bottom: 8px; }}
            .question-meta {{ color: #666; font-size: 12px; margin-bottom: 5px; }}
            .question-link {{ color: #007cba; text-decoration: none; }}
            .question-link:hover {{ text-decoration: underline; }}
            .summary {{ background-color: #e8f4fd; padding: 10px; border-radius: 5px; margin-bottom: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>🔍 Accessibility Questions Report</h2>
            <p><strong>{description}</strong></p>
            <p>Scraped on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <h3>📊 Summary</h3>
            <p>Found <strong>{len(questions)}</strong> accessibility-related questions</p>
        </div>
    """
    
    if questions:
        html_content += "<h3>📋 Questions Found:</h3>"
        
        for i, question in enumerate(questions, 1):
            html_content += f"""
            <div class="question">
                <div class="question-title">{i}. {question['title']}</div>
                <div class="question-meta">
                    Source: {question['source'].title()} | 
                    Scraped: {question['scraped_at']}
                </div>
                <div>
                    <a href="{question['url']}" class="question-link" target="_blank">View Question →</a>
                </div>
            </div>
            """
    else:
        html_content += "<p>No accessibility questions found in this time period.</p>"
    
    html_content += """
    </body>
    </html>
    """
    
    return html_content

def main():
    """
    Main function to run the scheduled scraper
    """
    try:
        # Get time range info
        time_range_info = get_time_range_for_current_run()
        start_time, end_time, description = time_range_info
        
        print(f"Starting scheduled scraper: {description}")
        print(f"Time range: {start_time} to {end_time}")
        
        # Scrape questions
        questions = scrape_questions_with_time_filter()
        
        print(f"Found {len(questions)} questions")
        
        # Generate email content
        email_content = generate_email_content(questions, time_range_info)
        
        # Send email
        subject = f"Accessibility Questions Report - {description}"
        send_email(subject, email_content)
        
        print(f"✅ Email sent successfully with {len(questions)} questions")
        
        # Save results to file for debugging
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"scraped_questions_{timestamp}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(questions, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")
        
    except Exception as e:
        print(f"❌ Error in scheduled scraper: {e}")
        # Send error email
        try:
            error_subject = "Accessibility Scraper Error"
            error_content = f"""
            <html>
            <body>
                <h2>❌ Scraper Error</h2>
                <p>An error occurred while running the accessibility questions scraper:</p>
                <p><strong>Error:</strong> {str(e)}</p>
                <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </body>
            </html>
            """
            send_email(error_subject, error_content)
            print("Error notification email sent")
        except:
            print("Failed to send error notification email")
        
        sys.exit(1)

if __name__ == "__main__":
    main()
