from playwright.async_api import async_playwright
import asyncio

async def save_session():

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=False)

        context = await browser.new_context()

        page = await context.new_page()

        await page.goto("https://www.linkedin.com/login")

        print("Login manually within 60 seconds")

        await page.wait_for_timeout(60000)

        await context.storage_state(path="linkedin_state.json")

        print("Session saved")

        await browser.close()

asyncio.run(save_session())
