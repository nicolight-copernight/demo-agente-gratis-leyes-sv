# Un agente en español en una máquina gratuita en la nube

Demo reproducible y guía paso a paso de una semana de trabajo real: Hermes, un agente en español, en una máquina gratuita de InstaBox con un modelo DeepSeek gratuito vía CrowLLM y razonamiento bajo, construyó un corpus por artículo de las leyes de El Salvador para un sistema de consulta con citas. El corpus creció de **1,201 a 8,233 registros en el índice** entre el 22 y el 29 de diciembre de 2026, con revisiones cada 8 horas y verificación en disco tras cada corrida.

**English summary:** A free InstaBox cloud machine (4 vCPU, 8 GiB RAM, 20 GiB disk) ran Hermes, a Spanish-speaking agent using a free DeepSeek model via CrowLLM with low reasoning, that built an article-by-article corpus of El Salvador's laws, from 1,201 to 8,233 records in the index in one week (December 22–29, 2026). The machine was never the bottleneck; free model providers were. This repo contains the reproducible method, the measured weekly series, the charts, and a small runnable example with a sequence guard and a hash verifier. It does not prove agent autonomy: progress happened in scheduled sessions, one narrow command at a time, with verification on disk.

## Qué prueba y qué no prueba

Prueba que una máquina gratuita sostiene trabajo real y largo si el agente trabaja con un guion estrecho: fuente oficial verificada con una sonda, crudo guardado antes de extraer, script de cierre con guard que aborta si la secuencia de artículos no calza, un comando único al agente y verificación en disco por conteos y sha256, nunca por el resumen del agente.

No prueba autonomía. La máquina se autosuspende a los 30 minutos ociosa, así que no hubo trabajo autónomo entre sesiones. Las órdenes abiertas de varios pasos hicieron morir tandas sin tocar archivos. El calendario real lo pusieron los proveedores gratuitos de modelos, con límites 429 intermitentes: una tanda no ejecutó en 8 intentos en una sesión y cerró en la siguiente; otra falló 4 veces en un día y una más al día siguiente antes de ejecutar. Cuando el agente no pudo correr, se esperó a la siguiente sesión y nunca se extrajo por fuera, para no falsear la medición.

## Correr la demo en menos de 5 minutos

Solo se necesita Python 3, sin instalar nada: los scripts usan únicamente la biblioteca estándar.

```bash
python3 scripts/cerrar_tanda.py --salida salida-demo
python3 scripts/verificar.py --salida salida-demo
```

La primera corrida extrae el texto de ejemplo sintético incluido en `ejemplo/crudo-ejemplo.txt` y debe reportar 4 registros con la secuencia 1, 2, 2-A, 3. La segunda recalcula los sha256 y comprueba conteos contra el índice: debe reportar OK.

Para ver los guardas en acción:

```bash
# Duplicado: repetir sobre la misma salida aborta sin tocar archivos
python3 scripts/cerrar_tanda.py --salida salida-demo

# Secuencia mala: una secuencia esperada que no calza aborta sin crear salida
python3 scripts/cerrar_tanda.py --salida salida-mala --esperada 1,2,3
```

El crudo de muestra es un texto de ejemplo sintético, rotulado como tal; no es una ley real. Trae un sufijo (2-A), un artículo derogado, una palabra partida por guion y una referencia interna que no debe contarse como artículo. La salida esperada está descrita en `ejemplo/salida-esperada.md` y la salida generada y verificada quedó en `ejemplo/salida/`.

## Resultados medidos de la semana

| Medición | Resultado |
|---|---:|
| Registros al inicio de la foto semanal | 1,201 |
| Registros al cierre de la semana | 8,233 |
| Bytes del corpus al cierre | 66,137,744 |
| Revisiones | Cada 8 horas: 6:00 a. m., 2:00 p. m., 10:00 p. m. |
| Máquina | 4 vCPU / 8 GiB RAM / disco 20 GiB |
| Disco | 61% constante, 7.7 GiB libres |
| Memoria de la máquina | 819 a 931 MB de 7,962 MB, swap 0 |
| Memoria del agente | RSS máximo aproximado 129,000 KB por corrida |
| Corridas buenas | De 0:22 a 2:52; típico 0:25 a 0:35 |
| Tanda mayor | Código Civil, 2,267 artículos, en 2:52.30 |
| Fallos de proveedor | Una tanda sin ejecutar en 8 intentos; otra con 4 fallos en un día y 1 al siguiente |
| Exit 1 con trabajo correcto | Tandas 7, 11, 13 y 14 |
| Paquete de respaldo semanal | 8,233 registros, 32,398,941 bytes, hash verificado |

La serie completa verificada en disco, revisión por revisión, está en `datos/serie-semana.csv`. La tanda posterior al cierre de la semana quedó marcada como fuera de la foto semanal. Los gráficos están en `graficos/`.

![El corpus creció en una semana](graficos/grafico-crecimiento-corpus.png)

## Límites honestos

- La máquina nunca fue el cuello de botella: disco al 61% toda la semana y memoria de sobra. Los modelos gratuitos sí, con 429 y cortes.
- Varias corridas dejaron los archivos correctos pero cerraron con error al resumir (tandas 7, 11, 13 y 14). El código de salida no prueba el resultado; prueba el disco.
- Las fuentes oficiales consolidadas pueden venir atrasadas: un código solo llegaba a reformas de 2020, otro no traía una reforma de 2025 y otro estaba incompleto según su propio índice. La calidad de la fuente se audita, no se supone.
- Lo que la fuente no trae, no se inventa: 1,502 registros de las primeras tandas quedaron con URL exacta nula porque no constaba, y así quedó registrado.
- Los defectos reales que el método cazó y corrigió re-extrayendo desde el crudo guardado: sufijos con guion fusionados, referencias internas contadas como artículo falso, sufijos rotos por doble normalización y enumeraciones pegadas por guiones.

## La guía completa

El paso a paso para replicar el método con una ley real está en [GUIA.md](GUIA.md): crear la máquina, configurar el agente sin exponer llaves, estructura de carpetas, sonda de la fuente oficial, guardado del crudo, script de cierre con guard, comando único, verificación en disco, qué hacer ante un 429 y respaldo con hash.

Nicolight Copernight
