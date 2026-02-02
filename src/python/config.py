# The "Address Book" for the Government
import os

REAL_SCHEMES = {
    "test_demo": {
        "name": "Test Simulation",
        "url": "https://the-internet.herokuapp.com/login",
        "map": [{"text": "Logout", "wait_for_nav": True}],
        "creds": {
            "user": "tomsmith",
            "pass": "SuperSecretPassword!"
        }
    },
    "test_local": {
        "name": "Local Input Test",
        "url": f"file://{os.path.abspath(os.path.join(os.path.dirname(__file__), '../assets/test_form.html'))}",
        "map": [],
        "creds": None,
        "form_clues": [
            {"label": "Mobile Number", "value_key": "mobile", "section": "personal_details"},
            {"label": "Consumer Number", "value_key": "consumer_id", "section": "scheme_details"}
        ]
    },
    "pm_kisan": {
        "name": "PM Kisan Samman Nidhi",
        "url": "https://pmkisan.gov.in/", # Real URL
        "map": [
            {"text": "New Farmer Registration", "wait_for_nav": True}
        ],
        "creds": None, # No login needed or manual only
        "form_clues": [
            {"label": "Aadhaar", "value_key": "aadhaar", "section": "personal_details"},
            {"label": "Mobile", "value_key": "mobile", "section": "personal_details"}
        ]
    },
    "surya_ghar": {
        "name": "PM Surya Ghar",
        "url": "https://consumer.pmsuryaghar.gov.in/consumer/#/login",
        "map": [], # This portal usually goes straight to login
        "creds": None,
        "form_clues": [
            # Uses a specific input that accepts numbers (often has max length 10)
            {"label": "Mobile Number", "value_key": "mobile", "section": "personal_details", 
             "selector": "input[role='spinbutton']"} 
        ]
    }
}
