import asyncio
from playwright.async_api import async_playwright
from ghost_typer import GhostTyper
from smart_selector import SmartSelector
from main import login_and_wait
from data_manager import DataManager

# Config
TARGET_URL = "https://the-internet.herokuapp.com/login"

async def simulate_human(page, selector_engine):
    print("👨‍💻 Human Simulation: Waiting 30s before helping...")
    await asyncio.sleep(30)
    print("👨‍💻 Human Simulation: Clicking Login now!")
    submit_btn = await selector_engine.find_button("submit")
    if submit_btn:
        await submit_btn.click()
    else:
        print("👨‍💻 Human Simulation: Could not find button!")

async def test_drive():
    print(f"🚗 Starting Phase 2+3 Test Drive (Vault + Chrome) on {TARGET_URL}")
    
    # 1. Setup Data & Verify Vault
    vault = DataManager()
    
    # Save to Vault (Simulating 'Input' phase)
    print("💾 Saving credentials to Offline Vault...")
    vault.save_field("login_user", "tomsmith")
    vault.save_field("login_pass", "SuperSecretPassword!")
    
    # Load from Vault (Simulating 'Resume' or 'Browser' phase)
    print("📂 Loading credentials from Offline Vault...")
    user = vault.get_field("login_user")
    password = vault.get_field("login_pass")
    
    if user == "tomsmith" and password == "SuperSecretPassword!":
        print("✅ Vault Integrity Check Passed.")
    else:
        print("❌ Vault Integrity Check Failed!")
        return

    credentials = {
        "user": user,
        "pass": password
    }

    # 2. Init Modules
    global ghost # Hack mainly for single file simplicity, usually passed
    ghost = GhostTyper()

    async with async_playwright() as p:
        # Launch Headful
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        selector_engine = SmartSelector(page)

        # Start Human Simulation Task
        human_task = asyncio.create_task(simulate_human(page, selector_engine))

        # 3. Run Login & Wait
        success = await login_and_wait(page, TARGET_URL, credentials, selector_engine)
        
        # Ensure human task is done (it should be)
        await human_task
        
        if success:
            print("🚀 We are in! Proceeding to next phase...")
            # Example: finding dashboard element
            # await page.get_by_text("Welcome to the Secure Area").click()
        else:
            print("🛑 Login failed or timed out.")

        print("📸 Taking screenshot: phase2_proof.png")
        await page.screenshot(path="phase2_proof.png")
        
        print("\n🏁 Test Drive Complete. Closing in 5 seconds...")
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_drive())
