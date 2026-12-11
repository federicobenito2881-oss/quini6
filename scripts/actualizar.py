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

print("HTTP:", response.status_code)

with open(
    "datos/debug.html",
    "w",
    encoding="utf-8"
) as f:

    f.write(response.text)

print("Archivo debug.html generado")
