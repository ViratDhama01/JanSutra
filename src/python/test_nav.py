import asyncio
from playwright.async_api import async_playwright
from navigator import navigate_to_scheme

async def test_navigation():
    async with async_playwright() as p:
        # Launch Headful
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        # 1. Start at the Homepage (The Dashboard)
        print("🚕 Go to https://the-internet.herokuapp.com/")
        await page.goto("https://the-internet.herokuapp.com/")
        
        # 2. Define the Path
        # We want to click "Form Authentication"
        test_map = [
            {"text": "Form Authentication", "wait_for_nav": True}
        ]
        
        # 3. Run The Chauffeur
        print("🚕 Starting Navigation Test...")
        success = await navigate_to_scheme(page, test_map)
        
        if success:
            # Verify we are on the right page
            if "login" in page.url:
                print("✅ TEST PASSED: Successfully navigated to Login Page.")
            else:
                print(f"⚠️ Navigated, but URL looks wrong: {page.url}")
        else:
            print("💀 TEST FAILED.")
            
        print("Closing in 3 seconds...")
        await asyncio.sleep(3)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_navigation())
