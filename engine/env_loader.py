from dotenv import load_dotenv
import os

def load_env():
    """Load environment variables from .env file"""
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    load_dotenv(env_path)
    
    # Check for required environment variables
    required_vars = {
        'PICOVOICE_ACCESS_KEY': 'Get your key at https://console.picovoice.ai/',
        'GEMINI_API_KEY': 'Get your key at https://makersuite.google.com/app/apikey'
    }
    
    missing = []
    for var, instructions in required_vars.items():
        if not os.getenv(var):
            missing.append(f"{var} - {instructions}")
    
    if missing:
        print("\nMissing required environment variables:")
        for msg in missing:
            print(f"- {msg}")
        print("\nPlease set these in your .env file")
        return False
        
    return True