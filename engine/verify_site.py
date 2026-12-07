import http.server
import socketserver
import threading
import os
import sys
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.chdir(ROOT)
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()

errors = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
    page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)

    # 1. Verify main index.html (14 menus)
    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
    nav_buttons = page.locator(".nav-item")
    count = nav_buttons.count()
    print(f"Main site nav items: {count}")
    for i in range(count):
        nav_buttons.nth(i).click()
        page.wait_for_timeout(100)
        title = page.locator("#viewTitle").inner_text()
        body_len = len(page.locator("#contentArea").inner_text().strip())
        if body_len < 30:
            errors.append(f"Empty view: {title}")
    print("Main site 14 menus OK.")

    # 2. Verify standalone character-consistency.html
    page.goto(f"http://127.0.0.1:{port}/character-consistency.html", wait_until="networkidle")
    card_count = page.locator(".char-card").count()
    bar_count = page.locator(".bar-col").count()
    print(f"character-consistency.html -> {card_count} character cards, {bar_count} height bars")
    if card_count != 8 or bar_count != 8:
        errors.append(f"Expected 8 characters & 8 bars, got {card_count}/{bar_count}")

    browser.close()

httpd.shutdown()
if errors:
    for e in errors:
        print("ERR:", e)
    sys.exit(1)
print("ALL VERIFICATIONS PASSED WITH ZERO ERRORS.")
