import json
import re
import requests
from bs4 import BeautifulSoup

URL = "https://www.quini-6-resultados.com.ar/"

try:

    response = requests.get(URL, timeout=30)

    if response.status_code != 200:
        raise Exception(
            f"Error HTTP {response.status_code}"
        )

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    texto = soup.get_text(" ")

    patron = (
        r"TRADICIONAL\s+"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})\s*-\s*"
        r"(\d{2})"
    )

    resultado = re.search(
        patron,
        texto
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

    else:
        print(
            "No se encontraron números"
        )

except Exception as e:

    print(
        f"Error: {e}"
    )
