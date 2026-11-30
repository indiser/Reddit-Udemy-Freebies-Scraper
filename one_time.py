import re
import sys
import time
import requests

PATTERN = re.compile(
    r"(100.*days.*code.*angela.*yu)|"  # Case 1: Course Name ... Instructor
    r"(angela.*yu.*100.*days.*code)|"  # Case 2: Instructor ... Course Name
    r"(100\s*days\s*of\s*code.*python\s*pro\s*bootcamp)", # Case 3: Full Title (No Instructor)
    re.IGNORECASE
)

ARCTIC = "https://arctic-shift.photon-reddit.com"
LIMIT = 25
RETRIES = 5
RETRY_WAIT_S = 30


def fetch_daily_selftext():
    """Return selftext of newest 'Udemy Free Courses' post. Retry any failure."""
    last_error = None
    for attempt in range(RETRIES + 1):
        try:
            response = requests.get(
                f"{ARCTIC}/api/posts/search",
                params={"subreddit": "udemyfreeebies", "limit": LIMIT, "sort": "desc"},
                timeout=15,
            )
            if response.status_code != 200:
                raise RuntimeError(f"HTTP {response.status_code}: {response.text[:200]}")

            posts = response.json().get("data")
            if not isinstance(posts, list) or not posts:
                raise RuntimeError("Empty or invalid 'data' in response")

            post = next((p for p in posts if "Udemy Free Courses" in p.get("title", "")), None)
            if not post:
                raise RuntimeError(f"No daily post in newest {LIMIT} posts")

            selftext = post.get("selftext") or ""
            if not selftext.strip():
                raise RuntimeError("Daily post has empty selftext")

            print(f"Using post: {post['title']}")
            return selftext
        except Exception as e:
            last_error = e
            if attempt < RETRIES:
                print(f"Attempt {attempt + 1}/{RETRIES + 1} failed: {e}")
                print(f"Retry in {RETRY_WAIT_S}s ({RETRIES - attempt} retries left)...")
                time.sleep(RETRY_WAIT_S)
    raise RuntimeError(f"Gave up after {RETRIES + 1} attempts. Last error: {last_error}")


try:
    data = fetch_daily_selftext()
except Exception as e:
    print(f"CRITICAL FAILURE: {e}")
    sys.exit(1)

with open("courses.txt", "w", encoding="utf-8") as filp:
    filp.write(data)

print("--- Scraper Hit Verification ---")
lines = data.splitlines()
matches = [line for line in lines if PATTERN.search(line)]
if matches:
    for m in matches:
        print(f"Match found: {m.strip()}")
else:
    print("No match found")
