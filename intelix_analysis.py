import requests
import os
import base64
import json

from dotenv import load_dotenv
from pathlib import Path


load_dotenv()

INTELIX_CLIENT_ID = os.getenv("INTELIX_CLIENT_ID")
INTELIX_CLIENT_SECRET = os.getenv("INTELIX_CLIENT_SECRET")
INTELIX_AUTH_TOKEN = os.getenv("INTELIX_AUTH_TOKEN")


def get_access_token():
    print("Getting access token...")
    url = "https://api.labs.sophos.com/oauth2/token"

    credentials = f"{INTELIX_CLIENT_ID}:{INTELIX_CLIENT_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    data = {
        "grant_type": "client_credentials"
    }

    response = requests.post(url, headers=headers, data=data)

    # Hide the access token to print it to stdout
    response_safe = response.json()
    response_safe["access_token"] = "**********"

    print(response_safe)

    if response.status_code != 200:
        raise Exception(f"Auth failed: {response.text}")

    print("Access token received.")
    return response.json()["access_token"]


def analyize_file(file_path: Path, token):
    print(f"Analyzing file: {file_path.name}...")

    url = "https://de.api.labs.sophos.com/analysis/file/static/v1/"
    headers = {"Authorization": token}
    files = {"file": open(file_path, "rb")}
    response = requests.post(url, headers=headers, files=files)

    print(response.text)
    print(f"File analyzed: {file_path.name}")
    return response.json()

if __name__ == "__main__":
    access_token = get_access_token()

    file_paths = Path("files").glob("*")
    for path in file_paths:
        file_response = analyize_file(path, access_token)

        with open(f"./reports/{path.stem}_report.txt", "w") as report_file:
            json.dump(file_response["report"], report_file, indent=4)
            print(f"Report saved to {str(report_file.name)}")

    f.close()