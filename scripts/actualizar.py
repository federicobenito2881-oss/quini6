import json
import re
import requests
from datetime import datetime, timedelta

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

URL_HISTORICO = (
    "https://www.quini-6-resultados.com.ar/"
    "quini6/sorteos-anteriores.aspx"
)


def numeros_a_lista(texto):
    return [
        int(x.strip())
        for x in texto.split("-")
    ]


print("Descargando historial...")

html = requests.get(
    URL_HISTORICO,
    headers=HEADERS,
    timeout=30
).text

enlaces = re.findall(
    r"https://www\.quini-6-resultados\.com\.ar/quini6/sorteo-\d+-del-dia-[0-9\-]+\.htm",
    html
)

enlaces = list(dict.fromkeys(enlaces))

print(f"Sorteos encontrados: {len(enlaces)}")

fecha_limite = (
    datetime.today()
    - timedelta(days=183)
)

enlaces_filtrados = []

for enlace in enlaces:

    m = re.search(
        r"del-dia-(\d{2})-(\d{2})-(\d{4})",
        enlace
    )

    if not m:
        continue

    fecha_sorteo = datetime(
        int(m.group(3)),
        int(m.group(2)),
        int(m.group(1))
    )

    if fecha_sorteo >= fecha_limite:
        enlaces_filtrados.append(
            enlace
        )

print(
    f"Sorteos últimos 6 meses: "
    f"{len(enlaces_filtrados)}"
)

historico = []

for enlace in enlaces_filtrados:

    try:

        pagina = requests.get(
            enlace,
            headers=HEADERS,
            timeout=30
        ).text

        fecha = re.search(
            r"Sorteo Nro\.\s*\d+\s*del dia.*?(\d{1,2}-\d{1,2}-\d{4})",
            pagina,
            re.IGNORECASE
        )

        sorteo = re.search(
            r"Sorteo Nro\.\s*(\d+)",
            pagina,
            re.IGNORECASE
        )

        numeros = re.findall(
 
