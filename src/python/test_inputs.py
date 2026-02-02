import asyncio
import os
from playwright.async_api import async_playwright
from ghost_typer import GhostTyper

async def test_ghost_inputs():
    print("👻 Starting Ghost Input Test...")
    
    # 1. Setup
    ghost = GhostTyper()
    test_file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../assets/test_form.html'))
    url = f"file://{test_file_path}"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False) 
        page = await browser.new_page()
        await page.goto(url)
        
        print(f"   📍 Loaded: {url}")
        
        # 2. Test Dropdown
        print("   🔽 Testing Dropdown...")
        await ghost.select_option(page, "#my-dropdown", "opt2")
        val = await page.input_value("#my-dropdown")
        if val == "opt2":
            print("      ✅ Dropdown Selected 'Option 2'")
        else:
            print(f"      ❌ Dropdown Failed. Got {val}")

        # 3. Test Checkbox
        print("   ☑️ Testing Checkbox...")
        await ghost.toggle_checkbox(page, "#my-checkbox", True)
        if await page.is_checked("#my-checkbox"):
             print("      ✅ Checkbox Checked")
        else:
             print("      ❌ Checkbox Failed")

        # 4. Test Radio
        print("   🔘 Testing Radio...")
        await ghost.select_radio(page, "input[value='female']")
        if await page.is_checked("input[value='female']"):
             print("      ✅ Radio 'Female' Selected")
        else:
             print("      ❌ Radio Failed")

        # 5. Test Typing (Regression Check)
        print("   ⌨️ Testing Typing...")
        await ghost.type_human_like(page, "#my-text", "Hello Ghost!")
        val_text = await page.input_value("#my-text")
        if val_text == "Hello Ghost!":
             print("      ✅ Typing Success")
        
        print("🎉 Test Complete. Closing in 3s...")
        await asyncio.sleep(3)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_ghost_inputs())
