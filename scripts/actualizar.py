import json
import re
import requests

URL = "https://www.quini-6-resultados.com.ar/"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

response = requests.get(
    URL,
    headers=headers,
    timeout=30
)

html = response.text

enlaces = re.findall(
    r"https://www\.quini-6-resultados\.com\.ar/quini6/sorteo-\d+-del-dia-[^']+\.htm",
    html
)

enlaces = list(dict.fromkeys(enlaces))

with open(
    "datos/enlaces.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        enlaces,
        archivo,
        indent=4,
        ensure_ascii=False
    )

print(f"Encontrados {len(enlaces)} sorteos")
