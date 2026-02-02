import asyncio
from playwright.async_api import async_playwright

async def debug():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        url = "https://consumer.pmsuryaghar.gov.in/consumer/#/login"
        print(f"Driving to {url}")
        await page.goto(url)
        
        print("Waiting for input...")
        try:
            await page.wait_for_selector("input", state="visible", timeout=20000)
            print("Input visible.")
        except:
            print("Timeout waiting for input.")
            await browser.close()
            return

        # Snapshot DOM
        print("\n--- LABEL DIAGNOSTICS ---")
        labels = await page.locator("label").all()
        print(f"Found {len(labels)} label tags.")
        for l in labels:
            txt = await l.inner_text()
            print(f"Label Text: '{txt}' | For: {await l.get_attribute('for')}")

        print("\n--- INPUT DIAGNOSTICS ---")
        inputs = await page.locator("input").all()
        print(f"Found {len(inputs)} input tags.")
        for i in inputs:
            ph = await i.get_attribute("placeholder")
            vis = await i.is_visible()
            print(f"Input Visible: {vis} | Placeholder: '{ph}'")
            # Dump context
            try:
                # bounding box
                box = await i.bounding_box()
                print(f"   Box: {box}")
                # check previous sibling or parent
                parent = i.locator("..")
                html_content = await parent.inner_html()
                print(f"   Parent HTML: {html_content[:300]}...")
            except Exception as e:
                print(f"   Context Error: {e}")
            
        print("\n--- TEST SELECTOR ---")
        # Test my logic manually
        xpath = "//label[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'mobile')]"
        count = await page.locator(xpath).count()
        print(f"XPath 'mobile' count: {count}")
        
        try:
            ph_match = page.get_by_placeholder("mobile", exact=False)
            print(f"Placeholder 'mobile' count: {await ph_match.count()}")
        except Exception as e:
            print(f"Placeholder error: {e}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(debug())
