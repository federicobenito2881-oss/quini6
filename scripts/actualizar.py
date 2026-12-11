import json
import re
import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

URL = "https://www.quini-6-resultados.com.ar/"

html = requests.get(
    URL,
    headers=HEADERS,
    timeout=30
).text

enlaces = re.findall(
    r"https://www\.quini-6-resultados\.com\.ar/quini6/sorteo-\d+-del-dia-[^']+\.htm",
    html
)

enlaces = list(dict.fromkeys(enlaces))

historico = []

for enlace in enlaces:

    try:

        pagina = requests.get(
            enlace,
            headers=HEADERS,
            timeout=30
        ).text

        fecha = re.search(
            r"del dia (\d{2}/\d{2}/\d{4})",
            pagina
        )

        sorteo = re.search(
            r"Sorteo\s+(\d+)",
            pagina
        )

        numeros = re.findall(
            r'class="nro">([^<]+)</td>',
            pagina
        )

        if len(numeros) >= 4:

            registro = {
                "fecha": fecha.group(1)
                if fecha else "",

                "sorteo": int(
                    sorteo.group(1)
                ) if sorteo else 0,

                "tradicional": [
                    int(x.strip())
                    for x in numeros[0].split("-")
                ],

                "segunda": [
                    int(x.strip())
                    for x in numeros[1].split("-")
                ],

                "revancha": [
                    int(x.strip())
                    for x in numeros[2].split("-")
                ],

                "siempre_sale": [
                    int(x.strip())
                    for x in numeros[3].split("-")
                ]
            }

            historico.append(
                registro
            )

            print(
                f"OK {registro['sorteo']}"
            )

    except Exception as e:

        print(
            f"ERROR {enlace}"
        )

        print(e)

with open(
    "datos/historico.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        historico,
        archivo,
        indent=4,
        ensure_ascii=False
    )

print(
    f"Total sorteos: {len(historico)}"
)
