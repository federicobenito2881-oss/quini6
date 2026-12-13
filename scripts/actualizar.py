import json
import re
from datetime import datetime
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

URL_PORTADA = "https://www.quini-6-resultados.com.ar/"
URL_HISTORICO = (
    "https://www.quini-6-resultados.com.ar/"
    "quini6/sorteos-anteriores.aspx"
)

ZONA_ARGENTINA = ZoneInfo("America/Argentina/Mendoza")


def numeros_a_lista(texto):
    return [int(x.strip()) for x in texto.split("-") if x.strip()]


def extraer_enlaces_sorteo(html, base_url):
    encontrados = re.findall(
        r'href=["\']([^"\']*sorteo-\d+-del-dia-[0-9\-]+\.htm[^"\']*)["\']',
        html,
        re.IGNORECASE,
    )
    enlaces_limpios = []
    for href in encontrados:
        url_completa = urljoin(base_url, href.strip())
        url_sin_hash = url_completa.split("#")[0]
        if url_sin_hash not in enlaces_limpios:
            enlaces_limpios.append(url_sin_hash)
    return enlaces_limpios


def parsear_sorteo_desde_html(pagina):
    info = re.search(
        r"Sorteo\s*Nro\.?\s*(\d+).*?(\d{1,2}-\d{1,2}-\d{4})",
        pagina,
        re.IGNORECASE | re.DOTALL,
    )
    if not info:
        return None

    numeros = re.findall(
        r'<p[^>]*class=["\'][^"\']*numeros[^"\']*["\'][^>]*>\s*([^<]+)\s*</p>',
        pagina,
        re.IGNORECASE,
    )
    if len(numeros) < 4:
        return None

    return {
        "sorteo": int(info.group(1)),
        "fecha": info.group(2),
        "tradicional": numeros_a_lista(numeros[0]),
        "segunda": numeros_a_lista(numeros[1]),
        "revancha": numeros_a_lista(numeros[2]),
        "siempre_sale": numeros_a_lista(numeros[3]),
    }


print("Descargando portada e historial...")

enlaces = []

try:
    html_portada = requests.get(URL_PORTADA, headers=HEADERS, timeout=30).text
    enlaces.extend(extraer_enlaces_sorteo(html_portada, URL_PORTADA))
except Exception as e:
    print(f"AVISO portada: {e}")

try:
    html_historico = requests.get(URL_HISTORICO, headers=HEADERS, timeout=30).text
    enlaces.extend(extraer_enlaces_sorteo(html_historico, URL_HISTORICO))
except Exception as e:
    print(f"AVISO historial: {e}")

enlaces = list(dict.fromkeys(enlaces))
print(f"Sorteos encontrados: {len(enlaces)}")

historico_por_sorteo = {}

# Si la portada misma ya contiene el ultimo sorteo directamente en el HTML
try:
    sorteo_portada = parsear_sorteo_desde_html(html_portada)
    if sorteo_portada:
        historico_por_sorteo[sorteo_portada["sorteo"]] = sorteo_portada
        print(f"OK Portada Sorteo {sorteo_portada['sorteo']}")
except Exception:
    pass

for enlace in enlaces:
    try:
        pagina = requests.get(enlace, headers=HEADERS, timeout=30).text
        registro = parsear_sorteo_desde_html(pagina)
        if not registro:
            continue

        historico_por_sorteo[registro["sorteo"]] = registro
        print(f"OK Sorteo {registro['sorteo']}")

    except Exception as e:
        print(f"ERROR {enlace}")
        print(e)

historico = list(historico_por_sorteo.values())
historico.sort(key=lambda item: item["sorteo"], reverse=True)

ahora_arg = datetime.now(ZONA_ARGENTINA).strftime("%d/%m/%Y %H:%M")

# ==========================
# HISTORICO Y RESULTADOS
# ==========================

with open("datos/historico.json", "w", encoding="utf-8") as archivo:
    json.dump(historico, archivo, indent=4, ensure_ascii=False)

ultimo_sorteo = historico[0] if historico else None

resultados = {
    "actualizado": ahora_arg,
    "ultimo_sorteo": ultimo_sorteo,
    "cantidad_sorteos": len(historico),
}

with open("datos/resultados.json", "w", encoding="utf-8") as archivo:
    json.dump(resultados, archivo, indent=4, ensure_ascii=False)

print(f"Historico generado: {len(historico)} sorteos")

# ==========================
# ESTADISTICAS
# ==========================

frecuencia = {i: 0 for i in range(46)}

for sorteo in historico:
    for categoria in ["tradicional", "segunda", "revancha", "siempre_sale"]:
        for numero in sorteo[categoria]:
            if numero in frecuencia:
                frecuencia[numero] += 1

ranking = sorted(frecuencia.items(), key=lambda x: x[1], reverse=True)

estadisticas = {
    "fecha_procesamiento": ahora_arg,
    "cantidad_sorteos": len(historico),
    "ultimo_sorteo": ultimo_sorteo,
    "top_frecuentes": [
        {"numero": numero, "apariciones": apariciones}
        for numero, apariciones in ranking[:10]
    ],
    "top_frios": [
        {"numero": numero, "apariciones": apariciones}
        for numero, apariciones in ranking[-10:]
    ],
    "frecuencia": frecuencia,
}

with open("datos/estadisticas.json", "w", encoding="utf-8") as archivo:
    json.dump(estadisticas, archivo, indent=4, ensure_ascii=False)

print("Estadisticas generadas")

# ==========================
# JUGADAS
# ==========================

top_calientes = [item["numero"] for item in estadisticas["top_frecuentes"]]
top_frios = [item["numero"] for item in estadisticas["top_frios"]]

jugadas = {
    "fecha_generacion": ahora_arg,
    "cantidad_sorteos": len(historico),
    "ultimo_sorteo": ultimo_sorteo,
    "conservadora": {
        "descripcion": "Basada en los numeros mas frecuentes",
        "numeros": top_calientes[:6],
    },
    "equilibrada": {
        "descripcion": "3 numeros calientes y 3 frios",
        "numeros": [
            top_calientes[0],
            top_calientes[1],
            top_calientes[2],
            top_frios[0],
            top_frios[1],
            top_frios[2],
        ],
    },
    "arriesgada": {
        "descripcion": "Basada en numeros menos frecuentes",
        "numeros": top_frios[:6],
    },
    "tendencia": {
        "descripcion": "Mejor combinacion estadistica actual",
        "numeros": top_calientes[:6],
    },
    "top_calientes": top_calientes,
    "top_frios": top_frios,
}

with open("datos/jugadas.json", "w", encoding="utf-8") as archivo:
    json.dump(jugadas, archivo, indent=4, ensure_ascii=False)

print("Jugadas generadas")
