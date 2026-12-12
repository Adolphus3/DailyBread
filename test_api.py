
import os
import requests
from dotenv import load_dotenv

load_dotenv(".env", override=True)

app_key = os.getenv("YVP_APP_KEY")
headers = {
    "X-YVP-App-Key": app_key
}
url = "https://api.youversion.com/v1/bibles/3034/passages/JHN.3.16"
response = requests.get(url, headers=headers, timeout=15)

print("Status Code:", response.status_code)
if response.status_code == 200:
    data = response.json()
    print(data)
if app_key:
    print("App Key loaded successfully!")
else:
    print("App Key missing! Check your .env file.")
