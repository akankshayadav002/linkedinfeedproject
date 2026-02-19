from playwright.async_api import async_playwright
from loguru import logger


class LinkedInAgent:

    def __init__(self):

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

        self.started = False


    async def start(self):

        if self.started:
            return


        try:

            self.playwright = await async_playwright().start()

            self.browser = await self.playwright.chromium.launch(
                headless=False
            )

            self.context = await self.browser.new_context(
                storage_state="linkedin_state.json"
            )

            self.page = await self.context.new_page()

            self.started = True


        except Exception as e:

            logger.error(f"Failed to start browser: {e}")
            raise


    async def stop(self):

        if not self.started:
            return

        logger.info("Stopping browser session")

        try:

            await self.browser.close()

            await self.playwright.stop()

            self.started = False

            logger.info("Browser session stopped")

        except Exception as e:

            logger.error(f"Error stopping browser: {e}")


    async def like_post(self, post_url: str):

        if not post_url:
            logger.error("Invalid post URL for like")
            return

        await self.start()

        page = await self.context.new_page()

        try:

            logger.info(f"Liking post: {post_url}")

            await page.goto(post_url, timeout=60000)

            await page.wait_for_timeout(5000)

            like_button = page.locator(
                "button[aria-label*='Like']"
            ).first

            if await like_button.count() == 0:
                logger.warning("Like button not found")
                return

            await like_button.click()
            await page.wait_for_timeout(2000)

        except Exception as e:

            logger.error(f"Error liking post: {e}")

        finally:

            await page.close()


    async def comment_post(self, post_url: str, comment: str):

        if not post_url:
            logger.error("Invalid post URL for comment")
            return

        await self.start()

        page = await self.context.new_page()

        try:
            await page.goto(post_url, timeout=60000)
            await page.wait_for_timeout(5000)
            comment_button = page.locator(
                "button[aria-label*='Comment']"
            ).first

            await comment_button.wait_for(timeout=15000)
            await comment_button.click()
            await page.wait_for_timeout(3000)

            editor = page.locator(
                "div.ql-editor[contenteditable='true']:visible"
            ).first

            await editor.wait_for(timeout=15000)
            await editor.click()
            await editor.fill(comment)

            # Trigger LinkedIn input event
            await editor.press(" ")
            await editor.press("Backspace")
            await page.wait_for_timeout(2000)


            # Submit comment
            selectors = [
                "button.comments-comment-box__submit-button",
                "button.artdeco-button--primary",
                "button[type='submit']",
                "button:has-text('Post')"
            ]
            submit_button = None

            for selector in selectors:
                buttons = page.locator(selector)
                count = await buttons.count()

                for i in range(count):

                    btn = buttons.nth(i)

                    if await btn.is_visible() and await btn.is_enabled():

                        submit_button = btn
                        break

                if submit_button:
                    break


            if submit_button:
                await submit_button.click()

            else:

                logger.error("Submit button not found")


            await page.wait_for_timeout(3000)


        except Exception as e:

            logger.error(f"Error commenting: {e}")

        finally:

            await page.close()


    async def get_feed(self, usernames: list[str]):

        await self.start()
        posts = []

        page = await self.context.new_page()

        for username in usernames:

            profile_url = f"https://www.linkedin.com/in/{username}/recent-activity/all/"

            try:

                await page.goto(profile_url)

                await page.wait_for_timeout(5000)

                post_elements = await page.query_selector_all(
                    "div.feed-shared-update-v2"
                )

                for post in post_elements[:5]:

                    try:

                        # TEXT
                        text_el = await post.query_selector(
                            "span.break-words"
                        )

                        text = await text_el.inner_text() if text_el else ""


                        # URL
                        urn = await post.get_attribute("data-urn")

                        post_url = None

                        if urn and "activity:" in urn:

                            post_url = f"https://www.linkedin.com/feed/update/{urn}/"


                        # NAME
                        name_el = await post.query_selector(
                            "span.update-components-actor__name"
                        )

                        name = await name_el.inner_text() if name_el else username


                        # HEADLINE
                        headline_el = await post.query_selector(
                            "span.update-components-actor__description"
                        )

                        headline = await headline_el.inner_text() if headline_el else ""


                        # IMAGE
                        img_el = await post.query_selector(
                            "img.update-components-actor__avatar-image"
                        )

                        profile_image = await img_el.get_attribute("src") if img_el else ""


                        # TIME
                        time_el = await post.query_selector(
                            "span.update-components-actor__sub-description"
                        )

                        timestamp = await time_el.inner_text() if time_el else ""


                        posts.append({

                            "username": username,

                            "name": name,

                            "headline": headline,

                            "profile_image": profile_image,

                            "timestamp": timestamp,

                            "text": text,

                            "url": post_url

                        })

                    except Exception as e:

                        logger.error(f"Error extracting post: {e}")

            except Exception as e:

                logger.error(f"Error loading profile {username}: {e}")


        await page.close()
        return posts
