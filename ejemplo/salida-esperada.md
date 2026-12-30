# Salida esperada de la demo

El crudo de muestra (`crudo-ejemplo.txt`) es un texto de ejemplo sintético, rotulado como tal. No es una ley real ni reproduce ninguna ley vigente.

Al correr la demo se obtienen **4 registros**, con la secuencia de artículos **1, 2, 2-A, 3**:

- El artículo 1 trae una palabra partida por guion a fin de línea («infor-» / «mación») y en el registro queda corregida: «información».
- El artículo 2 incluye una referencia interna («Art. 2 de esta Ley deberá leerse...») que forma parte de su texto y **no** se cuenta como un artículo nuevo.
- El artículo 2-A prueba que los sufijos con guion se extraen como artículos propios.
- El artículo 3 está derogado y aun así entra como registro, porque la secuencia verificada lo incluye.

Cada registro lleva ley, artículo, texto, fuente, fecha de extracción y sha256 del texto. El índice maestro (`salida/indice.jsonl`) lleva una entrada por registro, sin el texto.

Comprobaciones que deben salir bien:

1. Corrida buena: `OK: 4 registros` y secuencia `1, 2, 2-A, 3`.
2. Verificación: `OK: 4 registros, conteos y sha256 verificados contra el índice.`
3. Corrida repetida sobre la misma salida: aborta por duplicado y no toca ningún archivo.
4. Corrida con una secuencia esperada distinta (por ejemplo `--esperada 1,2,3`): aborta por guard de secuencia y no crea la carpeta de salida.
