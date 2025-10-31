import requests
import json
from requests.exceptions import HTTPError, JSONDecodeError

Model_id = "nlpconnect/vit-gpt2-image-captioning"
API_URL = f"https://api-inference.huggingface.co/models/{Model_id}"
# Note: It's best practice to load API keys from environment variables, not hardcode them.
HF_API_KEY = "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"
headers = {"Authorization": f"Bearer {HF_API_KEY}"}

def csi():
    imagesource = "zara.jpg"
    
    # 1. Load Image
    try:
        with open(imagesource, "rb") as f:
            imagebytes = f.read()
    except FileNotFoundError:
        print(f"🚨 Error: Image file '{imagesource}' not found.")
        return
    except Exception as e:
        print(f"🚨 Could not load image: {e}")
        return
    
    # 2. Post Request
    try:
        response = requests.post(API_URL, headers=headers, data=imagebytes)
        if response.status_code!=200:
            print(response.status_code)
    except Exception as e:
        print(f"🚨 Network or request error occurred: {e}")
        return

    # 3. Check for HTTP Errors (4xx or 5xx)
    # This is the most important addition to prevent the JSONDecodeError
    try:
        response.raise_for_status()
    except HTTPError as http_err:
        print(f"🚨 HTTP Error occurred: {http_err}")
        print(f"Status Code: {response.status_code}")
        # Print the raw text of the error response for debugging (e.g., rate limit, invalid key)
        print(f"Response Text (Error Detail): {response.text}")
        return
    try:
        result = response.json()
    except JSONDecodeError as json_err:
        print(f"🚨 Failed to decode JSON response: {json_err}")
        print(f"Raw Response Text (Was it empty or not JSON?): {response.text}")
        return
    
    # 5. Handle Model-Specific Errors (Hugging Face API often uses a dict with an 'error' key)
    if isinstance(result, dict) and "error" in result:
        print(f"🚨 API Error reported: {result.get('error')}")
        # If the error is "Model {ID} is currently loading", wait and try again
        if "is currently loading" in result.get('error', ''):
             print("💡 The model is loading. Please wait 10-20 seconds and try again.")
        return

    # 6. Success
    if isinstance(result, list) and result:
        caption = result[0].get("generated_text", "no captions found")
        print("image:", imagesource)
        print("captions:", caption)
    else:
        print("🚨 Unexpected response format received.")
        print("Full response:", result)

def main():
    csi()

if __name__ == "__main__":
    main()
