import asyncio

async def navigate_to_scheme(page, scheme_map):
    """
    Walks through the menu items defined in 'scheme_map'.
    
    scheme_map example:
    [
        {"text": "Schemes", "role": "button"}, 
        {"text": "Agriculture", "wait_for_nav": False},
        {"text": "Apply Now", "wait_for_nav": True}
    ]
    """
    print(f"🗺️ Starting Navigation Sequence...")

    for step_index, step in enumerate(scheme_map):
        label = step["text"]
        print(f"   📍 Step {step_index + 1}: Looking for '{label}'...")

        try:
            # 1. FIND IT
            # We use 'get_by_text' because IDs change, but Menu Names rarely do.
            # exact=False allows partial matches (e.g. "Apply" matches "Apply Here")
            element = page.get_by_text(label, exact=False).first
            
            # SCROLL & HUNT STRATEGY
            if not await element.is_visible():
                print(f"      👀 Element '{label}' not reachable. Scrolling...")
                await page.mouse.wheel(0, 2000) # Scroll down aggressively
                await asyncio.sleep(2) # Wait for potential lazy load
                # Try to scroll specifically to it
                try:
                    await element.scroll_into_view_if_needed()
                except:
                    pass

            # Optional: Check if visible before clicking
            if not await element.is_visible():
                print(f"      ⚠️ Element '{label}' hidden. Trying to force click...")

            # 2. CLICK IT
            await element.click()
            
            # 3. WAIT (The Pulse)
            # Government sites are slow. We wait for the click to 'settle'.
            if step.get("wait_for_nav"):
                print("      ⏳ Waiting for page load...")
                try:
                    await page.wait_for_load_state("domcontentloaded", timeout=10000) # relaxed from networkidle
                except Exception:
                    print("      ⚠️ Wait for load timed out, proceeding anyway...")
            else:
                # Just a small human pause for menus to expand
                await page.wait_for_timeout(1000) 

        except Exception as e:
            print(f"❌ Navigation Failed at step '{label}': {e}")
            return False

    print("🏁 Destination Reached!")
    return True
