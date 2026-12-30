# Un agente en español en una máquina gratuita en la nube

## Guía paso a paso replicable, con límites medidos

**Resumen en inglés:** A free InstaBox cloud machine (4 vCPU, 8 GiB RAM, 20 GiB disk) ran Hermes, a Spanish-speaking agent using a free DeepSeek model via CrowLLM with low reasoning, that built an article-by-article corpus of El Salvador's laws, from 1,201 to 8,233 records in the index in one week (December 22–29, 2026). The machine was never the bottleneck; free model providers were. This guide shows the exact method: verified official source, raw file kept, closing script with a guard, one single command, and verification on disk, never from the agent's own summary.

La demo fue un proyecto real, no un ejemplo de juguete: construir un corpus por artículo de las leyes de El Salvador para un sistema de consulta con citas. Cada registro lleva texto, contexto de estructura, fuente oficial, fecha de extracción y hash SHA-256 en un índice maestro. El crudo oficial en PDF y texto se guarda comprimido por ley, y cada tanda deja su bitácora.

Resultado de la semana, verificado en disco tras cada corrida: el corpus creció de **1,201 a 8,233 registros**. La máquina nunca fue el cuello de botella. Los modelos gratuitos sí.

## Paso 1. Crear la máquina gratuita y anotar sus límites

Creá la máquina gratuita de InstaBox y anotá antes de empezar: **4 vCPU, 8 GiB de RAM, disco de 20 GiB y autosuspensión a los 30 minutos ociosa**.

Ese último dato manda en todo el diseño: no hay trabajo autónomo de noche. El avance ocurre en sesiones programadas, con revisiones cada 8 horas (6:00 a. m., 2:00 p. m. y 10:00 p. m. en esta demo). Si tu plan necesita un agente que trabaje solo mientras dormís, esta máquina gratuita no lo prueba.

## Paso 2. Configurar el agente sin exponer llaves

Instalá y configurá Hermes en español con un modelo DeepSeek gratuito vía CrowLLM y **razonamiento bajo**. En esta demo, reasoning none cortaba las corridas; low funcionó.

Las llaves nunca van pegadas en la guía, en el repo ni en las capturas. Guardalas en variables de entorno o en el registro seguro que ofrezca tu proveedor, y referite a ellas por nombre. Si una captura muestra una llave, esa captura no se publica.

## Paso 3. Estructura de carpetas

```text
proyecto/
  crudo/        PDF y texto oficial comprimido, por ley
  jsonl/        registros por artículo
  scripts/      scripts de cierre por tanda
  metricas/     tiempo y memoria por corrida
  indice.jsonl  índice maestro con sha256 por registro
  AVANCE.md     bitácora por tanda
```

La regla de oro: el crudo se guarda antes de extraer. Cuando aparezca un defecto, se re-extrae desde el crudo guardado, con respaldo previo, sin volver a pedirle nada a la fuente.

## Paso 4. Verificar la fuente oficial con una sonda

Elegí una ley y verificá la fuente oficial antes de extraer: páginas, bytes y la **secuencia esperada de artículos**, incluidos sufijos con guion y artículos derogados.

No des por buena la fuente por ser oficial. En esta demo, consolidados oficiales venían atrasados: un código solo llegaba a reformas de 2020, otro no traía una reforma de 2025 y otro estaba incompleto según su propio índice. La calidad de la fuente se audita, no se supone. Y lo que la fuente no trae, no se inventa: en las primeras tandas, 1,502 registros quedaron con URL exacta nula porque no constaba, y así quedó registrado.

## Paso 5. Guardar el crudo oficial

Descargá el PDF y el texto oficial, comprimilos y guardalos en `crudo/` antes de cualquier extracción. Ese archivo es tu evidencia y tu punto de retorno.

## Paso 6. Script de cierre con guard

Prepará un script de cierre por tanda que haga el trabajo pesado fuera del modelo. En este repo, `scripts/cerrar_tanda.py` es ese script en versión genérica y limpia, y `scripts/verificar.py` hace la verificación del paso 8; la demo con el texto de ejemplo sintético se corre como indica el README:

- **Guard de secuencia:** si la secuencia de artículos extraída no calza con la verificada en la sonda, aborta sin tocar el índice. En esta demo el guard abortó el primer intento de una tanda y evitó meter una secuencia mala.
- **Guard de duplicado:** si la ley ya está en el índice, aborta.
- Corrige guiones partidos de línea y sufijos con guion.
- Escribe cada registro con texto, estructura, fuente oficial, fecha de extracción y sha256.
- Actualiza índice maestro y bitácora solo si todo calzó.

Los defectos reales que este método cazó y corrigió re-extrayendo del crudo: sufijos con guion fusionados, referencias internas contadas como artículo falso, sufijos rotos por doble normalización y enumeraciones pegadas por guiones.

## Paso 7. Un comando único al agente

Dale al agente **un solo comando** que ejecute el script de cierre. Nada de órdenes abiertas de varios pasos: en esta demo, las órdenes abiertas hicieron morir una tanda sin tocar archivos, dos días seguidos.

El modelo gratis no decide el procedimiento. Ejecuta un guion estrecho que ya fue verificado. Esa es la diferencia entre una demo honesta y una promesa de autonomía.

## Paso 8. Verificar en disco, nunca por el resumen del agente

Al cerrar cada tanda, verificá en disco:

1. Conteo del índice maestro contra lo esperado.
2. SHA-256 de cada registro nuevo.
3. Bitácora actualizada con la tanda.
4. Métricas de tiempo y memoria de la corrida.

Esto no es paranoia: varias corridas dejaron los archivos correctos pero cerraron con error al resumir. El código de salida no prueba el resultado. Prueba el disco.

## Paso 9. Ante un 429, esperar; nunca extraer por fuera

Los proveedores gratuitos dan límites 429 intermitentes. En esta demo, una tanda no ejecutó en 8 intentos en una sesión y cerró en la siguiente; otra falló 4 veces en un día y una más al día siguiente antes de ejecutar.

La regla que mantiene verdadera la demo: **si el agente no puede correr, se espera a la siguiente sesión**. No se extrae por fuera para «ayudarlo», porque entonces ya no estarías midiendo al agente. Registrá el fallo en la bitácora, con hora y número de intentos.

## Paso 10. Tandas en sesiones programadas y respaldo con hash

Repetí el ciclo por tandas, una ley o grupo por sesión, en horarios fijos. Al cerrar la semana, empaquetá el corpus y respaldalo con su hash verificado: el paquete de esta demo pesó 32,398,941 bytes con 8,233 registros, y su SHA-256 quedó registrado para comprobar cualquier copia.

## Setup local contra nube

| Dimensión | Local | Nube gratuita (medido) |
|---|---|---|
| Arranque | Tu máquina, tus reglas | 4 vCPU / 8 GiB / 20 GiB, listo sin comprar nada |
| Disponibilidad | Depende de tu equipo encendido | Autosuspensión a los 30 minutos ociosa: sin trabajo autónomo entre sesiones |
| Recursos del trabajo | Los de tu equipo | Disco al 61% toda la semana, 7.7 GiB libres; memoria de la máquina entre 819 y 931 MB de 7,962 MB; agente con RSS máximo de unos 129,000 KB por corrida |
| Cuello de botella | Tu hardware y tu conexión | Los proveedores gratuitos de modelos: 429 y cortes |
| Verificación | En tu disco | Igual: conteos y sha256 en disco, nunca el resumen del agente |

La comparación honesta: la nube gratuita sobra para este trabajo. Lo que se queda corto no es la máquina, es el modelo gratuito que la maneja.

## Estadísticas y límites medidos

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

## Límites honestos

- **No prueba autonomía.** Sin orquestador y con autosuspensión, el agente no avanza solo. Avanza en sesiones programadas con un comando único.
- **El modelo gratis manda.** Los 429 detienen tandas enteras; el calendario real lo ponen los proveedores, no la máquina.
- **Órdenes abiertas no funcionan.** Varios pasos en una orden hicieron morir tandas sin tocar archivos.
- **La fuente oficial puede venir atrasada.** Auditarla es parte del trabajo.
- **El resumen del agente no es evidencia.** Solo el disco, los conteos y los hashes.

## Probar primero con el ejemplo del repo

Antes de tocar una ley real, corré la demo incluida: `python3 scripts/cerrar_tanda.py --salida salida-demo` y después `python3 scripts/verificar.py --salida salida-demo`. El crudo de muestra es un texto de ejemplo sintético, rotulado como tal, con un sufijo, un artículo derogado, una palabra partida por guion y una referencia interna que no debe contarse como artículo. Repetir la corrida sobre la misma salida debe abortar por duplicado, y pedir una secuencia esperada que no calza debe abortar sin crear la salida. Si esos tres comportamientos salen bien, el método quedó entendido y recién entonces vale aplicarlo a una fuente oficial real, con su sonda y su secuencia verificada.

## Conclusión

Una máquina gratuita en la nube sostiene trabajo real y largo, 8,233 registros en el índice en una semana, si el agente trabaja con guion estrecho y verificación externa. No promete un agente que trabaja solo, y mostrar eso claro vale más que prometerlo.
