#!/usr/bin/env python3
"""Cierra una tanda de extracción por artículo, con guard de secuencia.

Lee un texto crudo, extrae los artículos (incluidos sufijos como 2-A y
artículos derogados), comprueba que la secuencia sea exactamente la esperada
y que la ley no esté ya en el índice. Si algo no calza, aborta sin tocar
ningún archivo de salida. Si calza, escribe los registros en jsonl y agrega
las entradas al índice maestro con sha256, fuente y fecha de extracción.

Solo biblioteca estándar. Sin rutas privadas y sin llaves.

Uso mínimo (demo incluida):
    python3 scripts/cerrar_tanda.py --salida salida-demo
"""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

# Encabezado de artículo: «Art. 1.-», «Art. 2-A.-». Una referencia interna
# como «Art. 2 de esta Ley deberá...» no calza, porque tras el número no
# viene el punto y guion del encabezado, y así no se cuenta como artículo.
ENCABEZADO = re.compile(r"^Art\.\s*(\d+(?:-[A-Z])?)\.-\s*", re.MULTILINE)


def slug(nombre):
    texto = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-") or "ley"


def corregir_guiones_partidos(texto):
    """Une palabras partidas por guion a fin de línea: «infor-\\nmación»."""
    return re.sub(r"([A-Za-zÁÉÍÓÚÜÑáéíóúüñ])-\n([A-Za-zÁÉÍÓÚÜÑáéíóúüñ])", r"\1\2", texto)


def extraer(crudo):
    texto = corregir_guiones_partidos(crudo)
    marcas = list(ENCABEZADO.finditer(texto))
    articulos = []
    for i, marca in enumerate(marcas):
        inicio = marca.start()
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        cuerpo = re.sub(r"\s+", " ", texto[inicio:fin]).strip()
        articulos.append((marca.group(1), cuerpo))
    return articulos


def main():
    raiz = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crudo", default=str(raiz / "ejemplo" / "crudo-ejemplo.txt"),
                        help="ruta del texto crudo a extraer")
    parser.add_argument("--salida", default=str(raiz / "ejemplo" / "salida"),
                        help="carpeta de salida (jsonl/ e indice.jsonl)")
    parser.add_argument("--ley", default="Ley de ejemplo sintética",
                        help="nombre de la ley o texto de la tanda")
    parser.add_argument("--fuente", default="Texto de ejemplo sintético incluido en el repo",
                        help="fuente registrada en cada registro")
    parser.add_argument("--fecha", default="2026-12-29",
                        help="fecha de extracción, AAAA-MM-DD")
    parser.add_argument("--esperada", default="1,2,2-A,3",
                        help="secuencia esperada de artículos, separada por comas")
    args = parser.parse_args()

    salida = Path(args.salida)
    indice = salida / "indice.jsonl"
    esperada = [parte.strip() for parte in args.esperada.split(",") if parte.strip()]

    # Guard de duplicado: si la ley ya está en el índice, abortar sin tocar nada.
    if indice.exists():
        for linea in indice.read_text(encoding="utf-8").splitlines():
            if linea.strip() and json.loads(linea).get("ley") == args.ley:
                print(f"ABORTA: «{args.ley}» ya está en el índice. No se tocó ningún archivo.",
                      file=sys.stderr)
                return 2

    crudo = Path(args.crudo).read_text(encoding="utf-8")
    articulos = extraer(crudo)
    secuencia = [numero for numero, _ in articulos]

    # Guard de secuencia: si no calza con la verificada, abortar sin tocar nada.
    if secuencia != esperada:
        print(f"ABORTA: secuencia extraída {secuencia} no calza con la esperada {esperada}. "
              "No se tocó ningún archivo.", file=sys.stderr)
        return 2

    registros = []
    for numero, cuerpo in articulos:
        registros.append({
            "ley": args.ley,
            "articulo": numero,
            "texto": cuerpo,
            "fuente": args.fuente,
            "fecha_extraccion": args.fecha,
            "sha256": hashlib.sha256(cuerpo.encode("utf-8")).hexdigest(),
        })

    carpeta_jsonl = salida / "jsonl"
    carpeta_jsonl.mkdir(parents=True, exist_ok=True)
    archivo_jsonl = carpeta_jsonl / f"{slug(args.ley)}.jsonl"
    with archivo_jsonl.open("w", encoding="utf-8") as f:
        for registro in registros:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    with indice.open("a", encoding="utf-8") as f:
        for registro in registros:
            entrada = {clave: registro[clave]
                       for clave in ("ley", "articulo", "fuente", "fecha_extraccion", "sha256")}
            f.write(json.dumps(entrada, ensure_ascii=False) + "\n")

    print(f"OK: {len(registros)} registros de «{args.ley}» "
          f"(secuencia {', '.join(secuencia)}).")
    print(f"  registros: {archivo_jsonl}")
    print(f"  índice:    {indice}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
