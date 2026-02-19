from playwright.async_api import async_playwright
import os
from config import STATE_FILE


class SessionManager:

    @staticmethod
    async def create_session():

        async with async_playwright() as p:

            browser = await p.chromium.launch(headless=False)

            context = await browser.new_context()

            page = await context.new_page()

            await page.goto("https://www.linkedin.com/login")

            # WAIT until user logs in fully
            await page.wait_for_url("https://www.linkedin.com/feed/", timeout=300000)

            await context.storage_state(path=STATE_FILE)

            await browser.close()

            print("Session saved.")


    @staticmethod
    async def ensure_session():

        if not os.path.exists(STATE_FILE):
            await SessionManager.create_session()