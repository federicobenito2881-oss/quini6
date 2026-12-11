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


def numeros_a_lista(texto):
    return [
        int(x.strip())
        for x in texto.split("-")
    ]


print("Descargando portada...")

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

print(f"Sorteos encontrados: {len(enlaces)}")

historico = []

for enlace in enlaces:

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
            r'<p class="numeros">\s*([^<]+)\s*</p>',
            pagina
        )

        if len(numeros) >= 4:

            registro = {
                "sorteo": int(
                    sorteo.group(1)
                ),

                "fecha": (
                    fecha.group(1)
                    if fecha
                    else ""
                ),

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

            historico.append(
                registro
            )

            print(
                f"OK Sorteo {registro['sorteo']}"
            )

    except Exception as e:

        print(
            f"ERROR {enlace}"
        )

        print(e)

# ==========================
# HISTORICO
# ==========================

with open(
    "datos/historico.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        historico,
        f,
        indent=4,
        ensure_ascii=False
    )

print(
    f"Historico generado: {len(historico)} sorteos"
)

# ==========================
# ESTADISTICAS
# ==========================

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

    "sorteos_analizados":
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

    "frecuencia":
        frecuencia
}

with open(
    "datos/estadisticas.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        estadisticas,
        f,
        indent=4,
        ensure_ascii=False
    )

print("Estadisticas generadas")
