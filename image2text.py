from config import HF_API_KEY
import os, re, requests, base64
from PIL import Image
from colorama import Fore, init, Style

init(autoreset = True)

url = "https://router.huggingface.co/v1/chat/completions"
HEADERS = {
    "Authorization":f"Bearer {HF_API_KEY}",
    "Content-Type":"Application/json"
}
MODEL = "google/gemma-3-27b-it"

def image_to_base64(path):
    with open(path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

def generate_text(imagepath, words):
    payload = {
        "model":MODEL,
        "messages":[
            {"role":"user","content":[{"type":"image_url","image_url":{"url":image_to_base64(imagepath)}},
            {
                "type":"text",
                "text":f"describe the image in exactly {words} words"
            }]}
        ],
        "max_tokens":200
    }
    r = requests.post(url, headers = HEADERS, json = payload)
    print("status",r.status_code)
    if r.status_code != 200:
        return f"API ERROR... \n {r.text}"
    data = r.json()
    if "choices" not in data:
        return "no response generated"
    text = data["choices"][0]["message"]["content"]
    if not text.strip():
        return "empty text . . . "
    text = text.replace("*","").strip()
    text = text.split("\n")[-1]
    return " ".join(text.split()[:words])

print(Fore.GREEN,"===Welcome to Image to Text===")
path = input("Enter the image path: ")
if not os.path.exists(path):
    print(f"{Fore.RED}***IMAGE NOT FOUND***")
    quit()

try:
    Image.open(path)
    while True:
        print(f"{Fore.GREEN}1. Caption (5 words)\n2. Description (30 words)\n3. Summary (50 words)\n4. Exit (e)")
        choice = int(input("Please type your choice here: "))
        if choice == 1:
            print(Fore.YELLOW, generate_text(path, 5))
        elif choice == 2:
            print(Fore.YELLOW, generate_text(path, 30))
        elif choice == 3:
            print(Fore.YELLOW, generate_text(path, 50))
        elif choice == 4:
            print("Exitting...")
            break
        else:
            print("Input valid choice...")
            break
except Exception as e:
    print(Fore.RED,"Error... Quitting program...",e)

