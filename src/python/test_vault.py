from data_manager import DataManager

def test_vault():
    print("--- 🏦 Testing Offline Vault ---")
    vault = DataManager(filepath="test_vault.json")
    
    # 1. Check for existing data
    key = "user_name"
    saved_name = vault.get_field(key)
    
    if saved_name:
        print(f"🎉 FOUND SAVED DATA: Name = '{saved_name}'")
        print("✅ Resilience Test Passed! The app remembered the user.")
        
        # Cleanup for next test run if needed, or keep it to show persistence
        # vault.clear_vault() 
    else:
        print("🤷 No data found. This must remain the First Run.")
        print("📝 Simulating User Input...")
        name_input = "Amit" # Simulating input("Enter Name: ")
        
        print(f"💾 Saving '{name_input}' to Vault...")
        vault.save_field(key, name_input)
        
        print("⚠️ NOW: Run this script AGAIN to test persistence.")

if __name__ == "__main__":
    test_vault()
