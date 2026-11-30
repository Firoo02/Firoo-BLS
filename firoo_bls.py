"""
Firoo BLS - BLS Spain (Egypt) appointment watcher - notify only.

What it does: every CHECK_EVERY_MIN minutes it opens the BLS site in a real
visible Chrome window (saved profile), and for each category you listed reads
whether the page says "No Appointments Available". If anything else shows up,
it alerts you (Windows toast + Telegram message + sound).

What it does NOT do: it never books, never solves or bypasses the number-grid
check, never changes IP, never retries after a block. When BLS asks for the
number-grid or a login code, the script stops and alerts YOU to do it in the
open window, then continues. It stops completely on "Too Many Requests".

Credentials: never stored in this folder. Log in by hand in the window the
first time (the profile keeps the session). Optionally set BLS_EMAIL as an
environment variable to prefill the email only.
"""
import re, os, sys, time, random, datetime, json, urllib.request, urllib.parse
from playwright.sync_api import sync_playwright

CHECK_EVERY_MIN = 60          # do not go below 30; BLS rate-limits by IP
JITTER_MIN = 10               # random +/- so it is not a perfect clock
ACTIVE_HOURS = (8, 17)        # only check between 08:00 and 17:00 your PC local time
LOCATIONS = ["Cairo", "Alexandria"]
VISA_TYPE = "Schengen visa"
SUB_TYPE = "Schengen Visa"
CATEGORIES = ["Normal", "Prime Time"]   # Premium is a paid lounge: add only if you want it
BASE = "https://egypt.blsspainglobal.com"
BOOK_URL = BASE + "/Global/bls/visatypeverification"
PROFILE_DIR = os.path.join(os.path.expanduser("~"), ".firoo_bls_profile")
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firoo_bls.log")

TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "")   # optional: Telegram bot token
TG_CHAT = os.environ.get("TG_CHAT_ID", "")      # optional: your chat id

def log(msg):
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def notify(title, body):
    log(f"NOTIFY: {title} - {body}")
    try:
        import winsound
        for _ in range(3):
            winsound.Beep(1000, 400)
    except Exception:
        pass
    try:
        from plyer import notification
        notification.notify(title=title, message=body, timeout=15)
    except Exception:
        pass
    if TG_TOKEN and TG_CHAT:
        try:
            data = urllib.parse.urlencode({"chat_id": TG_CHAT, "text": f"{title}\n{body}"}).encode()
            urllib.request.urlopen(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data, timeout=15)
        except Exception as e:
            log(f"telegram failed: {e}")

def body_text(page):
    try:
        return page.inner_text("body")
    except Exception:
        return ""

def wait_for_human(page, why):
    """Stop and ask the user to finish a step by hand. Gives up after 15 min."""
    notify("Firoo BLS needs you", why)
    end = time.time() + 15 * 60
    while time.time() < end:
        time.sleep(5)
        t = body_text(page)
        if "Book New Appointment" in t and "Verify Selection" in t or "Location" in t:
            return True
    return False

def pick(page, label, option):
    """BLS uses Kendo dropdowns. Several hidden copies of the form exist, so only
    use the VISIBLE label, click the dropdown that follows it, then click the list item."""
    lab = page.locator("label.form-label:visible", has_text=label).first
    lab.locator("xpath=following::span[contains(@class,'k-dropdown')][1]").click()
    page.wait_for_timeout(800)
    page.locator(".k-animation-container li:visible", has_text=option).filter(
        has_text=re.compile(r"^\s*" + re.escape(option) + r"\s*$")).first.click()
    page.wait_for_timeout(2500)

def check_one(page, location, category):
    page.goto(BOOK_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    t = body_text(page)
    if "Too Many Requests" in t or "excessive requests" in t:
        return "RATE_LIMITED"
    if "Login" in page.url or "login" in page.url.lower() or "Email" in t and "Verify" in t and "Location" not in t:
        return "NEED_LOGIN"
    # The form only appears after "Verify Selection" (number-grid may be shown).
    if page.get_by_text("Verify Selection").count():
        page.get_by_text("Verify Selection").first.click()
        page.wait_for_timeout(4000)
        t = body_text(page)
        if "Please select all boxes" in t:
            return "NEED_HUMAN"
    pick(page, "Location", location)
    pick(page, "Visa Type", VISA_TYPE)
    pick(page, "Visa Sub Type", SUB_TYPE)
    pick(page, "Appointment Category", category)
    page.get_by_role("button", name="Submit").first.click()
    page.wait_for_timeout(5000)
    t = body_text(page)
    if "Too Many Requests" in t or "excessive requests" in t:
        return "RATE_LIMITED"
    if "No Appointments Available" in t or "no slots are available" in t:
        return "NONE"
    if "Please select all boxes" in t:
        return "NEED_HUMAN"
    return "MAYBE_SLOTS"      # anything else = go look yourself

def in_active_hours():
    h = datetime.datetime.now().hour   # uses your PC local time
    return ACTIVE_HOURS[0] <= h < ACTIVE_HOURS[1]

def main():
    if CHECK_EVERY_MIN < 30:
        sys.exit("Interval too short. Minimum is 30 minutes.")
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(PROFILE_DIR, channel="chrome", headless=False)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(BASE + "/Global/account/login")
        notify("Firoo BLS started", "If you are not logged in, log in by hand in the window (email, number grid, password). Then leave it open.")
        while True:
            if not in_active_hours():
                time.sleep(600); continue
            for loc in LOCATIONS:
                for cat in CATEGORIES:
                    try:
                        r = check_one(page, loc, cat)
                    except Exception as e:
                        r = f"ERROR {type(e).__name__}"
                    log(f"{loc} / {cat}: {r}")
                    if r == "MAYBE_SLOTS":
                        notify("Firoo BLS: possible appointment!", f"{loc} / {cat}. Open the window and check now. The script will not book.")
                    elif r == "RATE_LIMITED":
                        notify("Firoo BLS - rate limit, stopped", "BLS says too many requests. Stopped on purpose. Wait a few hours before running again.")
                        ctx.close(); return
                    elif r in ("NEED_LOGIN", "NEED_HUMAN"):
                        if not wait_for_human(page, "Log in / finish the number-grid in the open BLS window."):
                            notify("Firoo BLS stopped", "Nobody finished the login in 15 minutes.")
                            ctx.close(); return
                    time.sleep(random.randint(20, 40))   # pause between categories
            time.sleep((CHECK_EVERY_MIN + random.randint(-JITTER_MIN, JITTER_MIN)) * 60)

if __name__ == "__main__":
    main()
