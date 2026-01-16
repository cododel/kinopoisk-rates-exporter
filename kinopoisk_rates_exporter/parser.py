from urllib.parse import urljoin
from bs4 import BeautifulSoup
from typing import List, Optional
from .models import Vote

BASE_URL = "https://www.kinopoisk.ru"

def parse_votes_page(html: str) -> List[Vote]:
    """
    Parses Kinopoisk user votes page.
    """
    soup = BeautifulSoup(html, "html.parser")
    results = []

    # Old layout: Table of ratings
    table = soup.find("table", class_="ratings") or soup.find("table", {"class": "js-ratings"})
    if table:
        rows = table.find_all("tr", class_="js-rating-item")
        for row in rows:
            # film link
            link = row.find("a", class_="js-tooltip")
            if not link:
                continue

            film_url = urljoin(BASE_URL, link.get("href"))
            film_id = None
            try:
                parts = link.get("href").strip("/").split("/")
                if len(parts) >= 2 and parts[0] == "film":
                    film_id = parts[1]
            except Exception:
                pass

            title_ru = link.get_text(strip=True)

            orig_title = None
            year = None
            extra = row.find("span", class_="gray") or row.find("span", class_="nameEng")
            if extra:
                txt = extra.get_text(" ", strip=True)
                if "," in txt:
                    maybe_title, maybe_year = [t.strip() for t in txt.rsplit(",", 1)]
                    orig_title = maybe_title or None
                    if maybe_year.isdigit():
                        year = maybe_year

            # user rating
            rating_td = row.find("td", class_="rating")
            rating = rating_td.get_text(strip=True) if rating_td else None

            # rating date
            date_td = row.find("td", class_="date")
            date = date_td.get_text(strip=True) if date_td else None

            results.append(
                Vote(
                    title_ru=title_ru,
                    title_orig=orig_title,
                    year=year,
                    rating=rating,
                    date=date,
                    film_url=film_url,
                    film_id=film_id,
                )
            )
        return results

    # New layout: profileFilmsList
    list_container = soup.find("div", class_="profileFilmsList")
    if list_container:
        items = list_container.find_all("div", class_="item")
        for item in items:
            info = item.find("div", class_="info")
            if not info:
                continue
                
            link = info.find("div", class_="nameRus").find("a")
            if not link:
                continue
                
            film_url = urljoin(BASE_URL, link.get("href"))
            film_id = None
            try:
                parts = link.get("href").strip("/").split("/")
                if len(parts) >= 2 and (parts[0] == "film" or parts[0] == "series"):
                    film_id = parts[1]
            except Exception:
                pass

            title_full = link.get_text(" ", strip=True).replace("\n", " ")
            # title_full is often like "Film Name (2023)" or "Series Name (сериал, 2023 – ...)"
            title_ru = " ".join(title_full.split()) # normalize whitespace
            year = None
            
            # Try to extract year from parentheses
            if "(" in title_full:
                import re
                year_match = re.search(r'\(.*(\d{4}).*\)', title_full)
                if year_match:
                    year = year_match.group(1)

            orig_title_div = info.find("div", class_="nameEng")
            orig_title = orig_title_div.get_text(strip=True) if orig_title_div else None
            if orig_title == "\xa0" or not orig_title: # handle &nbsp;
                orig_title = None

            # user rating
            # We look for:
            # 1. <div class="vote">NUMBER</div>
            # 2. <div class="myVote">NUMBER</div>
            # 3. Any div with class containing 'myVote' or 'show_vote'
            # 4. Fallback to extracting from ur_data if needed (but HTML is preferred)
            
            # Strategy A: Explicit class match
            vote_div = item.find("div", class_="vote")
            if not vote_div or not vote_div.get_text(strip=True):
                # Fallback to myVote (common in layout with .selects)
                vote_div = item.find("div", class_="myVote")
            
            # Strategy B: Regex or partial class match if still not found
            if not vote_div or not vote_div.get_text(strip=True):
                import re
                vote_div = item.find("div", class_=re.compile(r"myVote|vote_widget|show_vote"))
                
                # If it's the vote_widget container, we need to find the specific myVote inside it
                if vote_div and "myVote" not in vote_div.get("class", []):
                    inner_vote = vote_div.find("div", class_=re.compile(r"myVote|show_vote"))
                    if inner_vote:
                        vote_div = inner_vote

            rating = None
            if vote_div:
                rating_text = vote_div.get_text(strip=True).replace("\n", "")
                if rating_text and rating_text != "мояоценка":
                    rating = rating_text
            
            # Special case: check if it's the 0 value or similar
            if not rating:
                # Some layouts might have it in a b tag inside rating_user span
                span = item.find("span", id=re.compile(r"rating_user"))
                if span:
                    div = span.find("div", class_="myVote")
                    if div:
                        rating = div.get_text(strip=True)

            # Strategy C: Script-based fallback (reliable for many layouts)
            if not rating:
                script = item.find("script", string=re.compile(r"ur_data\.push"))
                if script:
                    match = re.search(r"rating:\s*'(\d+)'", script.string)
                    if match:
                        rating = match.group(1)

            # rating date
            date_div = item.find("div", class_="date")
            date = date_div.get_text(strip=True) if date_div else None

            results.append(
                Vote(
                    title_ru=title_ru,
                    title_orig=orig_title,
                    year=year,
                    rating=rating,
                    date=date,
                    film_url=film_url,
                    film_id=film_id,
                )
            )
        return results

    return []

def extract_total_votes(html: str) -> Optional[int]:
    """
    Attempts to extract the total number of votes from the page.
    """
    soup = BeautifulSoup(html, "html.parser")
    import re

    # Strategy 1: Look for "фильмы и сериалы" or "оценки" count in profile tabs
    # The layout in user.html has spans with random classes
    for a in soup.find_all("a"):
        text = a.get_text()
        if "фильмы и сериалы" in text or "оценки" in text.lower():
            # Try to find a number in this link or its children
            nums = re.findall(r'\d+', text.replace('\xa0', '').replace(' ', ''))
            if nums:
                return int(nums[0])
            # Check siblings or parents if not in text
            count_span = a.find("span", class_=re.compile(r"count|nBis"))
            if count_span and count_span.get_text(strip=True).isdigit():
                return int(count_span.get_text(strip=True))

    # Strategy 2: Look for title "Оценки (123)"
    title = soup.find("title")
    if title:
        match = re.search(r'\((\d+)\)', title.get_text())
        if match:
            return int(match.group(1))
            
    # Strategy 3: Look for "все оценки" or similar text
    total_text = soup.find(string=re.compile(r'всего.*?(\d+)|оценок.*?(\d+)', re.IGNORECASE))
    if total_text:
        match = re.search(r'(\d+)', total_text)
        if match:
            return int(match.group(1))

    return None

def find_next_page_url(html: str) -> Optional[str]:
    soup = BeautifulSoup(html, "html.parser")
    # Kinopoisk uses either .paginator or .navigator for paging
    pager = soup.find("div", class_="paginator") or soup.find("div", class_="navigator")
    if not pager:
        return None
        
    # Strategy 1: Look for explicit 'next' markers
    next_link = (
        pager.find("a", string="вперёд") or 
        pager.find("a", string="»") or
        pager.find("a", rel="next")
    )
    
    # Strategy 2: If no explicit marker, find the current page (usually a span) 
    # and take the first anchor that follows it.
    if not next_link:
        current = pager.find(["span", "li"], class_=["current", "active"])
        if not current:
            # Maybe it's just a span without class inside the list
            list_ul = pager.find("ul", class_="list")
            if list_ul:
                current = list_ul.find("span")
        
        if current:
            # Find next tag that is an 'a'
            sibling = current.find_next_sibling()
            if sibling and sibling.name == "li":
                next_link = sibling.find("a")
            elif sibling and sibling.name == "a":
                next_link = sibling

    if not next_link:
        return None
        
    href = next_link.get("href")
    if not href:
        return None
    return urljoin(BASE_URL, href)
