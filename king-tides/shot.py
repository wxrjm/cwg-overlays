import asyncio, pathlib
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width":1920,"height":1080})
        await pg.goto(pathlib.Path("calendar.html").resolve().as_uri()); await pg.evaluate("document.fonts.ready")
        await pg.screenshot(path="CWG 2027 NC King Tides.png"); await b.close()
asyncio.run(main())
