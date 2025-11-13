import google.generativeai as genai

# Configure Gemini API
genai.configure(api_key="AIzaSyDbIYVdfaNLa8Rbzdo-Bb_rp4pkTov-tV4")

model = genai.GenerativeModel("gemini-1.5-flash")

def ask_gemini(prompt: str) -> str:
    """Send a query to Gemini and return the response."""
    response = model.generate_content(prompt)
    return response.text
