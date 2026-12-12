
import os
from dotenv import load_dotenv
from google import genai
import google.genai

# Load the project's .env file
load_dotenv(override=True)

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

print("Checking configuration...")
print("API key loaded:", bool(api_key))
print("Model selected:", model)
print("Gemini SDK version:", google.genai.__version__)

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

if not model:
    raise ValueError("GEMINI_MODEL is missing from .env")

print("\nSending a simple request to Gemini...")

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model=model,
        contents="Reply with only one word: SUCCESS"
    )

    print("\nAPI TEST SUCCESSFUL!")
    print("Gemini response:", response.text)

except Exception as error:
    print("\nAPI TEST FAILED!")
    print("Error type:", type(error).__name__)
    print("Error details:", str(error))

finally:
    client.close()
