import requests

URL = "https://www.quini-6-resultados.com.ar/"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

try:

    session = requests.Session()

    response = session.get(
        URL,
        headers=headers,
        timeout=30,
        allow_redirects=True
    )

    print("HTTP:", response.status_code)
    print("URL FINAL:", response.url)

except Exception as e:

    print("ERROR:", e)
