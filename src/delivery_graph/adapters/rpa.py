from __future__ import annotations


async def capture_page(url: str, output_path: str) -> str:
    """Optional RPA evidence capture for systems without an API."""
    from playwright.async_api import async_playwright

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")
        await page.screenshot(path=output_path, full_page=True)
        await browser.close()
    return output_path
