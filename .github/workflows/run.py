import os
import random
import time
from playwright.sync_api import sync_playwright

DEFAULT_URL = "https://www.youtube.com/watch?v=SEM_DAJ_SVOJE_VIDEO"

PROFILES = [
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36", "sk-SK", "Europe/Bratislava", {"width": 1366, "height": 768}),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36", "cs-CZ", "Europe/Prague", {"width": 1440, "height": 900}),
    ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36", "de-DE", "Europe/Berlin", {"width": 1920, "height": 1080}),
    ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36", "en-GB", "Europe/London", {"width": 412, "height": 915}),
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1", "en-US", "America/New_York", {"width": 390, "height": 844}),
]

HISTORY_URLS = [
    "https://www.youtube.com/",
    "https://www.youtube.com/results?search_query=space+nasa",
    "https://www.youtube.com/results?search_query=astronomy",
]


def try_click_like(page) -> bool:
    sels = [
        'like-button-view-model button[aria-pressed]',
        'button[aria-label*="like this video" i]',
        'button[aria-label*="páči sa mi" i]',
    ]
    for s in sels:
        try:
            el = page.locator(s).first
            if el.count() > 0 and el.is_visible(timeout=2000):
                if el.get_attribute("aria-pressed") == "true":
                    return True
                el.click(timeout=3000)
                return True
        except Exception:
            pass
    return False


def main():
    url = (os.environ.get("VIDEO_URL") or "").strip() or DEFAULT_URL
    bot_count = max(1, min(5, int(os.environ.get("BOTS") or "5")))
    repeats = max(1, min(3, int(os.environ.get("REPEATS") or "2")))
    watch_sec = max(5, min(30, int(os.environ.get("WATCH_SEC") or "10")))
    pause_sec = max(5, min(30, int(os.environ.get("PAUSE_SEC") or "10")))

    raw_p = os.environ.get("PROXIES", "")
    proxies = [x.strip() for x in raw_p.replace("\n", ",").split(",") if x.strip()]

    views_ok = 0
    likes_ok = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])

        for b in range(bot_count):
            ua, loc, tz, vp = random.choice(PROFILES)
            ctx_args = {"user_agent": ua, "locale": loc, "timezone_id": tz, "viewport": vp}
            if proxies:
                ctx_args["proxy"] = {"server": proxies[b % len(proxies)]}

            ctx = browser.new_context(**ctx_args)
            ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")
            page = ctx.new_page()

            for h in random.sample(HISTORY_URLS, k=2):
                try:
                    page.goto(h, wait_until="domcontentloaded", timeout=20000)
                    time.sleep(random.uniform(1.5, 3.0))
                except Exception:
                    pass

            for r in range(repeats):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=20000)
                    time.sleep(1.5)
                    page.keyboard.press("k")
                    if r == 0 and try_click_like(page):
                        likes_ok += 1
                    time.sleep(watch_sec)
                    views_ok += 1
                except Exception:
                    pass

                if r < repeats - 1:
                    time.sleep(pause_sec)

            page.close()
            ctx.close()

        browser.close()

    print(f"Úspešné pozretia: {views_ok}")
    print(f"Úspešné Like: {likes_ok}")


if __name__ == "__main__":
    main()
  
