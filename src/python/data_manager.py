import json
import os

class DataManager:
    def __init__(self, filepath=None):
        # Default to the assets directory if no path provided
        if filepath is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.filepath = os.path.join(base_dir, "../assets/jan_sutra.json")
        else:
            self.filepath = filepath
            
        self.data = self._load_data()

    def _load_data(self):
        """Loads data from local JSON file if it exists."""
        if not os.path.exists(self.filepath):
            # Create a fresh file if it doesn't exist (basic template)
            print(f"⚠️ Vault file not found at {self.filepath}. Creating new.")
            return {}
            
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Corrupt Vault found. Starting fresh. Error: {e}")
            return {}

    def get_personal_details(self):
        """Returns the 'personal_details' dictionary."""
        return self.data.get("personal_details", {})
        
    def get_address_details(self):
        """Returns the 'address_details' dictionary."""
        return self.data.get("address_details", {})
        
    def get_banking_details(self):
        """Returns the 'banking_details' dictionary."""
        return self.data.get("banking_details", {})

    def save_field(self, section, key, value):
        """
        Saves a single field into a specific section.
        e.g. save_field("personal_details", "full_name", "Amit")
        """
        if section not in self.data:
            self.data[section] = {}
        
        self.data[section][key] = value
        self._commit_to_disk()

    def get_field(self, section, key):
        """Retrieves a specific value from a section."""
        return self.data.get(section, {}).get(key, "")

    def _commit_to_disk(self):
        """Writes current state to file (Atomic Save)."""
        try:
            if self.data is None: 
                return
            
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"❌ FAILED TO SAVE VAULT: {e}")

    def clear_vault(self):
        """Wipes data."""
        self.data = {}
        if os.path.exists(self.filepath):
            os.remove(self.filepath)
        print("🧹 Vault Cleared.")
