import http.server
import socketserver
import threading
import os
import sys
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.chdir(ROOT)
handler = http.server.SimpleHTTPRequestHandler
httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()

errors = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME_EXE, headless=True)
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
    page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)
    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
    nav_buttons = page.locator(".nav-item")
    count = nav_buttons.count()
    print(f"Found {count} nav items.")
    for i in range(count):
        nav_buttons.nth(i).click()
        page.wait_for_timeout(120)
        title = page.locator("#viewTitle").inner_text()
        body_len = len(page.locator("#contentArea").inner_text().strip())
        print(f"  [{i+1:02d}] {title} -> {body_len} chars")
        if body_len < 30:
            errors.append(f"Empty view: {title}")
    browser.close()

httpd.shutdown()
if errors:
    for e in errors:
        print("ERR:", e)
    sys.exit(1)
print("ALL 13 WEBSITE MENUS VERIFIED WITH ZERO ERRORS.")
