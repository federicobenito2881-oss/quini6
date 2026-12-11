import json
import re
from datetime import datetime

import requests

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

historico = []

for enlace in enlaces:

    try:

        pagina = requests.get(
            enlace,
            headers=HEADERS,
            timeout=30
        ).text

        info = re.search(
            r"Sorteo Nro\.\s*(\d+).*?(\d{1,2}-\d{1,2}-\d{4})",
            pagina,
            re.IGNORECASE | re.DOTALL
        )

        if not info:
            continue

        numeros = re.findall(
            r'<p class="numeros">\s*([^<]+)\s*</p>',
            pagina
        )

        if len(numeros) < 4:
            continue

        registro = {
            "sorteo": int(info.group(1)),
            "fecha": info.group(2),
            "tradicional": numeros_a_lista(numeros[0]),
            "segunda": numeros_a_lista(numeros[1]),
            "revancha": numeros_a_lista(numeros[2]),
            "siempre_sale": numeros_a_lista(numeros[3])
        }

        historico.append(registro)

        print(f"OK Sorteo {registro['sorteo']}")

    except Exception as e:

        print(f"ERROR {enlace}")
        print(e)

# ==========================
# HISTORICO
# ==========================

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
    f"Historico generado: {len(historico)} sorteos"
)

# ==========================
# ESTADISTICAS
# ==========================

frecuencia = {i: 0 for i in range(46)}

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
            "numero": numero,
            "apariciones": apariciones
        }
        for numero, apariciones in ranking[:10]
    ],

    "top_frios": [
        {
            "numero": numero,
            "apariciones": apariciones
        }
        for numero, apariciones in ranking[-10:]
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

# ==========================
# JUGADAS
# ==========================

top_calientes = [
    item["numero"]
    for item in estadisticas["top_frecuentes"]
]

top_frios = [
    item["numero"]
    for item in estadisticas["top_frios"]
]

jugadas = {

    "fecha_generacion":
        estadisticas["fecha_procesamiento"],

    "cantidad_sorteos":
        estadisticas["cantidad_sorteos"],

    "conservadora": {
        "descripcion":
            "Basada en los numeros mas frecuentes",

        "numeros":
            top_calientes[:6]
    },

    "equilibrada": {
        "descripcion":
            "3 numeros calientes y 3 frios",

        "numeros": [
            top_calientes[0],
            top_calientes[1],
            top_calientes[2],
            top_frios[0],
            top_frios[1],
            top_frios[2]
        ]
    },

    "arriesgada": {
        "descripcion":
            "Basada en numeros menos frecuentes",

        "numeros":
            top_frios[:6]
    },

    "tendencia": {
        "descripcion":
            "Mejor combinacion estadistica actual",

        "numeros":
            top_calientes[:6]
    },

    "top_calientes":
        top_calientes,

    "top_frios":
        top_frios
}

with open(
    "datos/jugadas.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        jugadas,
        archivo,
        indent=4,
        ensure_ascii=False
    )

print("Jugadas generadas")
