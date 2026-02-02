import random
import asyncio
from playwright.async_api import Page, Locator
from typing import Union

class GhostTyper:
    """
    Simulates human-like typing with variable jitter and event simulation using Playwright.
    """

    def __init__(self, min_latency: int = 50, max_latency: int = 150):
        self.min_latency = min_latency
        self.max_latency = max_latency

    def _get_random_delay(self) -> float:
        """Returns a random delay in seconds."""
        # Convert ms to seconds for asyncio.sleep
        return random.randint(self.min_latency, self.max_latency) / 1000.0

    async def type_human_like(self, page: Page, selector: Union[str, Locator], text: str):
        """
        Types text into a selector with human-like jitter.
        
        Args:
            page: Playwright Page object.
            selector: CSS selector string or Playwright Locator.
            text: The text to type.
        """
        if isinstance(selector, str):
            locator = page.locator(selector).first
        else:
            locator = selector

        # Ensure element is visible and focused
        await locator.click()
        await locator.focus()

        # Playwright's type command naturally sends keydown, keypress, keyup
        # We add 'delay' param to simulate typing speed, but for "Ghost" level variability
        # we might want to type character by character manually if we need extreme control.
        # However, Playwright's `type` with a delay is usually sufficient. 
        # But to meet the "Variable Latency" requirement strictly:

        for char in text:
            # Playwright's `press` sends down/up for the key
            await locator.press(char)
            await asyncio.sleep(self._get_random_delay())
        
        return True

    async def select_option(self, page: Page, selector: Union[str, Locator], value: str):
        """
        Selects an option from a dropdown with fallback for custom non-select dropdowns.
        """
        if isinstance(selector, str):
            locator = page.locator(selector).first
        else:
            locator = selector
            
        await locator.scroll_into_view_if_needed()
        await asyncio.sleep(self._get_random_delay())

        # Strategy 1: Standard <select> element
        try:
            # Check if it's a real select tag
            tag_name = await locator.evaluate("el => el.tagName")
            if tag_name == "SELECT":
                await locator.select_option(label=value) # Try by label first
                return True
        except:
            pass # Move to fallback

        # Strategy 2: Custom Dropdown (Div/Span) -> Click then find text
        # Click to open
        await locator.click() 
        await asyncio.sleep(0.5) # Wait for animation
        
        # Look for the option text globally or near the dropdown
        # Typically dropdown options are in a list item <li> or div
        try:
            # Try to find specific text that is visible
            option_locator = page.get_by_text(value, exact=True)
            if await option_locator.count() > 0 and await option_locator.first.is_visible():
                await option_locator.first.click()
                return True
            
            # Fuzzy match fallback
            option_locator = page.get_by_text(value, exact=False)
            if await option_locator.count() > 0 and await option_locator.first.is_visible():
                await option_locator.first.click()
                return True

        except Exception as e:
            print(f"GhostTyper Dropdown Error: {e}")
            pass
            
        return False

    async def toggle_checkbox(self, page: Page, selector: Union[str, Locator], state: bool = True):
        """
        Checks or unchecks a checkbox.
        state=True -> Check it. state=False -> Uncheck it.
        """
        if isinstance(selector, str):
            locator = page.locator(selector).first
        else:
            locator = selector
            
        await locator.scroll_into_view_if_needed()
        is_checked = await locator.is_checked()
        
        if is_checked != state:
            await asyncio.sleep(self._get_random_delay())
            await locator.click()
            
        return True
    
    async def select_radio(self, page: Page, selector: Union[str, Locator]):
        """
        Clicks a specific radio button.
        Selector should target the specific radio input or label to click.
        """
        if isinstance(selector, str):
            locator = page.locator(selector).first
        else:
            locator = selector
            
        await locator.scroll_into_view_if_needed()
        await asyncio.sleep(self._get_random_delay())
        await locator.click()
        return True
