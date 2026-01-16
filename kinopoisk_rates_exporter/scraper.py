import csv
import time
import random
import requests
from typing import List, Generator, Optional
from .parser import parse_votes_page, find_next_page_url, extract_total_votes, BASE_URL
from .models import Vote
from .logger import logger

class CaptchaError(Exception):
    """Raised when Kinopoisk serves a captcha."""
    pass

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/121.0.0.0 Safari/537.36"
    )
}

def fetch_page(url: str, cookies: Optional[dict] = None) -> str:
    logger.debug(f"Fetching page: {url}")
    resp = requests.get(url, headers=HEADERS, cookies=cookies)
    resp.raise_for_status()
    return resp.text

def scrape_user_votes(user_id: str, cookies: Optional[dict] = None, on_total_votes: Optional[callable] = None) -> Generator[Vote, None, None]:
    logger.info(f"Starting scraping for user {user_id}")
    url = f"{BASE_URL}/user/{user_id}/votes/list/"
    
    first_page = True
    while url:
        html = fetch_page(url, cookies=cookies)
        
        # Check for captcha in the HTML (before parsing votes)
        if any(marker in html for marker in ["confirm_captcha", "confirm-captcha", "checkbox-captcha-form", "smart-captcha"]):
            logger.error("Captcha detected!")
            raise CaptchaError("Kinopoisk requires captcha confirmation. Please provide session cookies via --cookies.")

        if first_page and on_total_votes:
            total = extract_total_votes(html)
            if total:
                on_total_votes(total)
            first_page = False

        votes = parse_votes_page(html)
        logger.info(f"Found {len(votes)} votes on page")
        if not votes:
            # Debug: save HTML to see what's wrong
            debug_file = "debug_page_content.html"
            with open(debug_file, "w", encoding="utf-8") as f:
                f.write(html)
            logger.error(f"No votes found. Page content saved to {debug_file} for inspection.")
            break
            
        for vote in votes:
            yield vote

        next_url = find_next_page_url(html)
        if not next_url or next_url == url:
            logger.debug("No next page found")
            break
        url = next_url

        # Random delay to be polite
        time.sleep(random.uniform(1.0, 2.5))

def save_votes_to_csv(votes: List[Vote], out_csv: str):
    logger.info(f"Saving {len(votes)} votes to {out_csv}")
    fieldnames = [
        "title_ru",
        "title_orig",
        "year",
        "rating",
        "date",
        "film_url",
        "film_id",
    ]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows([v.to_dict() for v in votes])
