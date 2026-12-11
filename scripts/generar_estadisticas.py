import json

with open(
    "datos/historico.json",
    "r",
    encoding="utf-8"
) as f:

    historico = json.load(f)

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
    "sorteos_analizados": len(historico),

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
) as f:

    json.dump(
        estadisticas,
        f,
        indent=4,
        ensure_ascii=False
    )

print("Estadísticas generadas")
