import requests

URL = "https://www.quini-6-resultados.com.ar/quini6/sorteo-3433-del-dia-09-12-2026.htm"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

html = requests.get(
    URL,
    headers=headers,
    timeout=30
).text

with open(
    "datos/sorteo3433.html",
    "w",
    encoding="utf-8"
) as f:
    f.write(html)

print("Archivo generado")
