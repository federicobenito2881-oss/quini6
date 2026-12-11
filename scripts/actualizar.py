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

fecha = re.search(
    r"Sorteo del dia\s+(\d{2}/\d{2}/\d{4}).*?Nro\. Sorteo:\s*(\d+)",
    html,
    re.DOTALL
)

tradicional = re.search(
    r"TRADICIONAL</span></td></tr><tr><td class=\"nro\">([^<]+)</td>",
    html
)

segunda = re.search(
    r"LA SEGUNDA</span></td></tr><tr><td class=\"nro\">([^<]+)</td>",
    html
)

revancha = re.search(
    r"REVANCHA</span></td></tr><tr><td class=\"nro\">([^<]+)</td>",
    html
)

siempre_sale = re.search(
    r"SIEMPRE SALE</span></td></tr><tr><td class=\"nro\">([^<]+)</td>",
    html
)

def convertir(cadena):

    return [
        int(x.strip())
        for x in cadena.split("-")
    ]

resultado = {
    "fecha": fecha.group(1),
    "sorteo": int(fecha.group(2)),
    "tradicional": convertir(tradicional.group(1)),
    "segunda": convertir(segunda.group(1)),
    "revancha": convertir(revancha.group(1)),
    "siempre_sale": convertir(siempre_sale.group(1))
}

with open(
    "datos/resultados.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        resultado,
        archivo,
        indent=4,
        ensure_ascii=False
    )

print("Resultados actualizados")
print(resultado)
