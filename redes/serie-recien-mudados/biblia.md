# Biblia de la serie "Recién mudados" (Vale y Andrés)

Este archivo guarda todo lo que tiene que repetirse igual en cada capítulo: personajes, escenario, voces, música y cómo se generan las tomas. Antes de producir un capítulo, se lee entero. Después de cada capítulo, se actualiza la sección "Estado de la historia" y la tabla de tomas.

Plan completo de la temporada: documento "Serie: Recién mudados (Vale y Andrés)" en Claude Docs (https://claude.ai/artifact/YBEKWgzJ7B5DCiVoxbwu64).

## Regla de continuidad

Las caras nunca se ven: tomas de espaldas, por encima del hombro, manos, pies, siluetas a contraluz. Así la IA no tiene que repetir un rostro y los personajes se reconocen por el pelo, la ropa y los objetos, que sí se pueden copiar exacto.

**Todo vive en el proyecto de Flow "Serie Recién mudados"** (cuenta PRO de Daniel, flow.google.com/project/5e106669-9adb-4d92-8364-1bb5965bab63):
- **Personajes** (sección Personajes, con su descripción guardada): `Vale` y `Andrés`. Creados el 21 oct 2026 con Nano Banana 2.1.
- **Imagen del apartamento**: "Modern apartment living room at night…" (sección Imágenes). Versión con cajas de trasteo; para la Parte 2 en adelante se genera una variante "boxes stacked in a corner, sofa without plastic" partiendo de esta.

Cómo se hace cada toma (chat de Flow):
1. Sesión nueva del chat (ícono de lápiz arriba a la derecha).
2. Escribir `@`, buscar `apartment` → "Agregar a la instrucción". Repetir con `@` + `Vale` y `@` + `Andr`.
3. Pegar el prompt de la toma y Enter. Flow pregunta "¿Quieres que inicie esta generación por 12 créditos?" → **Aprobar** (no "Aprobar siempre").
4. Si hay fila por demanda, mandar las demás tomas en sesiones nuevas y volver a "Videos".

Copias locales de referencia: carpeta `ref/` de este directorio, cuando se descarguen.

## Personajes (texto fijo para pegar en cada prompt)

**Vale** (29, diseñadora):
`a Latina woman, 29, long dark brown curly hair loose to mid-back, small gold hoop earrings, mustard-yellow oversized knit sweater, light-wash high-waist jeans, white socks, silver ring on her right index finger`

**Andrés** (31, contador):
`a Latino man, 31, short dark hair faded on the sides, light beard, navy blue hoodie, grey joggers, black digital watch on his left wrist`

**Doña Gloria** (mamá de Andrés, aparece desde la Parte 3):
`a Latina woman in her late 50s, short grey-streaked hair in a neat bob, burgundy cardigan, pearl stud earrings, carries a small floral suitcase`

## Escenario

**Apartamento** (todos los capítulos):
`small modern apartment in Bogotá at night, exposed red brick wall, large window with rainy city lights and mountains in the distance, warm wooden floor, grey fabric sofa with a mustard throw blanket, a monstera plant in a terracotta pot, warm amber floor lamp, string of warm fairy lights on the brick wall`

Detalle por capítulo:
- Parte 1: cajas de cartón de trasteo por todas partes, sin texto; el sofá aún con plástico.
- Parte 2 en adelante: cajas ya desocupadas y apiladas en una esquina; cojines en el sofá.

**Paleta**: ámbar cálido, mostaza, ladrillo, azul noche de la ventana. Sin neón (el neón rosa solo en la placa de cierre de la marca).

## Plantilla de prompt para Flow (inglés)

```
Vertical 9:16, cinematic, shallow depth of field, warm amber light, 35mm film look.
[ESCENARIO]
[PERSONAJE(S)], seen from behind / over the shoulder / only hands, faces never visible.
[ACCIÓN de la toma, una sola]
Casual clothes, no nudity, no text, no logos, no subtitles.
```
Una sesión nueva del chat de Flow por toma (en la misma sesión fallan). 12 créditos por toma de 8 s; 15 con dos personas.

## Voces (ElevenLabs, Eleven v4)

| Personaje | Voz | Ajustes |
| --- | --- | --- |
| Narradora | "Daniela - Vendedora" | estabilidad 50 %, similitud 75 %, estilo 20 %, velocidad 1,05 |
| Andrés | "Andrés - XperienceLove" | estabilidad 50 %, velocidad 1,0 |
| Vale | "Vale - XperienceLove" (crear en Diseño de voz si no existe) | estabilidad 50 %, velocidad 1,0 |

Prompt de diseño de voz de Vale: `Young Colombian woman from Bogotá, 29 years old, warm, playful and a little teasing, natural conversational tone, soft smile in the voice, neutral Bogotá accent, clear diction.`

## Sonido de serie

- Apertura: sonido de llaves abriendo una puerta + "Recién mudados · Parte X" como subtítulo grande al centro, en los 2 primeros segundos de todos los capítulos.
- Música: lo-fi R&B cálido, instrumental, el mismo tema en toda la temporada (`musica/tema.mp3` cuando exista). Ducking bajo la voz.
- Cierre: pantera neón + palabra clave del capítulo + "Pregunta por WhatsApp".

## Estado de la historia (se actualiza después de cada capítulo)

- **Parte 1 · Las cajas**: primera noche en el apartamento, comen pizza en el piso, pacto de "viernes de juego, sin celular". Juegan Verdad o se atreve. Suspenso: Vale lee "¿Qué es lo que nunca le has contado a tu pareja?" y Andrés se queda callado. Objetos que deben seguir: la caja de pizza, la vela en un frasco de vidrio, la baraja Verdad o se atreve en el piso.

- **Parte 2 · Lo que Andrés no había contado** (narrada por Andrés en primera persona, pedido de Daniel): confiesa que "esos momentos" le duraban muy poco y por eso evitaba buscarla; Vale no se ríe. Consejo: la presión lo empeora, respirar lento ayuda, si persiste al médico. Ancla: spray Black Power. Suspenso: Vale le toma la mano: "Yo también tengo algo que confesarte". Escena desde aquí: cajas vacías apiladas en una esquina, cojines, sin plástico en el sofá. Objetos que siguen: la vela en frasco de vidrio en la mesa de centro.

- **Parte 3 · La confesión de Vale** (Vale narra en primera persona): le contaba poco que a veces siente resequedad y evitaba esos momentos; aprende que es normal (estrés, cansancio, anticonceptivos) y que hablarlo es la mitad de la solución. Ancla: hidratante íntimo caramelo. Suspenso: el citófono, "Don Andrés, le llegó un paquete… y su mamá". Objetos nuevos: citófono blanco junto a la puerta.

- **Parte 4 · La portería** (sitcom multicámara con caras, opción B): llega doña Gloria con la caja sin marca; "me quedo una semanita, mijo".

- **Parte 5 · Una semana con la suegra** (26 dic 2026, Higgsfield MAGI-2 con audio nativo y las fotos de `parte-04/ref/` como referencia): Gloria se instala en el medio del sofá; encuentra la Torre de retos y shots, saca la ficha real "Ronda de tragos solo los solteros" y se la toma ("Su papá se quedó en Tunja. Hoy cuento como soltera"); Andrés tumba la torre. Ancla: Torre de retos y shots. Suspenso: "¿Y si me quedo hasta Año Nuevo?" → Parte 6. Video `parte-05/recien-mudados-parte-05.mp4` (43 s), montaje `parte-05/build_p5.py`.

- **Parte 6 · Las doce uvas** (26 dic 2026, Higgsfield Muse Video 2.0 gratis, 720p): 31 de diciembre. Gloria reparte las doce uvas, Andrés pregunta por las lentejas ("usted ya se la gastó toda en esa torre"), Gloria hace el agüero de la maleta y desde la puerta anuncia "¡me voy pa' Tunja con su papá!". Vale y Andrés celebran "¡Solos!". Ancla: Verdad o se atreve (la baraja de la Parte 1). Suspenso: juegan en el piso con la vela y Vale confiesa su deseo de las uvas: "Que tengamos un bebé"; Andrés se atraganta. Parte 7 arranca con la reacción de Andrés. Gloria ya no está en el apartamento.

**Proyecto de Flow (desde el 28 oct 2026)**: el proyecto "Serie Recién mudados" ya no aparece en la cuenta. La serie sigue en el proyecto "oct 28 - 11:40" (flow.google.com/project/4d92fc93-67fc-4d66-a049-9acf7f1ca55c), con la imagen de referencia "apartment 2" (versión con cajas apiladas). Vale y Andrés se describen con el texto fijo de arriba en cada prompt.

## Tomas generadas (para reutilizar)

| Capítulo | Archivo | Qué muestra |
| --- | --- | --- |
| 1 | `parte-01/tomas/t1-puerta.mp4` | Mano con llaves abre la puerta; a los 6 s se prende la luz de la sala con cajas |
| 1 | `parte-01/tomas/t2-pizza-piso.mp4` | Vale y Andrés de espaldas en el piso comiendo pizza frente a la ventana; ella recuesta la cabeza (5–7 s). Los 2 primeros segundos traen esquinas redondeadas: no usar |
| 1 | `parte-01/tomas/t3-celulares.mp4` | Celulares en el piso junto a la pizza; las manos los toman (3–5 s); Vale baja el de Andrés y queda boca abajo (6–8 s) |
| 1 | `parte-01/tomas/t5-manos.mp4` | Manos que se entrelazan sobre la pizza con una vela (3–7 s) |
| 1 | `parte-01/tomas/t6-carta.mp4` | Por encima del hombro de Andrés: Vale de lado con pizza y una carta en blanco |

| 2 | `parte-02/tomas/n1-solo-sofa.mp4` | Andrés solo en el borde del sofá, de espaldas, frente a la ventana (0–2 s con esquinas redondeadas) |
| 2 | `parte-02/tomas/n2-reloj.mp4` | Manos de Andrés en las rodillas, nervioso con el reloj |
| 2 | `parte-02/tomas/n3-mano-vale.mp4` | La mano de Vale (anillo) se posa sobre la de Andrés en el brazo del sofá (2–7 s); usar zoom ≥1,08 por un borde negro |
| 2 | `parte-02/tomas/n4-ventana.mp4` | Andrés de pie frente a la ventana con lluvia, respira |
| 2 | `parte-02/tomas/n5-manos-sofa.mp4` | Vale y Andrés de espaldas en el sofá (0–3,5 s); a los 4 s ella gira la cabeza (no usar); 5–8 s manos entrelazadas con vela |

| 3 | `parte-03/tomas/m1-vale-cojin.mp4` | Vale sola en el sofá abrazando un cojín, de espaldas |
| 3 | `parte-03/tomas/m2-anillo.mp4` | Manos de Vale dándole vueltas al anillo |
| 3 | `parte-03/tomas/m3-caricia.mp4` | Andrés le acaricia el pelo; 0–3 s se ve su perfil (usar 4–8 s) |
| 3 | `parte-03/tomas/m4-risa.mp4` | Ella recostada en su hombro; a los 4–5 s se ve el perfil de Vale (no usar) |
| 3 | `parte-03/tomas/m5-citofono.mp4` | Mano de Andrés contesta el citófono; voz del portero a los 4–6,5 s |

Video final de la Parte 3: `parte-03/recien-mudados-parte-03.mp4` (40 s), montaje `parte-03/build_p3.py`.

Video final de la Parte 2: `parte-02/recien-mudados-parte-02.mp4` (36 s), montaje `parte-02/build_p2.py`. Voz de Andrés "Andrés - XperienceLove" acelerada ×1,1; la frase de Vale con "Vale - XperienceLove".

Video final de la Parte 1: `parte-01/recien-mudados-parte-01.mp4` (37 s). Montaje: `parte-01/build_p1.py` (para cada parte nueva se copia y se cambian SHOTS, VOICE y SUBS).

**Voz y música usadas**: narración "Daniela - Vendedora" en bloques cortos sin etiquetas de pausa (cada [short pause] suma ~0,5 s); Vale con sus frases en un solo audio separado por [long pause] y recortado en el montaje. Música de fondo: `musica-tema.mp3` (Playful Heart), al 30 % con ducking. El ambiente de las tomas de Flow va al 35 %.
