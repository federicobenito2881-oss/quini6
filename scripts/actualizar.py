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

fecha_limite = datetime.today() - timedelta(days=183)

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
        enlaces_filtrados.append(enlace)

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
            r"Sorteo Nro\.\s*(\d+).*?(\d{1,2}-\d{1,2}-\d{4})",
            pagina,
            re.IGNORECASE | re.DOTALL
        )

        numeros = re.findall(
            r'<p class="numeros">\s*([^<]+)\s*</p>',
            pagina
        )

        if len(numeros) >= 4:

            registro = {

                "sorteo": int(
                    fecha.group(1)
                ),

                "fecha": fecha.group(2),

                "tradicional":
                    numeros_a_lista(
                        numeros[0]
                    ),

                "segunda":
                    numeros_a_lista(
                        numeros[1]
                    ),

                "revancha":
                    numeros_a_lista(
                        numeros[2]
                    ),

                "siempre_sale":
                    numeros_a_lista(
                        numeros[3]
                    )
            }

            historico.append(registro)

            print(
                f"OK Sorteo "
                f"{registro['sorteo']}"
            )

    except Exception as e:

        print(
            f"ERROR {enlace}"
        )

        print(e)

# ======================================
# HISTORICO
# ======================================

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
    f"Historico generado: "
    f"{len(historico)} sorteos"
)

# ======================================
# ESTADISTICAS
# ======================================

frecuencia = {}

for i in range(46):
    frecuencia[i] = 0

for sorteo in historico:

    for categoria in [
        "tradicional",
        "segunda",
        "revancha",
        "siempre_sale"
    ]:

        for numero in sorteo[categoria]:

            frecuencia[numero] += 1

ranking = sorted(
    frecuencia.items(),
    key=lambda x: x[1],
    reverse=True
)

estadisticas = {

    "fecha_procesamiento":
        datetime.now().strftime(
            "%d/%m/%Y %H:%M"
        ),

    "cantidad_sorteos":
        len(historico),

    "top_frecuentes": [
        {
            "numero": n,
            "apariciones": c
        }
        for n, c in ranking[:10]
    ],

    "top_frios": [
        {
            "numero": n,
            "apariciones": c
        }
        for n, c in ranking[-10:]
    ],

    "frecuencia": frecuencia
}

with open(
    "datos/estadisticas.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        estadisticas,
        archivo,
        indent=4,
        ensure_ascii=False
    )

print("Estadisticas generadas")
