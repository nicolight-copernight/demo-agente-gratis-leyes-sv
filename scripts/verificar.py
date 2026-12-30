#!/usr/bin/env python3
"""Verifica en disco los conteos y sha256 contra el índice maestro.

No confía en el resumen de ningún agente: lee indice.jsonl y los archivos
jsonl/ de la carpeta de salida, recalcula el sha256 de cada texto y reporta
OK solo si conteos y hashes calzan. Solo biblioteca estándar.

Uso mínimo (demo incluida):
    python3 scripts/verificar.py --salida salida-demo
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def leer_jsonl(ruta):
    return [json.loads(linea) for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()]


def main():
    raiz = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", default=str(raiz / "ejemplo" / "salida"),
                        help="carpeta de salida a verificar (jsonl/ e indice.jsonl)")
    args = parser.parse_args()
    salida = Path(args.salida)
    indice = salida / "indice.jsonl"

    if not indice.exists():
        print(f"FALLO: no existe el índice {indice}", file=sys.stderr)
        return 1

    entradas = leer_jsonl(indice)
    registros = []
    for archivo in sorted((salida / "jsonl").glob("*.jsonl")):
        registros.extend(leer_jsonl(archivo))

    errores = []
    if len(entradas) != len(registros):
        errores.append(f"conteo distinto: índice {len(entradas)} vs registros {len(registros)}")

    por_clave = {(r["ley"], r["articulo"]): r for r in registros}
    if len(por_clave) != len(registros):
        errores.append("hay registros duplicados (misma ley y artículo)")

    for entrada in entradas:
        clave = (entrada["ley"], entrada["articulo"])
        registro = por_clave.get(clave)
        if registro is None:
            errores.append(f"falta el registro {clave} que está en el índice")
            continue
        calculado = hashlib.sha256(registro["texto"].encode("utf-8")).hexdigest()
        if calculado != registro["sha256"] or calculado != entrada["sha256"]:
            errores.append(f"sha256 no calza en {clave}")

    if errores:
        for error in errores:
            print(f"FALLO: {error}", file=sys.stderr)
        return 1

    print(f"OK: {len(registros)} registros, conteos y sha256 verificados contra el índice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
