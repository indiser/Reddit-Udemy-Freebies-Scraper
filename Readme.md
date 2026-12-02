# Reddit Udemy Freebies Scraper

A Python scraper that monitors r/udemyfreeebies to detect when **"100 Days of Code: The Complete Python Pro Bootcamp by Angela Yu"** is posted for free.

## Why Arctic Shift Instead of Reddit's API?

Reddit's `.json` API endpoint is **completely dead for unauthenticated requests** — it returns a login wall regardless of headers or user-agent spoofing. The RSS feed (`.rss`) also requires authentication via session cookies, which expire and need manual re-exporting.

This scraper uses the **[Arctic Shift API](https://arctic-shift.photon-reddit.com)** instead, which:
- Is a public, unauthenticated Reddit data mirror
- Requires no Reddit account, no cookies, no browser extensions
- Returns clean JSON with full post data including `title`, `selftext`, and `permalink`
- Supports subreddit search with sorting and limits

> No login. No cookies. No TLS tricks. Just a plain HTTP GET.

## Files

| File | Purpose |
|------|---------|
| `main.py` | Main scraper — fetches latest posts and prints any pattern matches |
| `one_time.py` | One-time script — finds the "Udemy Free Courses" megathread and saves its raw content to `courses.txt` |
| `courses.txt` | Output file written by `one_time.py` |
| `requirements.txt` | Python dependencies |

## Installation

### Prerequisites
- Python 3.7+
- pip

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install requests
```

## Usage

### `main.py` — Scan Latest Posts for a Match

Fetches the latest 10 posts from r/udemyfreeebies via Arctic Shift and checks each one against the pattern.

```bash
python main.py
```

**Output Example:**
```
--- Scraper Hit Verification ---
Scraping https://arctic-shift.photon-reddit.com r/udemyfreeebies...

- Udemy Free Courses - June 2025
- 100 Days of Code: The Complete Python Pro Bootcamp by Angela Yu

========================================
MATCH FOUND!
Title: 100 Days of Code: The Complete Python Pro Bootcamp by Angela Yu
Link: https://www.reddit.com/r/udemyfreeebies/comments/abc123/...
========================================
```

If no match is found:
```
No matches found in the top 10 posts.
```

### `one_time.py` — Save the Megathread to `courses.txt`

Searches the latest 25 posts for one titled "Udemy Free Courses", then saves its raw `selftext` (markdown body) to `courses.txt`. Also runs the pattern against every line and prints any matches.

```bash
python one_time.py
```

**Output Example:**
```
Using post: Udemy Free Courses - June 2025
--- Scraper Hit Verification ---
Match found: 100 Days of Code: The Complete Python Pro Bootcamp by Angela Yu
```

Output is written to `courses.txt` as raw Reddit markdown.

## How It Works

### `main.py`
1. Sends a GET request to `https://arctic-shift.photon-reddit.com/api/posts/search` with `subreddit=udemyfreeebies`, `limit=10`, `sort=desc`
2. Iterates over each post, combining `title` + `selftext` into a single string
3. Runs the regex pattern against that string
4. Prints all post titles, and prints full match details if the pattern hits
5. Retries up to 5 times (30s wait between attempts) on any failure
6. Exits with code `1` on total failure

### `one_time.py`
1. Same Arctic Shift request with `limit=25`
2. Finds the first post whose title contains `"Udemy Free Courses"`
3. Writes its `selftext` to `courses.txt`
4. Scans each line of the saved text for pattern matches and prints them
5. Same retry logic — 5 retries, 30s wait, exits with code `1` on failure

## Pattern Matching

```python
PATTERN = re.compile(
    r"(100.*days.*code.*angela.*yu)|"               # Course ... Instructor
    r"(angela.*yu.*100.*days.*code)|"               # Instructor ... Course
    r"(100\s*days\s*of\s*code.*python\s*pro\s*bootcamp)",  # Full title
    re.IGNORECASE
)
```

Matches any of:
- `"100 Days of Code"` + `"Angela Yu"` in any order
- `"100 Days of Code: The Complete Python Pro Bootcamp"` (no instructor needed)

## Technical Details

### API Endpoint

- **Base URL**: `https://arctic-shift.photon-reddit.com`
- **Endpoint**: `/api/posts/search`
- **Params**: `subreddit=udemyfreeebies`, `limit=<n>`, `sort=desc`
- **Auth**: None required
- **Response**: JSON with a `data` array of post objects

### Retry Logic

Both scripts retry failed requests automatically:

| Constant | Value | Meaning |
|----------|-------|---------|
| `RETRIES` | `5` | Max retry attempts |
| `RETRY_WAIT_S` | `30` | Seconds to wait between retries |

On total failure, the script prints `CRITICAL FAILURE: ...` and exits with code `1`.

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| `HTTP 4xx / 5xx` | Arctic Shift API issue | Wait and retry; check [Arctic Shift status](https://arctic-shift.photon-reddit.com) |
| `Empty or invalid 'data'` | API returned unexpected structure | Retry; may be a temporary outage |
| `No daily post in newest N posts` | Megathread not in latest posts | Increase `LIMIT` in `one_time.py` |
| `Daily post has empty selftext` | Post body not yet populated | Wait and retry |
| `CRITICAL FAILURE` | All retries exhausted | Check internet connection or API availability |

## Customization

### Track a Different Course

Edit `PATTERN` in `main.py` or `one_time.py`:

```python
PATTERN = re.compile(r"your.*course.*name", re.IGNORECASE)
```

### Change the Post Limit

```python
limit = 25  # in main.py
LIMIT = 50  # in one_time.py
```

### Change Retry Behaviour

```python
RETRIES = 3       # fewer retries
RETRY_WAIT_S = 60 # longer wait between attempts
```

## Limitations

- **Arctic Shift Availability** — Depends on a third-party mirror; not guaranteed uptime
- **Data Freshness** — Arctic Shift may lag slightly behind live Reddit posts
- **Manual Execution** — No built-in scheduler; run manually or via cron/Task Scheduler
- **Megathread Depth** — `one_time.py` only searches the latest 25 posts for the megathread

## Future Enhancements

- [ ] Periodic auto-monitoring with `schedule`
- [ ] Email or Discord notification on match
- [ ] Track multiple courses simultaneously
- [ ] Increase search depth if megathread is not in latest posts

## Dependencies

| Package | Purpose |
|---------|---------|
| `requests` | HTTP requests to the Arctic Shift API |

## License

For educational purposes. Ensure compliance with Reddit's Terms of Service and Udemy's policies.

---

**Status:** ✅ Active — using Arctic Shift API (Reddit `.json` and `.rss` are dead for unauthenticated use)
