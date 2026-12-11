import json
import re
import requests
from bs4 import BeautifulSoup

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

    print("HTTP:", response.status_code)

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    texto = soup.get_text(" ", strip=True)

    with open(
        "datos/debug.txt",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(texto[:5000])

    patron = (
        r"TRADICIONAL.*?"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})"
    )

    resultado = re.search(
        patron,
        texto,
        re.DOTALL
    )

    if resultado:

        numeros = [
            int(n)
            for n in resultado.groups()
        ]

        datos = [
            {
                "fecha": "actual",
                "tipo": "tradicional",
                "numeros": numeros
            }
        ]

        with open(
            "datos/resultados.json",
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(
                datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

        print("Resultados actualizados")
        print(numeros)

    else:

        print("No se encontraron números")

except Exception as e:

    print("Error:", e)
