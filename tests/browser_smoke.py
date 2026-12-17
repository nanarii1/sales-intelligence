"""Run with pip install playwright; playwright install chromium; python tests/browser_smoke.py."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
import csv
ROOT=Path(__file__).parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1280,"height":900},accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{server.server_port}/docs/index.html")
        page.locator("#month").select_option("2026-01")
        page.locator("#channel").select_option("Inbound")
        page.locator("#product").select_option("Cloud")
        with page.expect_download() as download:
            page.get_by_role("button",name="Export CSV").click()
        with open(download.value.path(),newline="") as file:
            rows=list(csv.DictReader(file))
        assert all(r["month"]=="2026-01" and r["channel"]=="Inbound" and r["product"]=="Cloud" for r in rows)
        expected=sum(int(r["value_cents"]) for r in rows if r["stage"]=="Won")/100
        actual=float(page.locator("#revenue").inner_text().replace("$","").replace(",",""))
        assert actual==round(expected),(actual,expected)
        for name in ("month","channel","product"): page.locator("#"+name).select_option("")
        assert not errors, errors
        (ROOT/"artifacts").mkdir(exist_ok=True)
        page.screenshot(path=str(ROOT/"artifacts/preview.png"),full_page=True)
        browser.close()
        print("Browser smoke tests passed")
finally:
    server.shutdown()
