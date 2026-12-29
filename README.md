# ANGABAVE · Quiniela NFL 2026

Portal de la quiniela. Lee el Excel semanal de picks, jala los marcadores
reales de ESPN, calcula las tablas y los premios, y publica todo como un sitio
estático y como una imagen lista para WhatsApp.

El trabajo semanal se reduce a cargar la hoja, y lo hace el organizador con su
enlace. Lo demás corre solo: GitHub Actions recalcula cada dos minutos durante
los partidos.

Versión **alfa v0.44.0** (29 dic 2026). El historial está en [CHANGELOG.md](CHANGELOG.md).

## Instalación

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Requiere Python 3.11 o superior. No hay base de datos ni servidor: todo vive en
archivos dentro del repo.

## Uso

```bash
python cli.py actualizar --semana 2            # jala marcadores y regenera docs/
python cli.py actualizar --semana 2 --sin-red  # solo usa el caché, no toca la red
python cli.py tabla --semana 2                 # tabla de la semana en la terminal
python cli.py general                          # tabla acumulada en la terminal
python cli.py escenarios --participante "Angel D Luffy"
python cli.py validar --semana 2               # solo revisa el archivo, no calcula
python cli.py importar ~/Downloads/"Quiniela 3.pdf"   # lo revisa todo y lo guarda
python cli.py importar archivo.xlsx --solo-revisar    # revisa todo sin guardar nada
python cli.py proximo                          # segundos al próximo partido
```

Si omites `--semana`, se usa la última semana con archivo de picks. `proximo`
existe para el workflow **Directo**, que lo consulta para saber si ponerse a
trabajar, esperar o detenerse.

### Flujo semanal

Lo normal es que **el organizador cargue la semana él mismo** con su enlace
personal (ver **Carga por enlace**, abajo): lo abre en el teléfono, elige el
archivo y en uno o dos minutos está publicado, o la página le dice qué
corregir. No necesita cuenta de nada, y nadie tiene que tocar la terminal.

Desde la Mac se hace con la misma revisión:

```bash
cd ~/NFL/quiniela-nfl
python cli.py importar ~/Downloads/"Quiniela 3.pdf"   # Excel o PDF, da igual
git add data && git commit -m "Semana 3" && git push
```

El push dispara el workflow solo. De ahí en adelante no hay que hacer nada más
en toda la semana: durante los partidos el sitio se recalcula cada dos minutos.

**La semana puede llegar en partes.** El organizador manda la hoja del jueves
aparte, porque esa tanda cierra el miércoles y la del domingo el sábado. Esa
hoja se importa igual —un solo partido y la rejilla centrada, el lector la
reconoce— y la semana se publica a medias: el encabezado dice "1 de 16", no se
corona ganador, y la sección Picks sigue ofreciendo los partidos que faltan.
Lo demás se carga igual, cuando llegue y en las partes que sea. La hoja
completa reemplaza la semana. Una hoja parcial **suma**: agrega los partidos
que falten, corrige los que repite si no han empezado y conserva los que no
trae. O sea que se puede mandar el jueves el miércoles, el resto el sábado, y
si a alguna hoja se le olvidó un partido, después solo ese.

Si el cron de GitHub no arranca el directo —pasa, ver **Automatización**—, se
lanza a mano:

```bash
gh workflow run directo.yml --repo <cuenta>/<repo> -f minutos=300 -f cada=120
```

## El archivo de picks

Se acepta **Excel o PDF**. El organizador arma la quiniela en Excel pero suele
repartir el PDF exportado: ese PDF conserva la capa de texto, así que se lee la
rejilla exacta sin OCR ni transcribir a mano. Hay una prueba que verifica que
los dos formatos producen exactamente los mismos picks.

Para guardarlo con el nombre que espera el proyecto:

```bash
python cli.py importar ~/Downloads/"Quiniela 3.pdf"
```

Formato esperado, que es el que ya usa el organizador:

| | B | C | … | Q | R |
|---|---|---|---|---|---|
| **1** | Lions | Panthers | … | Giants | |
| **2** | Bills | Falcons | … | Rams | Aciertos Totales |
| **3** | Ismael Reyna | Bills | … | Rams | 12 |

* Fila de visitantes y, justo debajo, la de locales. Cada columna es un partido.
* La columna A trae el nombre del participante; en el encabezado dice "Semana N".
* La última columna, **"Aciertos Totales", se ignora por completo**: viene
  precargada con valores incorrectos y es justo el problema que este proyecto
  resuelve.

El lector es tolerante con la posición exacta de las filas y con columnas
separadoras vacías, pero truena ruidosamente si encuentra:

* un participante con más o menos picks que partidos,
* un pick que no corresponde a ninguno de los dos equipos de ese partido,
* un nombre de participante duplicado,
* un equipo que aparece en dos partidos de la misma semana,
* un desacuerdo entre el nombre del archivo y la "Semana N" de adentro.

Los espacios sobrantes y los acentos inconsistentes sí se corrigen solos, y el
log dice cuáles se tocaron. Para la tabla general, "Angél" y "Angel" son la
misma persona.

## Premios

| Concepto | Monto | Cuándo |
|---|---|---|
| Premio semanal | $5,200 | Cada semana, **solo para el 1er lugar** |
| Acumulado semanal | $1,400 | Se aparta cada semana |
| Bolsa final | $25,200 | 18 semanas × $1,400, **al terminar la temporada** |

La bolsa final **no se toca durante la temporada**: se entrega cuando cierran
las 18 semanas, repartida entre los tres primeros de la general.

| Lugar | % | Monto |
|---|---|---|
| 1º | 70 % | $17,640 |
| 2º | 20 % | $5,040 |
| 3º | 10 % | $2,520 |

**Empates.** Si varias personas comparten un lugar, se suman los porcentajes de
los lugares que ocupan entre todas y se divide en partes iguales. Dos en primer
lugar se reparten el 70 % más el 20 % (45 % cada una) y quien sigue queda
tercero con su 10 %. Con un primero solo y cinco empatados en segundo, el 2º y
el 3º se juntan y se dividen entre los cinco. Del 4º lugar en adelante no hay
premio. El premio semanal se divide igual entre los ganadores de esa semana.

El sitio lo explica en Premios ("Cómo se gana", con ejemplos y montos que salen
de la misma función del reparto) y muestra **la rebanada del pastel**: quién se
llevaría algo si la temporada terminara hoy, marcado como provisional. El
reparto oficial queda hasta que cierran las 18 semanas. En el podio, la medalla
sale del lugar (oro 1º, plata 2º, bronce 3º) y no del escalón: un escalón en 7º
por empates arriba no lleva medalla.

Los montos viven en `quiniela/scoring.py` (`PREMIO_SEMANAL`,
`ACUMULADO_SEMANAL`, `SEMANAS_TEMPORADA`, `REPARTO_FINAL`).

## Carga por enlace

Para quien carga la semana sin cuenta de GitHub. Cada persona tiene **su
propio enlace**, y solo quien tiene el enlace puede cargar:

```
https://vegeeks.github.io/angabave/cargar.html#k=<llave>
```

Lo abre, elige el archivo tal como lo reparte (Excel o PDF, la semana completa
o una tanda) y lo sube. La página espera la revisión y le dice cómo quedó: lo
que cambió, o qué corregir. Si cierra la página, al volver a abrir su enlace ve
el resultado de su última carga.

```bash
python3 herramientas/llaves.py nueva "Organizador"   # imprime su enlace, solo esa vez
python3 herramientas/llaves.py lista                 # quién tiene enlace
python3 herramientas/llaves.py quitar "Organizador"  # su enlace deja de servir
```

Anular un enlace surte efecto en segundos (medido: 1 s).

**Cómo funciona.** El portal no tiene servidor, así que el archivo lo recibe
una función de Supabase, `angabave-carga`, que vive en el mismo proyecto que la
app pero como pieza aparte: su propia cubeta privada (`angabave-cargas`), sus
propios secretos (`ANGABAVE_*`) y ninguna tabla. La función comprueba la llave,
guarda el archivo y le pide a GitHub que corra `cargar.yml`, que baja el
archivo, lo revisa con `quiniela/carga.py` —la misma puerta de siempre—, lo
publica y le devuelve el resultado a la función, que es lo que ve la página.

**Qué protege a quién.**

* **La llave es el enlace.** Tiene 256 bits al azar y va después del `#`, que el
  navegador nunca manda al servidor del portal ni a la vista previa de
  WhatsApp. No se guarda en ningún lado: en `data/llaves_de_carga.json` y en
  Supabase queda solo su huella SHA-256. Por eso `nueva` la muestra una sola
  vez. **Hay que mandarla por privado**: quien la tenga puede cargar.
* **Si un enlace se filtra**, `quitar` lo anula sin afectar a los demás. Lo peor
  que alguien podría hacer con él es cargar una hoja que pase toda la revisión:
  nunca cambiar un partido que ya empezó, ni saltarse semanas, ni meter
  partidos que no existen. Cada carga queda en el historial de git con el
  nombre del enlace que la hizo, y se puede deshacer.
* **La función solo revisa lo mínimo** (quién llama, tamaño, que sea Excel o PDF
  de verdad) y deja pasar como mucho 12 cargas por hora por enlace. Lo demás lo
  decide el workflow, para que no haya dos revisiones que se desalineen.
* **La página solo puede hablar con la función** (política de contenido), no
  aparece en buscadores, no manda de dónde viene y pinta todo como texto.
* **La función y el workflow comparten un secreto**, `ANGABAVE_SECRETO`, que
  solo existe en el camino del enlace: un hilo de Issues, que puede abrir
  cualquiera, nunca lo tiene a mano.
* **Para pedirle a GitHub que corra la revisión**, la función usa un token que
  solo puede correr workflows de este repo (`ANGABAVE_GITHUB`). No puede tocar
  el código ni los datos.

**Configuración, una sola vez.** El token lo crea Angel con este formulario de
GitHub, que ya viene lleno (nombre, dueño, un año de vigencia y solo Actions:
Read and write):

<https://github.com/settings/personal-access-tokens/new?name=Carga+ANGABAVE&description=Solo+corre+el+workflow+de+carga+de+Vegeeks%2Fangabave&target_name=Vegeeks&expires_in=366&actions=write>

Lo único que GitHub no deja prellenar es el repo: en *Repository access* se
elige **Only select repositories** → `angabave`. Luego:

```bash
python3 herramientas/llaves.py token   # lo pide sin mostrarlo y comprueba que sirva
```

La comprobación es una escritura inofensiva (habilitar el workflow de carga, que
ya está habilitado): si el token solo pudiera leer, truena ahí y no el día que
el organizador suba la quiniela.

Cuando el token venza, se genera otro y se vuelve a correr ese comando. Si la
función cambia: `supabase functions deploy angabave-carga --project-ref
hxaajhsizdnlismnelqu --no-verify-jwt --use-api`. Sus pruebas:
`deno test --allow-env supabase/functions/angabave-carga/`.

## Carga desde GitHub

Para quien sí tiene cuenta de GitHub (hoy, Angel) hay además una forma en
Issues. Pasa por la misma revisión que el enlace:

<https://github.com/Vegeeks/angabave/issues/new?template=cargar-semana.yml>

Abre el enlace (desde el teléfono sirve), adjunta el archivo tal como lo
reparte y lo manda. El workflow `cargar.yml` lo revisa, lo publica y le contesta
en el mismo hilo en uno o dos minutos: o quedó publicado, con lo que cambió, o
qué hay que corregir. Luego cierra el hilo, que queda como constancia.

**Quién puede.** Solo las cuentas de `data/cargadores.json`, comparadas por su
número de cuenta, que no cambia aunque la persona cambie su usuario ni lo puede
reclamar otro. Para agregar a alguien:

```bash
gh api users/USUARIO --jq .id    # y se agrega a data/cargadores.json con ese id
```

A cualquier otra cuenta se le contesta que no está autorizada y no se toca nada.
La cuenta no necesita permisos sobre el repo: nunca escribe en él, solo abre un
hilo.

**Qué se revisa** (todo en `quiniela/carga.py`, la misma puerta que usa
`importar` en la Mac):

1. Que el archivo sea Excel o PDF de verdad: de tamaño razonable, sin
   contraseña, que no sea un `.xls` viejo ni un zip hecho para reventar.
2. Lo del lector: equipos válidos, nadie repetido, un pick por partido y de uno
   de los dos equipos de ese partido, y nombres que sean nombres (letras,
   números y pocos signos, 40 caracteres como máximo; nada que pueda colar
   código en la página ni una fórmula en el Excel).
3. La semana: manda la celda "Semana N"; el nombre del archivo solo avisa si no
   coincide.
4. Que no se salte una semana.
5. Que cada partido exista esa semana en el calendario de la NFL, con local y
   visitante en su lugar (si viene al revés, lo dice).
6. Cómo encaja con lo que ya estaba: semana nueva, la semana entera otra vez
   (reemplaza), o una hoja parcial que suma: agrega los partidos que falten,
   corrige los que repite y conserva los que no trae. Para sumar, los
   participantes tienen que ser los mismos; si no, dice quién sobra o falta.
7. Que no cambie, aparezca ni desaparezca ningún pick de un partido que ya
   empezó. Se compara contra lo publicado y además contra los sellos.

Además avisa, sin rechazar, de nombres nuevos, de quien estaba la semana
anterior y no viene, y de nombres sospechosamente parecidos a otros.

Si todo cuadra, escribe la semana en la rejilla de siempre, la vuelve a leer
para comprobar que dice lo mismo, la pone en `data/picks/Semana_NN.xlsx` (una
sola por semana: si había PDF, lo quita), la sella, regenera el sitio y lo
publica. Si hay partido en las próximas 12 horas, despierta también al
directo. Si algo falla en cualquier punto, no se publica nada y el hilo lo dice.

**Del lado de la seguridad**, el texto del hilo nunca se pega en un comando:
Python lo lee del archivo del evento (`quiniela/buzon.py`) y solo toma el número
de cuenta y el enlace del adjunto, que tiene que ser uno solo y de GitHub. La
descarga sigue las redirecciones a mano, revisando que cada una se quede en los
servidores de GitHub, y se corta si pasa de 10 MB. Hay pruebas que fallan si
un workflow vuelve a meter texto de un hilo en la terminal.

Si el repo se vuelve privado, los adjuntos dejan de poder bajarse sin sesión y
esta descarga habría que cambiarla.

## Que nadie toque los picks

Los picks viven en el repo y solo cambian con un `git push` autenticado: el
sitio publicado es de solo lectura, no hay formulario ni endpoint que reciba
nada. Pero queda un riesgo real, y es que alguien con acceso edite los picks
**después** de que empezaron los partidos.

Para eso están los sellos. **El sello es por partido, no por semana**: en cuanto
arranca un partido se guarda en `data/sellos.json` la huella SHA-256 de los picks
de *ese* partido. Si más adelante alguno cambia o desaparece, el cálculo truena
diciendo cuál y no publica nada.

Va por partido y no por jornada porque la quiniela cierra por tandas: con el
jueves ya jugado, los picks del domingo se siguen recibiendo hasta el sábado a
las 23:59, y la segunda hoja de la semana tiene que poder entrar. Lo que queda
prohibido es exactamente lo que importa: cambiar el pick de un partido que ya se
jugó.

Los sellos los sube cada workflow junto con el sitio. Hasta la v0.15.0 no se
subían: se calculaban en la nube y se perdían al terminar, así que solo valían
los que se sellaban desde la Mac. Por eso la carga, además de los sellos,
compara cada partido ya empezado contra lo publicado.

Como el sello vive en el repo, cualquier cambio queda además en el historial de
git con fecha y autor.

## Cuándo aparece cada cosa

El sitio calla lo que todavía no significa nada:

| Qué | Aparece cuando | Constante |
|---|---|---|
| Podio de la general | 16 partidos cerrados en la temporada | `UMBRAL_PODIO` |
| Ganador de la semana | 8 partidos cerrados de esa semana | `UMBRAL_SEMANA` |
| Reparto final oficial | Cierran las 18 semanas (antes, "si terminara hoy") | `SEMANAS_TEMPORADA` |

Y cuando hay muchos empatados no enlista a todos: dice cuántos son. Los
nombres sí se escriben cuando el resultado ya es oficial y hay dinero de por
medio (`MAXIMO_NOMBRES` en `quiniela/render_html.py`).

## De dónde sale cada cosa

* **Los enfrentamientos** salen del archivo del organizador: su quiniela manda.
* **Marcadores, horarios y el cierre de cada partido** salen de la API pública
  de ESPN. Cada semana se cotejan contra el archivo: si trae un partido que no
  existe en el calendario de esa semana, el cálculo truena.
* **El orden es el de la NFL**, por hora de inicio, que no coincide ni con el
  del Excel ni con el que devuelve ESPN. Se fija en un solo lugar
  (`_orden_nfl`) y los partidos a la misma hora conservan el orden del archivo.

## Cómo se cuenta

El único número que se publica son los **aciertos**: partidos ya cerrados en
los que el participante le atinó al ganador. No hay columna de proyección.

Durante los juegos, junto al número aparece una marca como `+5`: son los
partidos en curso que esa persona va ganando ahora mismo. Sirve para seguir la
tarde, no cuenta para nada y desaparece cuando el partido cierra.

Un partido cuenta como cerrado solo cuando ESPN lo marca como completado. El
reloj en ceros no basta: hay partidos con el reloj agotado que siguen abiertos.

**Empates.** En la NFL existen. Si un partido termina empatado, nadie acierta:
cuenta como error para todos los que lo pronosticaron. Por eso `firme + errores`
siempre es igual al número de partidos cerrados.

**Posiciones.** La posición la decide **solo** el número de aciertos, que es
el que se publica: nadie queda arriba de nadie por un número que no se ve. Los
empatados comparten posición; si tres personas empatan en el primer lugar, las
tres son 1 y la siguiente es 4. Dentro de un empate, quien va ganando más
partidos en curso aparece primero, pero comparte la misma posición.

## Escenarios

```bash
python cli.py escenarios --participante "Angel D Luffy"
```

Enumera por fuerza bruta las 2^n combinaciones de los partidos que faltan (con
16 abiertos son 65,536) y dice en cuántas el participante gana solo, empata o
pierde, más qué partidos son indispensables para él.

Los empates no se enumeran: se asume que cada partido pendiente lo gana uno de
los dos equipos. Es una guía, no una promesa.

Si alguien tiene picks idénticos a los tuyos, tu "gana solo" será 0 por
definición: nunca puedes quedar estrictamente arriba de tu gemelo.

## Caché de marcadores

Los resultados se guardan en `data/resultados/semana_NN.json`. Una vez que un
partido está cerrado no se vuelve a consultar.

El endpoint de ESPN entrega la semana completa, no partido por partido, así que
la regla se implementa así: si el caché existe y **todos** sus partidos están
cerrados, no se toca la red; si alguno sigue abierto, se hace **una** petición y
los cerrados se conservan tal cual estaban en el caché, aunque la API cambie de
opinión.

Ese JSON se versiona en el repo. Es lo que permite que `--sin-red` y la tabla
general funcionen sin conexión.

## Correcciones manuales

Cuando la API se equivoca, `data/overrides.json` manda:

```json
{
  "2": {
    "Giants@Rams": "Rams"
  }
}
```

La llave es el número de semana; adentro, `Visitante@Local` apuntando al equipo
que ganó. Un `null` en lugar del equipo fuerza un empate.

Los overrides ganan siempre sobre la API, se aplican al vuelo (no se escriben en
el caché, para poder corregirlos sin invalidarlo) y el log dice claramente
cuáles se aplicaron y qué decía la API.

## El sitio

`docs/index.html` es **un solo archivo**: HTML, CSS, JavaScript, la tipografía
y la temporada entera en JSON, todo adentro. No hay servidor ni CDN de terceros: ya abierta, la
página solo consulta su `version.json` y los marcadores de ESPN. Se regenera completo en
cada corrida.

Qué trae:

* **Hoy**, la portada, se acomoda al momento de la semana con 2 a 4 tarjetas,
  nunca más:
  * Con partidos, los del día en una sola tarjeta (en vivo con el cuarto y el
    reloj, más tarde, terminados).
  * En tiempo de picks, una invitación a la sección Picks con su cuenta
    regresiva. Entre el martes y el jueves, quién ganó la semana anterior.
  * El domingo en la noche, los resultados del día y quién va ganando.
  * Los picks de la semana siguiente no desplazan a la que se está jugando
    hasta 36 horas antes de cerrar.
  * Un día sin partidos dice "Hoy no hay partidos ni eventos" (o, si ese día
    cierran picks, a qué hora) y cuál es el próximo.
* **Tu barra**: quien elige su nombre ve arriba, en todas las secciones, sus
  aciertos, su porcentaje y su lugar en la semana y en la temporada, al minuto.
  En vivo dice cuántos de sus partidos en juego va ganando.
* **Podio** con los tres primeros escalones y el premio de cada uno. Agrupa a
  los empatados, así que aguanta igual "31 empatados en primero" que un líder
  solitario en diciembre. No aparece hasta que se cierren `UMBRAL_PODIO`
  partidos (16 por defecto): con tres juegos todos van empatados y un podio ahí
  no dice nada.
* **Premios**: la bolsa, cómo se gana (cada semana, al final y con empates,
  con ejemplos), la rebanada del pastel si la temporada terminara hoy (con tu
  parte o cuánto te falta) y el ganador de cada semana con su monto.
* **Ganador de la semana** arriba de cada semana, con trofeo y confeti cuando
  la semana ya cerró. Mientras sigue abierta dice quién va ganando y cuánto
  hay en juego.
* **Movimiento**: cada fila de la general muestra cuántos lugares subió o
  bajó respecto a la semana anterior.
* **Partidos ordenados por lo que falta**: "En vivo", "Por jugarse" y "Ya
  jugados", este del más reciente al más viejo, agrupados por horario. Un
  partido cambia de grupo en cuanto ESPN dice que empezó o terminó, aunque el
  conteo oficial todavía no lo cierre. El de tu equipo se adelanta mientras no
  termine.
* **Los empatados se despliegan**: donde dice "N empatados" se ve la lista con
  un toque.
* **Navegación de app**: Hoy, Picks, Semana, General y Premios, abajo en el
  teléfono y arriba en computadora.
  * Semana siempre abre en la que se está jugando; las demás se eligen con
    flechas o en una hoja con todas, que dice cómo quedó cada una y cuántos
    llevas tú.
  * Jugadores (fichas y duelo) cuelga de General.
  * En computadora, Hoy va a dos columnas.
* **Picks** es la única puerta para armar los tuyos. Se acomoda a la semana en
  curso: lo abierto con su cuenta regresiva arriba, y abajo lo que el
  organizador registró a tu nombre.
* **Marcador y jugada en vivo**: el navegador consulta ESPN cada 20 segundos con
  un partido corriendo y una vez por minuto sin ninguno, solo con la pestaña al
  frente. Muestra el cuarto y el reloj, quién trae el balón y la oportunidad
  ("3.ª y gol en CIN 4", "Zona roja"); en la hoja del partido, la serie, la
  última jugada en español, los tiempos fuera y la probabilidad de ganar que da
  ESPN. Dice qué tan fresco está el dato y, si se cae la señal, lo avisa con un
  botón para reintentar. Antes de la patada no pinta marcador (ESPN manda "0").
  Esa capa nunca cierra un partido ni cambia el conteo oficial —eso lo decide
  CI—, así que un error de la API no puede producir una tabla equivocada; si
  falla, se ve lo último publicado.
* **Domingo de emociones**: "Qué pasa si…" cuando falta uno o dos partidos,
  "Ganaste la semana" y "Semana perfecta" al cerrar, y un cintillo cuando tu
  pick anota, pasa adelante o termina. Es proyección: los montos salen de Python.
* **Tu avance**: en Semana, el campo del encabezado pone tu balón en la yarda que
  toca según tus aciertos contra los del primer lugar. Solo quien gana una
  semana ya oficial mete touchdown.
* **La General dice qué tan lejos está el dinero**: tu distancia a la punta, una
  gráfica con cada uno de los 34 y la línea desde donde se cobraría hoy.
* **Fiestas**: temas por fecha que entran y se van solos, comparados con el reloj
  del teléfono (`_fiestas` en `quiniela/render_html.py`): Acción de Gracias y
  navidad, esta con la General como regalos y la serie de focos con los colores
  de tu equipo. `?fiesta=navidad` o `?fiesta=accion-de-gracias` las fuerza para
  verlas, menos en la recta final, que no las trae.
* **La recta final**: desde el 26 de diciembre, con la semana 16 en la mesa, la
  página sale de atardecer (`es_recta_final`). Lo decide Python al generarla,
  porque cambia hasta los colores (`tema_ocaso`), y se queda así hasta la
  temporada siguiente. El cielo está en `quiniela/ocaso.py`; el sol baja con cada
  partido que se juega.
* **Tu temporada** (`#temporada` o `#temporada/Nombre`): lugar semana por semana,
  lo ganado, rachas, equipo, gemelo y opuesto de cada quien, con su anillo y su
  imagen para compartir. Aparece con cuatro semanas cerradas. Mientras falten
  partidos todo dice "hasta ahora"; "Campeones", a secas, solo con las 18 cerradas.
* **Jugadores**: buscador entre los 34 y un duelo para comparar a dos. La
  ficha de cada quien cruza los picks de todos: promedio, a cuántos está del
  líder, porcentaje de acierto, su equipo consentido con su récord y cuántas
  veces fue contra la mayoría de la quiniela (y cuántas le salió).
* **Un campo de noche**: arriba, una cancha en perspectiva dibujada en SVG
  (`quiniela/campo.py`), con tu nombre o tu equipo pintado en la zona de
  anotación; un toque cambia de uno a otro. Las letras salen doradas si tu equipo
  ganó su último partido, huecas si perdió, y si está jugando el campo enseña el
  marcador. De la línea amarilla para abajo, superficies lisas y opacas; de
  cristal quedan solo las barras.
* **Modo equipo**: eliges tu equipo y el portal entero se viste de sus colores
  —fondo, campo, superficies, bordes y luces— con los de casa o los de visita
  según dónde juegue esa semana, y su partido encabeza la lista.
* **Legible en los 65 temas** (el del campo y 64 de equipo), por construcción:
  cada texto se mide contra lo más claro que le puede quedar detrás —el campo
  bajo las luces, el vidrio encima, los paneles y la fila resaltada— y se
  aclara hasta cumplir 7:1 el principal, 4.5:1 el secundario y 3:1 el tenue y
  los colores de acierto, fallo, en vivo y oro. Con los colores de visita muy
  claros, el tinte se baja hasta que todo cumple. `tests/test_temas.py` lo
  revisa tema por tema.
* **Se queda donde estabas**: al recargar vuelve a la misma vista, pestaña y
  altura de la página. Si la recarga la hizo la página, además te devuelve tu
  búsqueda, a quién elegiste en una lista y lo que tenías desplegado.
* **Se guarda como app**: al agregarlo a la pantalla de inicio en iPhone o
  Android usa el logo propio, abre a pantalla completa y ya sabe quién eres. Un
  enlace reenviado nunca cambia la identidad de nadie.
* **Enlaces directos**: `#s9/tabla`, `#s9/partidos` o `#s9/Bills@Vikings` abren
  justo eso, y se comparten con un botón.
* **Abre sin señal**: el teléfono guarda la última copia completa (`docs/sw.js`).
  Siempre se intenta primero la red; si no entrega la página en 3.5 segundos se
  abre la copia, con el aviso de qué hora es. Nunca abre algo más viejo que la
  copia ni guarda una página cortada.
* **Tipografía propia** incrustada (Oswald recortada, 8 KB) para marcadores,
  cifras y rótulos. Ver `quiniela/tipografia/LEEME.md`.
* **El marcador avisa cuando cambia** en vivo, y las cifras cuentan al entrar.
* **Elegir tu nombre es de un toque**: la invitación abre directo la lista del
  teléfono. Se puede cerrar y elegir después desde el botón del encabezado.
* **Logo propio**: una A cruzada por la línea amarilla de primera y diez, y la
  palabra ANGABAVE dibujada, sin depender de la letra de cada teléfono. Su
  geometría vive en `quiniela/marca.py` y de ahí salen el encabezado, el ícono de
  la pestaña, la imagen de picks, las imágenes para compartir y los iconos de la app.
* **Modo jugador**: en el encabezado eliges tu nombre y el sitio se vuelve
  tuyo. Cada partido de la semana se pinta según tu pick —verde si vas
  ganando, rojo si vas perdiendo, gris si no empieza— con un resumen de
  cuántos llevas, cuántos fallaste, cuántos vas ganando y cuántos faltan. Tu
  fila queda resaltada en las tablas. El nombre se guarda en el navegador, así
  que solo se elige una vez por teléfono.
* Dentro de cada semana: **Tabla**, **Partidos** con marcador en vivo,
  **Quién le fue a quién** y **Escenarios**.
* **Quién le fue a quién** se ve de dos formas: el reparto de cada partido, con
  una barra que muestra cómo se dividió la quiniela y los nombres de cada lado
  en verde o rojo según cómo salió; o la boleta completa de una persona, con
  palomita y tache partido por partido. Un toque en un equipo deja solo a
  quienes le fueron ("PIT 7 · Todos 34 · 27 CIN").
* **Escenarios** ordena a los que todavía pueden ganar la semana, agrupa a los
  que están en la misma situación y dice en una línea qué les hace falta:
  "Necesita que gane Giants", "Ya aseguraron el primer lugar, compartido". Tu
  fila te habla de tú.
* Mientras haya partidos sin repartir, la sección **Picks** tiene el
  **generador de picks**: cada quien elige los suyos, el sitio arma una imagen membretada y la comparte o la
  descarga para mandarla a `quinielanfl@hotmail.com`. Cada tanda muestra hasta
  cuándo se reciben —las 23:59 del día anterior a su primer partido— y lo
  elegido se guarda en el navegador mientras tanto. El sitio no sube ni
  registra nada: la tabla la sigue armando el organizador.
* **Recordármelo** agrega al calendario un evento por cada tanda abierta, con
  avisos 3 horas y 1 hora antes (`docs/recordatorio-sN.ics`). Cuando el
  organizador carga la hoja, Picks dice "Ya quedaron registrados tus picks" y,
  si algo no coincide con la imagen que generaste en ese teléfono, te lo muestra
  solo a ti.
* **Mi semana**: al cerrar una semana, una imagen con tus aciertos, tu lugar y lo
  que ganaste, lista para compartir.

Todo es responsivo y está pensado primero para el teléfono; se probó desde 320
px. Las animaciones se apagan solas si el dispositivo pide movimiento reducido.

**No se queda con copias viejas, y no recarga por gusto.** Pages cachea el HTML
diez minutos y esa cabecera no se puede cambiar. Por eso se publica
`docs/version.json`: la página lo consulta cada 90 segundos y se recarga solo si
cambió su **firma**, es decir, si hay algo nuevo de verdad: cerró un partido,
llegó una hoja, se movió un horario o salió una versión. Si la persona está
escribiendo, tiene una hoja abierta o acaba de tocar algo, se espera a la
siguiente revisión.

**Se publica solo lo que cambia.** El marcador de un partido en curso lo pide
cada navegador a ESPN, así que no cuenta como novedad. Mientras se juega y no
hay nada nuevo, cada 20 minutos se reescribe solo `version.json`: es el latido
que le dice a la página que el cálculo sigue vivo.

**Los partidos sin hora se dicen así.** Mientras la NFL no fija la hora, ESPN
trae las 00:00 del este del día probable, que en CDMX parece sábado a las 23:00.
Ese relleno no se muestra ni se usa para nada: el partido dice "Hora por
definir", va al final de la semana y entra en la tanda de su día. Si ninguno de
la tanda tiene hora, su cierre sale "(por confirmar)".

`docs/tabla.png` es la general como imagen de 1080 px de ancho: negro plano, la
línea amarilla, la medalla solo para quien cobra y una franja con el ganador. Con
más de 18 participantes se parte en dos columnas para que quede casi cuadrada y se
lea en WhatsApp sin abrirla. `docs/portada.png` (1200 × 630) es lo que se ve al
compartir el enlace: quién va primero y cómo va la semana, con todo el texto en el
cuadrado central porque hay chats que la recortan. El texto que la acompaña
(`og:description`) dice lo mismo. Salen con Arial en la Mac y con Liberation, que
mide igual, en el runner.

Las horas se muestran en horario de Ciudad de México, que está fijo en UTC-6
todo el año desde que México eliminó el horario de verano en 2022.

## Automatización

Dos workflows calculan y publican, porque el cron de GitHub no es de fiar: llega
de 2 a 5 horas tarde y GitHub avisa que descarta corridas programadas cuando hay
carga. Otros dos cuidan: `cargar.yml` (ver **Carga por enlace**) y `pruebas.yml`.

**`directo.yml`** es el que trabaja durante los partidos. Se despierta cada seis
horas, todos los días, porque la NFL también juega miércoles, viernes y sábados.
Primero le pregunta a ESPN si cambió algo. Si el próximo partido está a más de
12 horas se detiene, y eso es un minuto de trabajo. Si está cerca, duerme hasta
cinco minutos antes y recalcula cada 2 minutos mientras haya un partido en curso;
entre partidos vuelve a dormir. Un job dura 6 horas como máximo, así que al
acabarse el tiempo lanza el siguiente eslabón. Cada vuelta arranca de lo que está
publicado, así que si subes un Excel nuevo o se corrige algo a media tarde, entra
sin reiniciar el directo. Para arrancarlo a mano:

```bash
gh workflow run directo.yml --repo <cuenta>/<repo> -f minutos=300 -f cada=120
```

**`actualizar.yml`** es el respaldo: corre cada 5 minutos en las ventanas de
jueves, domingo y lunes, cuando subes un Excel nuevo y cuando lo disparas a mano.

**`pruebas.yml`** corre las pruebas con cada cambio de código, en el mismo Python
con el que se publica (3.11). Si fallan las pruebas, la actualización o el
directo, se abre un aviso en Issues ("Falla en …"), uno por incidente.

Cada corrida recalcula y hace commit de `docs/`, `data/resultados/` y
`data/sellos.json` solo si algo cambió: sin novedad, ningún archivo se toca y no
hay commit ni publicación. Si otra corrida publicó mientras tanto, se
pone encima de lo publicado y **recalcula** antes de volver a intentar: nunca
reintenta con `reset --soft`, que volvía a subir los archivos viejos de esa
corrida y deshacía en silencio lo que la otra hubiera cambiado, incluidos los
picks. GitHub Pages está configurado para publicar **desde la rama**
(`main`, carpeta `/docs`), así que cada commit se ve en el sitio sin más pasos.
Si el script falla, el workflow falla en rojo: nunca publica una tabla vieja
como si fuera buena.

## Ver el sitio en local

```bash
.venv/bin/python -m http.server 8765 --directory docs
```

Y abrir <http://localhost:8765>. Abrir el archivo con doble clic también
funciona; el servidor solo evita que el navegador cachee la versión anterior.

**Hoy** cambia según el momento de la semana. Para revisarlo sin esperar al
domingo, `herramientas/momentos.py` arma copias del portal con reloj y ESPN de
mentira, a partir de la última semana cerrada: domingo temprano, en vivo,
domingo en la noche, martes después del cierre y fin de temporada. Para fotos de
varias pantallas de una vez está `herramientas/capturas.mjs`.

```bash
.venv/bin/python herramientas/momentos.py
python3 -m http.server 8766 --directory /tmp/angabave-momentos
```

Las tablas no se recalculan: sirven para ver el acomodo, no las cuentas. La
herramienta se niega a escribir dentro de `docs/`.

## Publicar

```bash
./crear_repo.sh
```

Crea el repositorio en GitHub, sube todo, enciende Pages y dispara la primera
publicación. Acepta dos argumentos: `./crear_repo.sh nombre-del-repo private`.

El sitio queda en `https://<tu-cuenta>.github.io/<nombre-del-repo>/`. Ese es el
enlace que se comparte al grupo. La imagen para WhatsApp queda en
`.../tabla.png`. Si cambias de dirección, actualiza `SITIO` en `quiniela/carga.py`:
de ahí sale la vista previa del enlace.

> En macOS, si `git` responde *"You have not agreed to the Xcode license"*,
> corre una sola vez:
> ```bash
> sudo xcodebuild -license accept
> ```

GitHub Pages gratis necesita repositorio **público**. En un repositorio público
quedan visibles los nombres de los participantes y sus picks.

## Crédito

El sitio va firmado por su desarrollador. El nombre de la quiniela, la firma y
la versión están en `quiniela/render_html.py`: `MARCA`, `DESARROLLADOR`,
`ETAPA` y `VERSION`.

## Pruebas

```bash
.venv/bin/python -m pytest
```

No hacen red: las respuestas de ESPN están guardadas como JSON en
`tests/fixtures/`.

## Estructura

```
quiniela/
  equipos.py       32 equipos + las 3 variantes de ESPN; normalizar()
  espn.py          cliente de marcadores, caché, overrides, tipo Partido, zona CDMX
  pdf.py           lee la capa de texto del PDF del organizador (sin OCR)
  picks.py         lee el archivo semanal (Excel o PDF) y sella los picks
  carga.py         la puerta de entrada: revisa todo, guarda y sella
  buzon.py         la forma "Cargar semana": quién la manda y qué adjuntó
  enlace.py        el lado del workflow de la carga por enlace
  scoring.py       tablas, escenarios, panorama, premios
  render_html.py   la página, los temas, el contraste y el orden de la NFL
  render_png.py    imágenes para WhatsApp e iconos de app
  campo.py         el campo en perspectiva y sus letras
  ocaso.py         el cielo de la recta final: sol, tribunas, torres y nubes
  temporada.py     lo de cada quien en la temporada y los reconocimientos
  anillos.py       los ocho anillos, dibujados en SVG
  marca.py         el logo: una sola geometría para SVG, favicon, canvas e iconos
  plantillas/      index.html.j2 (el portal), cargar.html.j2 (la página del
                   enlace), red.html.j2 (la prueba de conexión), sw.js.j2 (la
                   copia sin señal) y _rescate.html.j2 (si la página no abre);
                   ocaso.* y temporada.* se incluyen dentro del portal
  tipografia/      Oswald recortada (8 KB) + su licencia OFL
data/
  picks/           Semana_01.xlsx, Semana_02.xlsx… (una por semana)
  resultados/      semana_01.json — caché de marcadores (se versiona)
  overrides.json   correcciones manuales de ganadores
  sellos.json      huella SHA-256 de los picks de cada partido, al arrancar
  cargadores.json  cuentas de GitHub que pueden cargar semanas
  llaves_de_carga.json  quién tiene enlace de carga (solo huellas)
docs/              lo que se publica en GitHub Pages
  index.html       el portal entero, en un solo archivo
  cargar.html      la página del enlace de carga
  tabla.png        imagen para WhatsApp
  portada.png      vista previa al compartir el enlace
  version.json     sello de versión contra el caché de Pages, con la firma y el latido
  sw.js            guarda la última copia completa para abrir sin señal
  recordatorio-sN.ics  los cierres de la semana abierta, para el calendario
  red.html         la prueba de conexión
  icono-*.png      iconos para guardar el sitio como app
  manifest.webmanifest
.github/
  workflows/
    actualizar.yml cron cada 5 min en ventanas + push de picks + manual
    directo.yml    se despierta a diario, sigue la jornada y se encadena solo
    cargar.yml     revisa y publica lo que llega por el enlace o por la forma
    pruebas.yml    las pruebas en Python 3.11 con cada cambio de código
  ISSUE_TEMPLATE/
    cargar-semana.yml  la forma
supabase/functions/angabave-carga/   la función que recibe los archivos del enlace
herramientas/llaves.py               crea, lista y anula enlaces de carga
herramientas/momentos.py             el portal en otros momentos de la semana
herramientas/capturas.mjs            fotos de las pantallas, en teléfono y computadora
tests/             835 pruebas de Python y 13 de la función; ninguna toca la red
cli.py
crear_repo.sh      crea el repo en GitHub, sube y enciende Pages
```

## Qué se puede ajustar y dónde

| Qué | Constante | Dónde |
|---|---|---|
| Premio semanal, acumulado, reparto | `PREMIO_SEMANAL`, `ACUMULADO_SEMANAL`, `SEMANAS_TEMPORADA`, `REPARTO_FINAL` | `scoring.py` |
| Nombre de la quiniela y firma | `MARCA`, `DESARROLLADOR`, `ETAPA`, `VERSION` | `render_html.py` |
| Correo a donde se mandan los picks | `CORREO_ORGANIZADOR` | `render_html.py` |
| Hora de cierre de cada tanda | `HORA_CIERRE` | `render_html.py` |
| Cuándo aparece el podio | `UMBRAL_PODIO` (16 partidos cerrados) | `render_html.py` |
| Quién puede cargar semanas | la lista de cuentas | `data/cargadores.json` |
| Tamaño máximo de un archivo cargado | `TAMANO_MAXIMO` (10 MB) | `carga.py` |
| Largo máximo de un nombre | `LARGO_MAXIMO_NOMBRE` (40) | `picks.py` |
| Cuándo se proyecta el ganador semanal | `UMBRAL_SEMANA` (8 de esa semana) | `render_html.py` |
| Cuántos empatados se enlistan | `MAXIMO_NOMBRES`, `MAXIMO_NOMBRES_PODIO` | `render_html.py` |
| Cada cuánto consulta el navegador con un partido corriendo | `SEGUNDOS_VIVO` (20 s) | `render_html.py` |
| La copia sin señal: encenderla, cuánto espera a la red, su nombre | `TRABAJADOR`, `ESPERA_COPIA_MS` (3.5 s), `CAJA_COPIA` | `render_html.py` |
| Las fechas de las fiestas y los focos de cada equipo | `_fiestas`, `FOCOS_EQUIPO` | `render_html.py` |
| Desde cuándo va de atardecer y sus colores | `SEMANA_RECTA_FINAL` (16), `_DIA_RECTA_FINAL` (26 dic), `BASE_OCASO` | `render_html.py` |
| Hasta qué lugar llega cada anillo | `CORTES` (10, 19 y 27) | `temporada.py` |
| Cada cuánto se avisa que el cálculo sigue vivo | `MINUTOS_LATIDO` (20 min) | `render_html.py` |
| Cuándo se avisa que la tabla va vieja | `MINUTOS_REZAGO` (35 min) | `render_html.py` |
| Hasta cuándo se sigue un partido abierto | `MAXIMO_ABIERTO` (12 h) | `espn.py` |
| Qué partidos se siguen por adelantado | `VENTANA` (12 h) | `directo.yml` |
| Colores y contraste de los temas | `COLORES_EQUIPO`, `FUERZA_TEMA`, `CONTRASTE_MINIMO` | `render_html.py` |
| El campo, el cristal y las luces | `BASE_CAMPO`, `PINTURA_CAMPO`, `CAL_CAMPO`, `OPACIDAD_CRISTAL`, `LUZ_ESTADIO` | `render_html.py` |
| Timeout y reintentos de ESPN | `TIEMPO_ESPERA`, `MAX_REINTENTOS`, `ESPERA_BASE` | `espn.py` |

## Decisiones que conviene no deshacer

* **El orden de los partidos es el de la NFL**, por hora de inicio, y se fija en
  un solo lugar (`_orden_nfl`). Reordenarlos obliga a reordenar los picks de
  cada quien con ellos; si se despegan, el conteo queda mal y **no se ve**. Hay
  una prueba que lo verifica pick por pick.
* **Nada se publica si no hay novedad.** Lo decide la firma de `render_html.py`:
  cubre los datos oficiales y el código que los dibuja, y deja fuera la hora y los
  marcadores en curso. Con cada vuelta publicando, un jueves salieron 95 commits
  con 82 vacíos, 170 KB de imagen cada uno, y a cada teléfono se le recargaba la
  página. Si un dato nuevo tiene que verse, tiene que entrar en la firma.
* **El navegador nunca cierra un partido ni toca el conteo oficial.** La capa en
  vivo solo refresca marcadores de partidos que CI tiene abiertos. Así, un error
  de la API jamás puede producir una tabla equivocada.
* **La tipografía recortada solo se aplica a mayúsculas y cifras.** No tiene
  minúsculas: un nombre se partiría a media palabra.
* **Los empates no le dan acierto a nadie** y cuentan como error para todos.
* **La posición la decide solo el número de aciertos**, que es el que se
  publica. Nadie queda arriba de nadie por un número que no se ve.
* **`data/resultados/` se versiona.** Es lo que permite `--sin-red`, la tabla
  general sin conexión y que no se vuelvan a consultar partidos ya cerrados.
* **Solo hay una puerta para los picks**, `quiniela/carga.py`. La usan el
  comando `importar` y la forma de GitHub; si se abre un segundo camino, las
  revisiones terminan desalineándose.
* **Quien carga se identifica por su número de cuenta de GitHub, no por su
  usuario.** El usuario se puede cambiar y otro puede quedarse con el anterior.
* **El texto de un hilo nunca va dentro de `${{ }}` en un comando.** Se lee
  desde Python, del archivo del evento. Hay prueba para eso.
* **Un reintento de publicación recalcula encima de lo publicado.** Con
  `reset --soft` se deshacían en silencio los cambios de la otra corrida.
* **La plantilla se escapa** (`select_autoescape(["html", "j2"])`). Sin el
  `"j2"`, `index.html.j2` quedaba sin escapar y un nombre con código habría
  entrado tal cual a la página. El lector, además, no acepta esos nombres.
* **Lo cobrado se suma en Python**, con los mismos montos publicados por semana, y
  hay prueba de que cuadra al centavo para los 34. Ningún monto se calcula en el
  navegador.
* **La copia sin señal solo cuida la página del portal.** El enlace de carga, la
  prueba de conexión y ESPN van siempre a la red. Si diera problemas, se apaga con
  `TRABAJADOR = False`: el `sw.js` publicado se da de baja solo.
* **La temporada llega a la semana 18.** Los playoffs no están contemplados: la
  puerta de carga rechaza una hoja con un número mayor.
