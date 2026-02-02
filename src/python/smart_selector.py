from playwright.async_api import Page, Locator
from typing import Union, Optional

class SmartSelector:
    """
    Locates input fields resiliently by searching for semantic labels and finding associated inputs.
    """

    def __init__(self, page: Page):
        self.page = page
        self.dictionary = {
            "name": ["Name", "Full Name", "Applicant Name", "Naam", "Pita ka Naam", "First Name", "User Name", "Username"],
            "dob": ["Date of Birth", "DOB", "Janm Tithi"],
            "mobile": ["Mobile Number", "Phone", "Mobile No", "Mobile"],
            "aadhaar": ["Aadhaar Number", "UID", "Aadhaar No"],
            "email": ["Email", "Email Address", "Email ID", "E-mail"],
            "address": ["Current Address", "Address", "Permanent Address"],
            "password": ["Password", "Passcode"],
            "submit": ["Login", "Submit", "Enter", "Next", "Proceed"]
        }

    async def find_field(self, key: str) -> Optional[Locator]:
        """
        Finds an input field based on a semantic key.
        """
        labels = self.dictionary.get(key, [])
        if not labels:
            print(f"SmartSelector: No synonyms defined for key '{key}'")
            return None

        for label_text in labels:
            # excessive generic strategy:
            # 1. exact match label
            # 2. contains text label
            
            # XPath to find label with text
            xpath = f"//label[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{label_text.lower()}')]"
            
            # Get all matching labels
            label_locators = self.page.locator(xpath)
            count = await label_locators.count()

            for i in range(count):
                label = label_locators.nth(i)
                
                # Strategy 1: 'for' attribute
                for_attr = await label.get_attribute("for")
                if for_attr:
                    input_loc = self.page.locator(f"#{for_attr}")
                    if await input_loc.count() > 0:
                        print(f"SmartSelector: Found via 'for' attribute for '{label_text}'")
                        return input_loc

                # Strategy 2: Nested input
                nested_input = label.locator("input, select, textarea").first
                if await nested_input.count() > 0:
                     print(f"SmartSelector: Found nested input for '{label_text}'")
                     return nested_input

                # Strategy 3: Nearby Input (XPath axes)
                # "following::input" finds the next input in the DOM after the label closure
                # We limit it to ensure it's "near".
                # A safer bet is finding the input in the same container.
                # Let's try "following-sibling" or "input inside following-sibling"
                
                # Simple heuristic: The first input following the label
                # This could be risky if the layout is complex, but covers standard forms.
                # We construct an XPath relative to this specific label node.
                # However, Playwright Locators are cleaner to chain.
                
                # Let's try to get the ID of the element to resolve the exact node for XPath
                # Or just use the element handle for proximity search?
                # For robust implementation in Python/Playwright, we can iterate candidates.
                
                # Check next sibling
                # XPath: ./following::input[1]
                nearby = label.locator("xpath=following::input[1]")
                if await nearby.count() > 0:
                     # Verify it's not too far? (e.g. check pixel distance)
                     # For now, we trust the DOM order in forms.
                     print(f"SmartSelector: Found nearby input for '{label_text}'")
                     return nearby

        print(f"SmartSelector: Could not locate field for '{key}'")
        return None

    async def find_button(self, key: str) -> Optional[Locator]:
        """
        Finds a button based on semantic text.
        """
        labels = self.dictionary.get(key, [])
        if not labels:
             return None
        
        for text in labels:
            # Look for button or input[type='submit'] with specific text
            # Case insensitive contains. Use . instead of text() to handle nested tags (like <i>Login</i>)
            xpath = f"//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{text.lower()}')] | //input[@type='submit' and contains(translate(@value, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{text.lower()}')]"
            
            btn = self.page.locator(xpath).first
            if await btn.count() > 0:
                print(f"SmartSelector: Found button for '{text}'")
                return btn
            
            # Also check generic divs or spans with role='button' if needed, but start simple.
            
        return None

    async def find_resilient_field(self, page: Page, clues: dict) -> Optional[Locator]:
        """
        Hunts for a field using a bag of clues (labels, placeholders, IDs).
        """
        labels = clues.get("labels", [])
        custom_selector = clues.get("selector") # Specific CSS or XPath override
        
        print(f"   [Selector] Hunting for: {labels} (Custom: {custom_selector})")

        # 0. Try Specific Selector (Highest Priority)
        if custom_selector:
             try:
                 if await page.locator(custom_selector).count() > 0:
                     print(f"   [Selector] Found by custom selector: {custom_selector}")
                     return page.locator(custom_selector).first
             except Exception as e:
                 print(f"   [Selector] Custom selector failed: {e}")

        # 1. Try finding by Label Text
        for label_text in labels:
            # XPath to find label with text (Case Insensitive)
            xpath = f"//label[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{label_text.lower()}')]"
            try:
                if await page.locator(xpath).count() > 0:
                     print(f"   [Selector] Found label candidate: {label_text}")
                     first_label = page.locator(xpath).first
                     
                     # Check 'for' attribute
                     for_attr = await first_label.get_attribute("for")
                     if for_attr:
                         print(f"   [Selector] Linked via 'for': {for_attr}")
                         return page.locator(f"#{for_attr}")
                     
                     # Check nearby (Following Input)
                     # We look for the first input after the label
                     nearby = first_label.locator("xpath=following::input[1]")
                     if await nearby.count() > 0:
                         print("   [Selector] Found input via 'following::input'")
                         return nearby
            except Exception as e:
                print(f"   [Selector] Error checking label '{label_text}': {e}")

        # 2. Try finding by Placeholder (Playwright Helper)
        for label_text in labels:
            try:
                by_place = page.get_by_placeholder(label_text, exact=False)
                if await by_place.count() > 0:
                    print(f"   [Selector] Found by placeholder: {label_text}")
                    return by_place
            except:
                pass

        # 3. Try finding by Placeholder (CSS Escape Hatch)
        # Sometimes get_by_placeholder is strict. Let's try explicit CSS contains.
        for label_text in labels:
            try:
                # input[placeholder*='Mobile' i] (Case insensitive CSS4 - if supported, or just verify)
                # Playwright CSS selector engine supports text-matching 
                css_sel = f"input[placeholder*='{label_text}' i]"
                if await page.locator(css_sel).count() > 0:
                    print(f"   [Selector] Found by CSS placeholder: {css_sel}")
                    return page.locator(css_sel).first
            except:
                pass
                
        print("   [Selector] ❌ Could not find field.")
        return None
