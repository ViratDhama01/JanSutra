import asyncio
from playwright.async_api import async_playwright

# Import your modules
from data_manager import DataManager
from navigator import navigate_to_scheme
from ghost_typer import GhostTyper
from smart_selector import SmartSelector


async def kill_popups(page, logger=print):
    """
    Hunts for generic 'Close' buttons found on Gov portals.
    """
    logger("   🔫 Hunting for popups...")
    # Common selectors for government modal close buttons
    popup_selectors = [
        "button.close",           # Bootstrap standard
        ".modal-close",           # Common custom class
        "img[alt='close']",       # Image based close
        "img[src*='close']", 
        "#btnclose",              # PM Kisan specific often uses IDs like this
        "button[title='Close']"
    ]
    
    for selector in popup_selectors:
        try:
            # We wait just 1 second to see if it exists
            if await page.locator(selector).count() > 0:
                await page.locator(selector).first.click()
                logger(f"      💥 Popup killed: {selector}")
                await asyncio.sleep(1) # Wait for animation to clear
        except:
            pass # If not found, ignore
            
    # HARD KILL: Press Escape to close any lingering modals
    await page.keyboard.press("Escape")
    logger("      ⌨️ Sent ESC key to clear overlays.")

async def simulate_human(page, selector, logger=print):
    """
    Helper to automate the manual 'Login' click behavior if needed (mostly for test).
    """
    # Only simulate if on test site? Or generic pause helper.
    logger("👨‍💻 Human Simulation: Waiting 15s for 'Pause'...")
    await asyncio.sleep(15)
    # Check if there is even a submit button to click
    if await selector.find_button("submit"):
        logger("👨‍💻 Human Simulation: Clicking Login manually (simulated)...")
        btn = await selector.find_button("submit")
        if btn: 
            await btn.click()
    else:
        logger("👨‍💻 Human Simulation: No submit button found (might be navigation only).")

async def jan_sutra_main(scheme_config, logger=print):
    """
    scheme_config: A dictionary containing 'url', 'map', and 'creds'.
    logger_func: A function to send logs back to the UI.
    """
    scheme_name = scheme_config.get('name', 'Unknown Scheme')
    target_url = scheme_config['url']
    scheme_map = scheme_config['map']
    
    logger(f"🐂 Initializing JanSutra for: {scheme_name}")
    
    # 1. INITIALIZE (The Memory & Tools)
    vault = DataManager()
    ghost = GhostTyper()
    # selector passed later
    
    async with async_playwright() as p:
        # Launch Headful (So you can see the magic)
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # INSTANTIATE SELECTOR WITH PAGE
        selector = SmartSelector(page)

        # 2. THE GATEKEEPER / ENTRY
        logger(" \n🔒 PHASE 1: ENTRY / GATEKEEPER")
        logger(f"   Driving to {target_url}...")
        try:
            # INCREASED TIMEOUT to 60s and using domcontentloaded
            await page.goto(target_url, timeout=60000, wait_until="domcontentloaded")
        except Exception as e:
            logger(f"   ❌ Exploration Failed: {e}")
            return # Abort if we can't even reach the site
        
        # Determine if we need to Login
        creds = scheme_config.get('creds')
        if creds:
             logger("   🔐 Login Required. Auto-Filling Credentials...")
             
             # Start Human Helper (only helpful if we actually pause)
             asyncio.create_task(simulate_human(page, selector, logger))

             user_field = await selector.find_field("name") or page.locator("#username")
             pass_field = await selector.find_field("password") or page.locator("#password")

             if user_field and await user_field.count() > 0:
                 await ghost.type_human_like(page, user_field, creds['user'])
             if pass_field and await pass_field.count() > 0:
                 await ghost.type_human_like(page, pass_field, creds['pass'])
             
             # Pause for "Human Handshake"
             logger("   ✋ PAUSING. Please verify/solve Captcha and click Login.")
             try:
                 # Waiting for any URL change or success indicator? 
                 # For generic, maybe we assume success if URL changes or 60s passed
                 # For Test Demo we rely on url change to /secure
                 if "herokuapp" in target_url:
                     await page.wait_for_url("**/secure", timeout=60000) 
                     logger("   ✅ Access Granted.")
                 else:
                     # For real sites, we might just wait for manual interaction
                     await asyncio.sleep(15) # Give user time
                     logger("   ✅ Proceeding (Assuming Login Success or Skipped)...")
             except:
                 logger("   ⚠️ Login Wait Timed Out or Skipped.")
        else:
             logger("   🔓 No Auto-Login configured for this scheme. Proceeding directly.")


        # 3. THE NAVIGATOR (The Chauffeur)
        if scheme_map:
            logger(" \n🗺️ PHASE 2: NAVIGATOR")
            logger("   Walking the Scheme Map...")
            try:
                # We kill popups before navigation starts
                await kill_popups(page, logger)
                
                arrived = await navigate_to_scheme(page, scheme_map)
                
                if arrived:
                    logger("   ✅ Arrived at Target Page.")
                else:
                    logger("   ❌ Navigation Failed. Aborting.")
                    return # STOP THE SCRIPT HERE
            except Exception as e:
                logger(f"   ❌ Navigator Crash: {e}")
                return
        else:
             logger("   🗺️ No Navigation Map defined. We are at destination.")

        # 4. THE GHOST ENGINE (Form Filling)
        logger(" \n👻 PHASE 3: GHOST ENGINE")
        
        # 1. Get Clues from Config
        clues = scheme_config.get("form_clues", [])
        
        if not clues:
            logger("   ⚠️ No specific field clues found in config. Attempting generic 'Name' search...")
            clues = [{"label": "Name", "value_key": "full_name"}]
        
        # WAITING FOR SPA TO RENDER
        logger("   ⏳ Waiting for form fields to render...")
        try:
            # Wait for at least one input to appear (up to 15s)
            await page.wait_for_selector("input", timeout=15000)
            logger("   👀 Form detected.")
        except:
             logger("   ⚠️ Timeout waiting for inputs. Trying anyway...")

        # 2. Iterate and Fill
        for item in clues:
            label_text = item['label']
            vault_key = item['value_key']
            
            # Retrieve data from Vault
            section = item.get('section', 'personal_details')
            value_to_fill = vault.get_field(section, vault_key)
            
            if not value_to_fill:
                 # Fallback/Default
                 value_to_fill = "9876543210"

            logger(f"   👻 Hunting for field: '{label_text}'...")
            
            # Create the Smart Selector Packet
            field_clues = {
                "labels": [label_text], 
                "placeholder": label_text
            }
            
            # RETRY LOGIC (3 Attempts)
            filled = False
            for attempt in range(3):
                try:
                    target = await selector.find_resilient_field(page, field_clues)
                    if target:
                        await ghost.type_human_like(page, target, value_to_fill)
                        logger(f"   ✅ Filled {label_text}")
                        filled = True
                        break
                    else:
                        await asyncio.sleep(2) # Wait and retry
                except Exception as e:
                    logger(f"   ⚠️ Error hunting {label_text}: {e}")
                    
            if not filled:
                logger(f"   ⚠️ LOW CONFIDENCE: Could not find '{label_text}'.")
                logger("   ✋ PAUSING for 5s to allow Manual Intervention...")
                await asyncio.sleep(5)
                logger("   ▶️ Resuming...")

        logger(" \n🎉 MISSION COMPLETE: The Bull is Waiting.")
        logger("   🛑 Keeping Browser Open. You can take over now.")
        
        # Infinite wait so the window stays open for the user
        while True:
            await asyncio.sleep(1)

if __name__ == "__main__":
    # Test Mode 
    from config import REAL_SCHEMES
    # Default to the simulation demo
    asyncio.run(jan_sutra_main(REAL_SCHEMES["test_demo"]))
