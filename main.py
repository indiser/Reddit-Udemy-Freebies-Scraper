import re
import sys
import time
import requests

# 1. CONSTANTS
limit = 10
ARCTIC = "https://arctic-shift.photon-reddit.com"
RETRIES = 5
RETRY_WAIT_S = 30

PATTERN = re.compile(
    r"(100.*days.*code.*angela.*yu)|"  # Case 1: Course Name ... Instructor
    r"(angela.*yu.*100.*days.*code)|"  # Case 2: Instructor ... Course Name
    r"(100\s*days\s*of\s*code.*python\s*pro\s*bootcamp)", # Case 3: Full Title (No Instructor)
    re.IGNORECASE
)


def fetch_posts():
    """Return list of posts. Retry any failure up to RETRIES times."""
    last_error = None
    for attempt in range(RETRIES + 1):
        try:
            response = requests.get(
                f"{ARCTIC}/api/posts/search",
                params={"subreddit": "udemyfreeebies", "limit": limit, "sort": "desc"},
                timeout=15,
            )
            if response.status_code != 200:
                raise RuntimeError(f"HTTP {response.status_code}: {response.text[:200]}")
            posts = response.json().get("data")
            if not isinstance(posts, list) or not posts:
                raise RuntimeError("Empty or invalid 'data' in response")
            return posts
        except Exception as e:
            last_error = e
            if attempt < RETRIES:
                print(f"Attempt {attempt + 1}/{RETRIES + 1} failed: {e}")
                print(f"Retry in {RETRY_WAIT_S}s ({RETRIES - attempt} retries left)...")
                time.sleep(RETRY_WAIT_S)
    raise RuntimeError(f"Gave up after {RETRIES + 1} attempts. Last error: {last_error}")


print("--- Scraper Hit Verification ---")
try:
    print(f"Scraping {ARCTIC} r/udemyfreeebies...")
    posts = fetch_posts()
    found_count = 0

    for post in posts:
        title = post.get("title", "")
        selftext = post.get("selftext") or ""
        full_text = f"{title} \n {selftext}"

        print(f"- {title}")

        if PATTERN.search(full_text):
            print("\n" + "=" * 40)
            print("MATCH FOUND!")
            print(f"Title: {title}")
            print(f"Link: https://www.reddit.com{post.get('permalink', '')}")
            print("=" * 40)
            found_count += 1

    if found_count == 0:
        print(f"\nNo matches found in the top {limit} posts.")

except Exception as e:
    print(f"CRITICAL FAILURE: {e}")
    sys.exit(1)
