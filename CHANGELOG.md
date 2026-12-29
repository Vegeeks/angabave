# Historial de versiones

Esquema: `alfa vMAYOR.MENOR.PARCHE`

* **MENOR** sube con cada función nueva visible.
* **PARCHE** sube con correcciones.
* **MAYOR** llega a 1 cuando la temporada corra completa sin intervención.

La versión se muestra junto a la marca en el portal y vive en
`quiniela/render_html.py` (`VERSION`).

## v0.44.0

* **Se acabó la Navidad y empezó la recta final.** El portal se viste de atardecer: un cielo naranja y morado detrás del estadio, el sol metiéndose entre las tribunas, las torres prendiéndose y polvo a contraluz. El sol baja con cada partido que se juega: con el último de la temporada se mete. Al abrir se ve caer la tarde. Los 32 equipos tienen su versión al atardecer y tu marcador de arriba es ahora de lámina, como los de antes.
* **Un tablero de focos en Hoy.** Cuenta lo que falta y luego lo tuyo: tu lugar, las semanas que fuiste líder, tu mejor semana, tu racha, tu equipo, tu coco y lo que ya ganaste. Al tocarlo se abre tu temporada.
* **Tu temporada.** Una vista nueva para cada uno de los 34: tu lugar semana por semana, lo que llevas ganado, tu mejor semana, tu racha más larga, el equipo que más te ha dado y el que más te ha quitado, cuántas veces fuiste contra la mayoría, tu gemelo y tu opuesto. Se comparte como imagen y se puede ver la de cualquiera.
* **Un anillo para cada quien.** Oro con diamantes, plata con zafiros y bronce con topacios para los lugares que cobran. De ahí para abajo: de fantasía, de maquinita, de dulce, de refresco y, para el último lugar, el alambrito del pan de caja.
* **La carrera, en la General.** Cada quien es un hilo que sale del sol y se va abriendo según sus aciertos. Se dibuja sola al llegar y al tocar un nombre se ve quién es y en qué lugar iba.
* **Reconocimientos sin dinero:** semanas perfectas, la racha más larga, más tiempo en la punta, el regreso, el más valiente, quien más ha cobrado por semana y los gemelos.
* **Nadie es campeón todavía.** Mientras falten partidos dice "Campeones hasta ahora", con cuántos faltan al lado, los montos dicen "si terminara hoy" y los anillos llevan grabado "HASTA AHORA". Lo definitivo entra solo al cerrar la semana 18.
* Tu tira de aciertos es una película, y la boleta de la 17 y la 18 lleva el sello de la recta final.
* Arreglos: en Semana, el campo termina justo en la línea amarilla; en teléfonos de 320 px la tabla general ya no se sale de la pantalla.

## v0.43.1

* Los regalos de la general ya no llevan iniciales: confundían. Si ya dijiste quién eres, tu regalo va hasta arriba de su pila, con el borde resaltado y una etiqueta con el color de tu equipo que dice "Tú". En computadora, al pasar el cursor sobre un regalo sale de quién es y sus aciertos.
* **Mucho más grande en el teléfono.** La gráfica de regalos se parte en dos repisas: arriba los puntajes más altos, con toda la zona de premio y el que está "a 1"; abajo, los demás. Los regalos y los números quedan al 160 % de su tamaño y los puntajes sin nadie ocupan media columna y no llevan número. En computadora sigue en una sola fila, al mismo tamaño grande.

## v0.43.0

* **La general en navidad: un regalo por persona.** En las semanas navideñas, la gráfica de la general es una fila de regalos con las iniciales de cada quien. La zona de premio es una zona de anotación, con su línea de gol, sus pilones y "PREMIO" pintado: los que están adentro cobran si la temporada terminara hoy. Arriba cuelga una serie: prenden los focos de quien cobra, en oro, plata o bronce según su lugar, y el de justo afuera queda tibio y dice "a 1".
* **Entre más abajo, peor envuelto.** Quien cobra va de lujo, con el moño de su medalla y lucecitas en la tapa. Los demás se reparten en cuartos según su lugar: papel estampado con moño grande, papel liso con moño pegado de bolsita, caja de cartón con cinta canela, bolsa del súper con el nombre escrito con plumón y, el último lugar, un carbón. Tu regalo sigue la misma escalera, con los colores de tu equipo.
* "Si terminara hoy" se ve como etiquetas de regalo con el lugar y su medalla. Fuera de navidad sigue la gráfica de puntos de siempre.

## v0.42.0

* **Los focos de navidad con los colores de tu equipo.** Si elegiste equipo, la serie que cuelga de la línea amarilla prende con sus colores: tres o cuatro por equipo, escogidos a mano de su uniforme de local y de visita, de los alternos y clásicos y del logo (el oro de los Raiders de 1960, el rojo y el azul del logo de los Steelers, el celeste de los Oilers para los Titans). Los colores oscuros, como el azul marino o el café, van en su tono encendido para que se vean como foco. Sin equipo, la serie sigue siendo la clásica de colores, y si cambias de equipo cambia al momento.
* Los foquitos de tus aciertos y errores siguen verdes y rojos.

## v0.41.0

* **Navidad hasta año nuevo.** Desde hoy y hasta la mañana del 2 de enero, menos la semana de Acción de Gracias, el portal se viste de navidad: nieve que no para de caer sobre el campo, estrellas que destellan en el cielo del estadio, gorro de Santa en la A, nieve sobre tu barra, la zona de anotación de rojo y una serie de focos de colores colgada de la línea amarilla que prenden uno tras otro.
* **Tus aciertos y errores, foquitos.** En "Tu semana" cada partido es un foquito: verde lo que le atinaste, rojo lo que no, parpadeando lo que se está jugando y apagado lo que falta. La marca de cada partido (✓ o ✕) también se vuelve foquito, y la imagen de "Mi semana" de una semana navideña trae su serie.
* **El listón** dice "Felices fiestas" ("Feliz Navidad" el 24 y 25 de diciembre, "Feliz Año Nuevo" el 31 y el 1.º), en Hoy y junto al estado de las semanas navideñas: de la 11 en adelante, menos la 12. La imagen de picks de esas semanas lleva el sello con aro rojo, "FELICES FIESTAS", un pino y copos alrededor; quien gana una de ellas recibe confeti rojo, verde, dorado y blanco.
* Acción de Gracias manda en su semana: del lunes 23 de noviembre a la mañana del martes 1 de diciembre se ve como en la v0.40. Con movimiento reducido no cae nieve ni parpadea nada.

## v0.40.0

* **La semana de Acción de Gracias.** Del lunes 23 de noviembre a la mañana del martes 1 de diciembre el portal se viste de otoño: hojas que caen sobre el campo (tres veces, y se van) y otras que se quedan en el pasto, luces del estadio más cálidas y un listón con un pavo arriba de Hoy, que el jueves 26 dice "Feliz Día de Acción de Gracias". Pasada la semana vuelve solo a como estaba, aunque la página siga abierta.
* **La semana 12, como menú.** En Partidos, los horarios de esa semana se leen como un menú: "Entrada" el miércoles, "Plato fuerte" el jueves, "Postre" el viernes y "Recalentado" el domingo y el lunes. Junto al estado de la semana va el listón de Acción de Gracias.
* **La boleta conmemorativa.** La imagen de picks de la semana 12 lleva el sello en color de otoño con el pavo, "ACCIÓN DE GRACIAS" en el anillo y hojas alrededor. Quien gane la semana 12 recibe confeti de hojas.
* Con movimiento reducido no caen hojas; solo quedan las del pasto. Los cierres no cambian: los cinco partidos de antes del domingo cierran juntos el martes 24 a las 23:59.

## v0.39.1

* El botón de Hoy para ver el gol de campo dice "FG" en vez de "Gol".
* En Semana, un partido que ya empezó deja de aparecer en "Por jugarse": sube a una sección "En vivo" en cuanto ESPN dice que arrancó, y al terminar baja a "Ya jugados" sin esperar al Directo (la fila sigue diciendo "Final · por confirmar" hasta que sea oficial). Lo mismo con tu equipo: deja de encabezar la lista en cuanto acaba su partido.

## v0.39.0

* **La jugada en vivo.** Con un partido corriendo, la fila del partido marca con un balón al equipo que lo trae y, debajo, la oportunidad y dónde está: "1.ª y 10 en PIT 32", "3.ª y gol en CIN 4", con "Zona roja" cuando toca. Sale de la misma consulta a ESPN que ya traía el marcador.
* **En la hoja del partido**, arriba del reparto: quién trae el balón, la oportunidad, la serie (jugadas, yardas y tiempo), la última jugada en español, los tiempos fuera de cada equipo y la probabilidad de ganar que da ESPN. Mientras la hoja está abierta se actualiza sola, marcador incluido.
* **Más seguido con partido en juego.** El navegador pregunta a ESPN cada 20 segundos mientras hay un partido corriendo; sin ninguno, una vez por minuto, como antes. En el medio tiempo no se muestra jugada, y lo que ESPN no manda completo o no se sabe traducir no se dice. Nada de esto toca marcadores oficiales ni el conteo.
* **Quién le fue a quién, con filtro.** En la hoja del partido y en la pestaña de la semana, un toque en un equipo deja solo a quienes le fueron ("PIT 7 · Todos 34 · 27 CIN"); otro toque, o "Todos", regresa a los dos lados. Cada renglón de nombres empieza con la sigla de su equipo, la barra apaga el lado que no ves y la hoja no cambia de alto al filtrar. El filtro se recuerda por partido mientras la página siga abierta.
* En la hoja del partido, la tarjeta del reparto se titula "Quién le fue a quién" en vez de repetir el partido y el marcador de arriba.

## v0.38.0

* **Tu avance en el campo de la semana.** En Semana, el campo de fondo del encabezado cuenta cómo vas: tu balón sale de la yarda 0 y avanza hacia la zona de anotación según tus aciertos oficiales contra los del primer lugar de esa semana. Solo quien gana una semana ya oficial mete touchdown; mientras la semana sigue abierta, la punta se queda en primera y gol (yarda 99).
* **Las líneas.** Una azul en tu yarda y una amarilla en la del líder (si vas en la punta, solo la amarilla), de lado a lado del campo y en perspectiva. Se trazan de izquierda a derecha al entrar, y en Semana reemplazan a las de la transmisión.
* **Un renglón debajo del estado**, sin agregar alto: "Vas en la yarda 82 · Leo anotó", "Ganaste: anotaste touchdown", "Vas en la yarda 82 · a 2 aciertos de la punta", "Vas en la punta: primera y gol", y sin nombre elegido, "Leo anotó" o "Van 3 en primera y gol".
* **El balón**, de cuero con brillo, sombra y un aro de tu color, avanza en unos 800 ms una sola vez por visita a esa semana (sin repetirse al repintar ni al cambiar de pestaña); si ganaste, la zona de anotación destella una vez. Con movimiento reducido todo aparece quieto. El balón busca un carril libre para no pasar sobre el selector ni el texto.
* En semanas por cargar no se dibuja nada. Hoy, General, Premios y el gol de campo de Hoy quedan como estaban.

## v0.37.1

Para quien no podía entrar con datos celulares.

* **Copia guardada en el teléfono.** La primera vez que el portal abre bien, el teléfono guarda una copia completa. Después siempre se intenta primero la red; si no entrega la página completa en 3.5 segundos (sin señal, señal débil, una página que llega cortada o un nodo del CDN que no contesta), se abre la copia. Arriba aparece "Sin señal. Ves lo guardado en este teléfono, con datos de hoy a las 23:48", y el aviso se quita solo en cuanto la red confirma que es lo último publicado. Nunca se abre algo más viejo que la copia. Solo cuida la página del portal: la del enlace, la prueba de conexión, ESPN y lo demás siguen yendo a la red.
* **La recarga automática ya no deja la pantalla en negro.** Cuando hay una versión nueva, primero se baja completa y solo entonces se cambia; si la red falla a la mitad, te quedas viendo lo que tenías.
* **Si la página llega cortada, se vuelve a pedir sola una vez.** Si tampoco abre, el aviso trae "Probar la conexión". Si sigue llegando después de un minuto, el aviso dice que la señal va lenta en vez de decir que falló.
* **Mientras carga se nota.** Una barra y "Cargando la quiniela…" en lugar de pantalla negra; si tarda, "Tu señal va lenta. Ya casi…". La llegada del estadio solo se hace si la página está lista en 2.5 segundos.
* **Prueba de conexión:** marca en rojo una página que llegó cortada y dice si este teléfono ya tiene copia guardada y de cuándo es.

## v0.37.0

* **Hoy según el momento.** En días de picks, el titular dice "Hoy cierran los picks", "Cierran mañana" o "Cierran el sábado"; debajo, la hora con la cuenta regresiva una sola vez, el estado de tus picks y tu lugar en la general. Sin nombre elegido, solo la hora y lo próximo. Si hoy no hay partidos, termina con el próximo.
* **Encabezado compacto** en Semana, General, Premios, Picks y la ficha: titular más chico y campo ajustado para que lo importante empiece en la primera mitad del iPhone.
* **Barra honesta.** Con menos de 4 partidos jugados en la semana, solo "0/1", sin porcentaje; el lugar de la semana espera a la proyección.
* **Frases:** "partidos jugados", "Ganó la semana" y "Ganaron la semana", y un texto de Picks que aclara que aquí no se registra nada.
* **El gol de campo de entrada.** Con nombre elegido, una vez al día, sin partidos en vivo y con 3 o más aciertos, unos postes aparecen sobre la zona de anotación, un balón los cruza y la cifra de temporada rueda con "+3" (o lo que sumaste desde tu última visita). Todo va en una capa que se borra sola; los números reales no cambian.

* El gol de campo de entrada también se puede ver a mano con el botón "Gol" de Hoy, junto a la fecha. El balón es más grande y claro, y los postes están donde van, al fondo de la zona de anotación; se desvanecen en cuanto pasa el balón.

## v0.36.0

(Es la que el plan llamaba v0.33; sale después de la v0.35.)

* **Recordármelo.** Junto al cierre de picks, un botón agrega a tu calendario un evento por cada tanda abierta con hora de cierre (las "por confirmar" no entran), con avisos 3 horas y 1 hora antes. Es un archivo `recordatorio-sN.ics` que el sitio escribe para la semana abierta y borra cuando ya no hace falta.
* **"Ya quedaron registrados tus picks".** Con tu nombre elegido, Hoy y Picks cuentan los que el organizador cargó a tu nombre; si ya subió la hoja y no apareces, te lo dice a ti, con tono neutro y sin botón.
* **Tu imagen contra la hoja.** Al generar la imagen se guarda en este teléfono lo que llevó. Si la hoja trae otra cosa, Picks te lo muestra solo a ti (hasta 5 partidos), siempre contra esa copia y nunca contra el borrador. Sin copia guardada, no dice nada.
* **Tres pasos arriba en Picks:** "Armaste 13 de 13", "Generaste la imagen el sáb 14, 18:43" y "Registrados".

## v0.35.0

* **Tu distancia en la barra.** Donde decía "Temporada" ahora dice "A 1 de Marco", "A 1 del 2.º", "Le llevas 1 a Marco" o "Empatas en la punta", con los totales oficiales.
* **El duelo arriba en la ficha.** Al abrir la ficha de alguien: "Tú 94 – 92 Carlos", cómo van en semanas y en qué partidos eligieron distinto y quién acertó. En tu ficha, contra quien va justo arriba (o abajo si vas primero), con "Comparar con otro".
* **Tarjeta "Mi semana".** Al cerrar una semana, "Compartir mi semana" arma una imagen con el estadio, tus aciertos, la tira de la semana, tu lugar y, si ganaste, el monto y "Semana perfecta". El lugar en la general solo va en la semana más reciente.

## v0.34.0

* **"Qué pasa si…".** Cuando falta uno o dos partidos y la semana ya se puede proyectar, Hoy dice quién se lleva la semana según cada resultado ("Si gana Bills: empatas con 2, $1,733.33 c/u"); si nada cambia, "Pase lo que pase, gana …". El titular dice "Falta 1 partido" y en cuál se define. Es proyección: lo oficial no se toca, y los montos salen de Python. Un pick que falta no cuenta como visitante.
* **"Ganaste la semana".** Si la ganaste, Hoy lo dice con tus aciertos y lo que cobras, y "Semana perfecta" si acertaste todo. Si no, quién ganó y cómo quedaste, sin juicios.
* **Tu pick en vivo.** Un cintillo cuando tu equipo anota un touchdown, cuando tu pick pasa adelante o atrás del tercer cuarto en adelante, y cuando termina; a favor con los colores del equipo y el campo corriendo. No sale con una hoja abierta ni mientras armas picks; tocarlo abre el partido.

## v0.31.0

(La v0.30, los cierres de Thanksgiving, espera la regla del organizador.)

* **Guardarla en el iPhone sin perder tu nombre.** En la hoja "Tú", "Tenerlo como app" explica cómo agregarla a la pantalla de inicio; al abrir el ícono ya sabe quién eres y tu equipo. Un enlace reenviado nunca cambia la identidad de nadie: eso solo aplica en la app guardada y con un nombre válido. En Android, el botón usa la instalación del sistema.
* **Las hojas ya no pierden el historial.** Abrir una sobre otra no agrega pasos, Atrás siempre deja la dirección y la pantalla iguales, y cada hoja tiene su botón ×. Mientras está abierta, lo de atrás no se puede tocar; al cerrarla, el foco regresa a donde estabas (sin el anillo de foco si fue con el dedo).
* **Enlaces directos y compartir:** #s9/tabla, #s9/partidos o #s9/Bills@Vikings abren justo eso; un botón para compartir la ficha de alguien o un partido. En Android, accesos directos al mantener presionado el ícono.
* **Accesibilidad:** el lector de pantalla lee tus números de la barra de arriba, cada sección tiene su título, las pestañas se manejan con flechas y con teclado se ve dónde estás.

## v0.29.0

* **Cuánto llevas ganado.** Premios abre con "Ya ganaste $2,080" y "Te tocarían $17,640 si terminara hoy"; sin cobros, con la bolsa y "A 3 de cobrar. Faltan 9 semanas.". Lo cobrado se suma en Python con los mismos montos publicados por semana (con empates, cada semana ya redondeada) y coincide al centavo para los 34.
* **La General dice qué tan lejos está el dinero.** Titular con tu dato ("A 1 de la punta", "Vas en la punta"), una gráfica con cada uno de los 34 como un punto y una línea dorada desde donde se cobraría hoy, y debajo quién cobraría y cuánto.
* **La tabla:** medalla solo para quien cobra, una raya de "Si terminara hoy, cobran hasta aquí", y en el teléfono "Dif." (la distancia al líder) en lugar de Fallos. Cada fila se identifica por persona y no por posición: tocar una fila siempre abre la ficha correcta.
* "La rebanada del pastel" se llama "Cómo se reparte". Ninguna ficha muestra "$0".

## v0.28.0

* **La fila de partido se lee con palabras.** En lugar de la pastilla "Tu pick" y el porcentaje: "Solo tú", "Tú y 4 más", "Vas ganando", "Vas perdiendo", "Le atinaron 29", "Le atinó Ana", "Nadie le atinó" o "Empate: nadie le atinó". Tu equipo va en negritas, con un anillo verde o rojo y una ✓ o ✕ al terminar, para que no dependa solo del color. Sin nombre elegido, en personas: "33 con SF". Un empate oficial (marcado con "x") nunca cuenta como acierto.
* **Titular en vivo:** "Vas ganando 3 de 8" contra los partidos en juego (o "Vas perdiendo 5 de 8" si pesa más); con uno solo, "Vas ganando", "Vas perdiendo" o "Van empatados".
* **El marcador dice qué tan fresco está:** "Actualizado hace 40 s"; a los 3 minutos sin dato, "Sin señal. Marcadores de las 13:42" con un botón para reintentar. Vuelve a consultar en cuanto regresa la red y ya no consulta a ESPN cuando no hay partido cerca.
* **En Safari del teléfono la barra de abajo va pegada al borde**, sin renglones asomándose entre ella y la de Safari. Guardado como app sigue flotando.

## v0.27.0

* **Red de seguridad.** GitHub corre las pruebas cada vez que cambia el código, con el mismo Python con el que publica (3.11); en la Mac corren con otro, y lo que solo truena allá, allá se ve.
* **Avisos de falla.** Si fallan las pruebas, la actualización o el directo, se abre un aviso en Issues que le llega a Angel. Uno por incidente: mientras siga abierto no se repite; al cerrarlo, el siguiente vuelve a llegar.
* Para probar el aviso sin esperar a una falla: correr "Pruebas" a mano con "Fallar a propósito".

## v0.26.1

* **Con datos móviles ya no sale "La página no abrió" en falso.** El aviso contaba 8 segundos desde que se empezaba a leer la página; con señal floja la página seguía bajando y el aviso salía aunque nada fallara. Ahora solo sale si la página ya llegó completa y no arrancó, o si tarda más de un minuto; y si al final arranca, el aviso se quita solo. Probado con un servidor que entrega la página a medias durante 25 segundos.

## v0.26.0

* Imagen de picks nueva: el estadio del portal con tu equipo (o tu nombre) en la zona de anotación, tu nombre en grande, un sello con la semana y tarjetas por día con tu pick en los colores del equipo y el rival en gris.
* Generarla es un momento: se oscurece la pantalla, prenden las luces, la imagen aparece con un barrido y un brillo, y cae confeti de tu equipo. El botón Mandar abre el menú de compartir dentro del toque.
* La imagen sale en JPG: con el estadio, un PNG pesaría varias veces más.

## v0.25.1

* Si tu equipo ganó su último partido, las letras del campo salen doradas; si perdió, huecas; si está jugando, el campo enseña el marcador.
* La zona de anotación muestra tu nombre, y un toque en el campo cambia a tu equipo y de regreso. Tres pulsos sobre las letras invitan a tocar, hasta el primer toque.

## v0.25.0

* La zona de anotación del campo ya no dice ANGABAVE: pinta tu equipo o, si no elegiste, tu nombre, y se repinta al cambiarlos. Los espacios y los acentos se respetan.
* Si una pantalla falla al pintar, el resto de la página sigue funcionando.

## v0.24.0

* Campo más vistoso: pasto con franjas, yardas, luces de estadio y las líneas amarilla y azul de la transmisión. Llega al abrir y luego queda quieto, sin gastar batería.
* Duelo: ya se ve la tarjeta de quien va ganando. En la tabla semanal, medalla solo para quien ganó la semana oficial. Confeti solo para quien ganó.
* Cancelar compartir ya no descarga la imagen. El marcador en vivo revive solo si se cae la red. El podio ya no cuenta desde cero. Fuera el neón.

## alfa v0.23.0

**Rediseño completo: moderno, plano y con la línea amarilla de primera y diez como sello.**

* Sin grano, relieves ni degradados. Letra del sistema, seis tamaños y 12 px como mínimo.
* Campo en perspectiva de fondo, barra de abajo flotante y encabezado que se pliega al bajar.
* El botón Atrás ya no te saca del portal. Cambiar de pestaña te lleva al inicio de la lista.
* Solo se anima lo que cambia. Los marcadores ruedan y el confeti sale una vez por semana.
* Semana › Partidos muestra todos los partidos con su hora, y Picks también trae las horas.
* General con la tabla casi al inicio, "Mi fila" y la semana más reciente primero.
* Premios: primero la bolsa y tu parte; las reglas, al final en desplegables.
* La ficha incluye el duelo. Se quitó la lista repetida de participantes.
* Borrar picks se puede deshacer. Nuevo: "Desde tu última visita" y "Si todo queda así".

## alfa v0.22.0

**Listo para Thanksgiving y Navidad, publica solo lo que cambia y una imagen que da gusto mandar.**

* **Ningún partido se queda sin seguimiento, caiga el día que caiga.** El directo
  solo arrancaba jueves, domingo y lunes, y en la temporada hay 9 partidos ya
  programados en miércoles, viernes, sábado y Thanksgiving en la mañana, más los
  que falten por definir. Con el partido del viernes 27 de noviembre, la tabla
  se habría quedado sin mover hasta el domingo.
  * Ahora se despierta cada seis horas, todos los días, fuera de la hora en punto
    (GitHub avisa que es cuando más retrasa corridas). Si no hay partido en 12
    horas se detiene; es un minuto de trabajo.
  * Entre partidos duerme en vez de recalcular cada dos minutos.
  * Al arrancar le pregunta a ESPN si cambió algo, así que un horario nuevo llega
    al sitio aunque no sea día de juego.
  * Un partido pospuesto o atorado ya no mantiene al directo corriendo: después de
    12 horas sin cerrar se revisa solo cuando se despierta.
* **Corregido: un partido podía quedarse abierto para siempre.** Solo se consultaba
  la última semana con picks. Si la hoja de la semana siguiente llegaba antes de
  que cerrara el lunes, ese partido ya no volvía a consultarse. Ahora se consulta
  cualquier semana con algo abierto.
* **"Hora por definir" en vez de "sábado 23:00".** 24 partidos de las semanas 16,
  17 y 18 todavía no tienen hora, y ESPN trae un relleno que el portal tomaba por
  bueno. Ya no se muestra ni se usa:
  * El partido dice "Hora por definir" y va al final de la semana.
  * Entra en la tanda de su día. En la semana 16 cierran 4 el miércoles 23 de
    diciembre y 12 el sábado 26; antes eran 8 y 8.
  * Si ninguno de la tanda tiene hora, su cierre sale "(por confirmar)".
  * Una hora de relleno no sella picks ni bloquea la carga de ese partido.
* **Se publica solo si hay algo que contar.** Un jueves hubo 95 publicaciones y 82
  no traían nada nuevo: cambiaba solo la hora, con 170 KB de imagen cada una, y
  llegamos a 28 por hora contra el límite de 10 que sugiere GitHub. Ahora una
  firma decide: un partido cerrado, una hoja, un horario o una versión nueva sí se
  publican; un marcador en curso no, porque ese ya lo pide cada navegador a ESPN.
  Mientras se juega, cada 20 minutos se reescribe solo `version.json`, para que la
  página sepa que el cálculo sigue vivo.
* **La página ya no estorba.**
  * Quitada la recarga forzada cada 10 minutos, que corría todo el año. Ahora se
    recarga solo si hay novedad, y no mientras escribes, tienes una hoja abierta o
    acabas de tocar algo.
  * Corregido: cada minuto se redibujaba la vista aunque ningún marcador hubiera
    cambiado, y se borraban la búsqueda y a quién tenías elegido en "Quién le fue a
    quién". Ahora solo se redibuja si algo cambió y te devuelve lo que tenías a
    medias.
  * Si la recarga la hizo la página, vuelves a la misma vista, pestaña, búsqueda y
    persona elegida.
  * El aviso de "la tabla lleva tanto sin recalcularse" se cuenta desde el último
    latido o desde la patada, y pasa de 25 a 35 minutos para no dar falsas alarmas.
* **Imagen de la tabla nueva**, con el campo de noche, el vidrio y la marca del
  portal.
  * Corregido el texto: decía "1 de 1 partidos cerrados" con 14 en la jornada,
    porque solo contaba los ya repartidos. Ahora dice "1 de 14 partidos".
  * La medalla sale del lugar: oro, plata y bronce solo para 1.º, 2.º y 3.º, igual
    que el podio del portal.
  * Una franja con el ganador: el de la semana en curso cuando ya hay partidos
    suficientes y, si no, el de la última semana cerrada, con su premio.
* **Vista previa al compartir el enlace.** La imagen se declaraba sin dirección
  completa, que es lo que necesitan los chats. Ahora lleva dirección completa y una
  portada propia de 1200 × 630 con la marca, la semana y quién va en primero.

## alfa v0.21.0

**El reparto, claro: quién gana qué y qué pasa con los empates.**

* **El podio pinta la medalla según el lugar, no según el escalón.** Antes los
  tres escalones de puntos salían siempre en oro, plata y bronce. Con empates
  arriba, eso mentía:
  * Con dos empatados en 1.º, el escalón que sigue es el 3.º y salía en plata.
  * Con cinco empatados en 2.º, el siguiente era el 7.º y salía en bronce,
    aunque del 4.º lugar en adelante no hay premio.

  Ahora el 1.º va en oro, el 2.º en plata y el 3.º en bronce. Del 4.º en
  adelante no lleva medalla y dice "Sin premio por ahora".
* **Cada escalón dice cuánto se llevaría hoy** cada uno de sus integrantes:
  "Hoy: $11,340 c/u". Abajo, una nota explica que solo ganan los 3 primeros
  lugares y que con empates los premios se juntan, con un enlace a "Cómo se
  reparte".
* **Premios explica la dinámica completa** ("Cómo se gana"):
  * Cada semana: quién se lleva el premio y qué pasa si empatan.
  * Al final de la temporada: los 3 lugares con sus montos.
  * Si hay empates: cómo se juntan y se dividen los premios, con ejemplos y
    montos de verdad. Los ejemplos salen de la misma función que hace el
    reparto, así que no se pueden desfasar.
* **La rebanada del pastel**: quién se llevaría algo de la bolsa final si la
  temporada terminara hoy, agrupado por lugar. Quien eligió su nombre ve su
  parte o cuántos aciertos le faltan para entrar ("estás a 1 acierto de la
  zona de premio"), también en su tarjeta de temporada en General.
* Nueva prueba: los scripts de la página pasan por una revisión de sintaxis. Un
  error así tumbaba el script entero sin aviso; uno se coló en la preparación
  de esta versión y solo se vio en el navegador.

## alfa v0.20.1

* **Hoy dice cuando no hay partidos.** Un día sin juegos aparece "Hoy no hay
  partidos ni eventos" y cuál es el próximo partido. Si ese día cierran picks,
  dice "Hoy no hay partidos" y a qué hora cierran.
* El botón de **Picks ya no lleva el globito** con cuántos faltan: no hacía
  falta.

## alfa v0.20.0

**Menos secciones, cada cosa en su lugar.**

* **Picks tiene su propia sección** en la barra de abajo: Hoy · Picks · Semana ·
  General · Premios. Es la única puerta para armar tus picks y se acomoda sola
  a la semana en curso:
  * Arriba, lo que está abierto, con su cuenta regresiva y la fecha de cierre.
  * Abajo, **lo que el organizador registró a tu nombre**, para revisar que
    quedó bien.
  * Un globito en el botón dice cuántos partidos te faltan.
  * Sin picks abiertos, lo dice y enseña los registrados.
* **Hoy, más corto**: de 6 a 8 secciones se pasó a 2 a 4 tarjetas, según el
  momento.
  * Los partidos del día van en una sola tarjeta (en vivo, más tarde,
    terminados).
  * Luego tu semana y quién va ganando.
  * El generador de picks se fue a su sección. Se quitaron la tabla general
    repetida y la fila de accesos directos: ya están en la barra y en los
    enlaces de cada tarjeta.
* **Semana enfoca la que se está jugando**: tocar "Semana" en la barra siempre
  lleva a la actual. Para ver otras hay flechas ‹ › y, al tocar el título, una
  hoja con todas las semanas: cómo quedó cada una, cuántos llevas tú en cada una
  y un 🏆 en las que ganaste. La fila de S1 a S18 crecía sin fin; ya no está.
* La semana muestra su avance con una barra (partidos cerrados) y una sola
  línea de estado.
* **Jugadores vive dentro de General**: se entra con "Fichas y duelo ›" o
  tocando un nombre de la tabla, y se regresa con "‹ Tabla general". La barra
  sigue marcando General.
* En el teléfono ya no está el botón flotante de volver arriba: se encimaba con
  "Generar imagen" y con las cifras de la orilla. Para subir, se toca otra vez
  la sección en la barra.

## alfa v0.19.0

**El portal ahora es un campo de noche, con vidrio esmerilado encima.**

* **Fondo de campo**: verde de cancha casi negro, el corte del pasto cada cinco
  yardas, las líneas de cal, las marcas de cada yarda, los números (10, 20… 50)
  a los lados y las luces del estadio arriba. Todo tenue: es ambiente, no
  información. Se mueve a un tercio de la velocidad de la página, como el
  fondo de una toma de televisión.
* **Vidrio esmerilado** ("mate raspadito"): tarjetas, encabezado y barra de
  abajo son translúcidos y llevan un grano fino, como un cancel de regadera;
  detrás se adivina el campo, borroso. Las tablas son del mismo vidrio pero
  opaco, para leer filas largas sin distracciones.
* **Colores de futbol americano**: verde esmeralda de cancha, cal blanca y el
  dorado del trofeo como color de lo elegido (sección, semana, botón principal).
* **Jerarquía más clara**: los titulares de Hoy y de cada semana van grandes,
  en la tipografía de los marcadores ("TIEMPO DE PICKS", "SEMANA 6" con su
  estado al lado: en curso, cerrada, por cargar, en vivo). Las cifras de tu
  semana y tu temporada, en grande; los accesos directos, discretos.
* **Movimiento**:
  * Cambiar de sección desliza la vista hacia donde vas (adelante o atrás en
    la barra, o a una semana posterior o anterior).
  * Una pastilla dorada se desliza en el menú a la sección elegida.
  * Las tarjetas de Hoy entran una tras otra.
  * Elegir un pick lo hace "brincar" y le pone una palomita del color del
    equipo en la esquina.
  * Si una de tus cifras cambia en vivo, brinca.
  * Con movimiento reducido en el teléfono, todo eso se apaga.
* **El botón de generar la imagen te sigue**: en cuanto eliges un pick, una
  barra con "3 de 13", una línea de avance, Borrar y Generar imagen se queda a
  la vista mientras bajas por los partidos.
* La imagen de picks, la página del enlace y la prueba de conexión usan la
  misma paleta del campo.

**Legible en los 65 temas, verificado:** el del campo y los de los 32 equipos,
de casa y de visita. Cada texto se mide contra lo más claro que le puede quedar
detrás —el campo bajo las luces, el vidrio encima, los paneles y tu fila
resaltada— y se aclara hasta cumplir (7:1 el texto principal, 4.5:1 el
secundario). Hay una prueba por tema. Eso destapó dos problemas que ya
existían:

* En **34 temas el rojo de "en vivo"** y en **24 el rojo de los fallos** no
  llegaban al mínimo. Ahora se aclaran solos en esos temas.
* En los **7 temas de visita blanca o plateada** (Cardinals, Falcons, Bengals,
  Browns, Colts, Raiders y Jets) el tinte aclaraba tanto el fondo que ni el
  texto blanco llegaba a 7:1. Ahora el tinte se baja lo justo para que se lea.

## alfa v0.18.0

**El portal se acomoda al momento de la semana y te sigue a ti.**

* **Hoy**, la portada nueva, cambia según lo que esté pasando:
  * Con partidos en vivo: los marcadores primero, con el cuarto y el reloj
    ("Q2 · 5:32"). Tu pick va en verde o en rojo según cómo vas, y la
    palomita o la tache solo aparecen con el final.
  * El día de partido: los de hoy con su hora y tu pick, más una cuenta
    regresiva al primero.
  * En tiempo de picks: el generador completo arriba, con cuánto falta y
    cuántos partidos cierran en cada fecha. Entre el martes y el jueves va
    encima quién ganó la semana anterior.
  * El domingo en la noche: cómo quedó el día ("Resultados de hoy"), tu semana
    y quién va ganando. Los picks de la semana siguiente no le quitan el lugar
    a la que se está jugando hasta que están por cerrar.
  * Siempre, accesos directos a partidos, quién le fue a quién, escenarios y
    las tablas.
* **Tu barra**, arriba en todas las secciones: tus aciertos, tu porcentaje y tu
  lugar en la semana y en la temporada, al minuto. En vivo dice cuántos de tus
  partidos en juego vas ganando. Un toque abre tu ficha.
* **Elegir tu nombre es de un toque**: la invitación abre directo la lista del
  teléfono. Antes eran dos invitaciones encimadas y una tarjeta enorme.
* **Navegación de app**: cinco secciones (Hoy, Semana, General, Jugadores y
  Premios), abajo en el teléfono y arriba en computadora. Dentro de Semana, un
  selector S1, S2… y una sola línea de estado en lugar de tres avisos.
* **Logo nuevo**: una A dorada con un balón al centro. Sale de un solo lugar
  (`quiniela/marca.py`) para el encabezado, el ícono de la pestaña, la imagen
  de picks y los iconos de la app.
* **En computadora**, Hoy va a dos columnas (lo que pasa a la izquierda, lo tuyo
  a la derecha) y tu barra comparte fila con el menú.
* En la general, **tu temporada** arriba: aciertos, porcentaje, lugar, tu mejor
  semana y tu racha.

Errores corregidos en la revisión:

* En computadora la barra de secciones salía **invisible**: compartía nombre de
  clase con el botón de volver arriba (fijo y transparente).
* "EN VIVO" en rojo toda la semana aunque no se jugara nada, y "La tabla lleva
  10 horas sin recalcularse" en días sin partidos.
* ESPN manda "0" de marcador antes de la patada y salía un 0-0 en partidos que
  no habían empezado.
* En el teléfono, "ACIERTOS" salía como "CIERTOS": la columna del nombre se
  encimaba a la siguiente.
* La tarjeta de tu semana decía "0 por jugar" con 13 partidos sin repartir.
* La fecha salía como "16 De Octubre", las horas mezclaban "02:05 p.m." con
  "23:59", y había plurales del tipo "semana(s) jugada(s)".
* En teléfonos angostos (320 px) se cortaban los nombres de los equipos en el
  generador y en los partidos. Ahora manda el nombre: la etiqueta usa la sigla
  y, abajo de 360 px, la sigla del generador se vuelve un punto de color.
* Al refrescarse cada minuto con datos nuevos, la vista entera volvía a
  animarse. Ahora se actualiza quieta, y las cuentas regresivas avanzan solas.

Para revisar sin esperar al domingo: `herramientas/momentos.py` arma copias del
portal en cinco momentos de la semana (con reloj y ESPN de mentira). Probado en
Chrome a 320, 375 y 1024 px y en Safari de iPhone.

## alfa v0.17.3

* **La hoja del jueves en Excel no entraba.** El organizador tituló la columna
  de totales solo "Aciertos" (en la hoja completa es "Aciertos Totales") y el
  lector buscaba el título exacto: tomaba esa columna por un partido y, como
  "Aciertos" no es un equipo, decía que no encontraba los enfrentamientos.
  Ahora cualquier título que empiece con "Aciertos" es la columna de totales.
  Probado con la hoja real de la semana 4.
* Una prueba del CLI dependía de la fecha: su calendario ponía los partidos el
  27 de septiembre y empezó a fallar en cuanto esa fecha pasó. Ahora los pone
  siempre en el futuro.

## alfa v0.17.2

* **Prueba de conexión** (`red.html`, sin enlace en ningún menú): desde el
  teléfono de quien la abra, prueba una por una las conexiones que usan las dos
  páginas —el aviso de versión, el portal completo, la página del enlace, el
  servidor de cargas y los marcadores de ESPN— con tiempo, versión recibida y
  nodo del CDN. Para lo que no se puede reproducir desde aquí: una red celular,
  un teléfono viejo, un nodo distinto. Con una captura basta.

## alfa v0.17.1

* **Se acabó la página en blanco después de cada publicación.** El portal se
  recarga solo cuando detecta una versión nueva, y para saltarse el caché le
  agregaba `?v=` a la dirección. Pero el CDN de GitHub ignora ese parámetro
  (medido: una dirección con un `?v=` nunca pedido sale del caché), así que la
  recarga traía la misma página vieja, volvía a detectar la versión nueva y
  volvía a recargar: en una prueba local, **346 recargas en 8 segundos**. Pasaba
  hasta diez minutos después de cada publicación, y en día de partido se
  publica cada dos minutos.

  Ahora solo recarga si lo publicado es más nuevo que la página, una sola vez
  por versión cada once minutos (lo que tarda en vencer el caché del CDN) y
  nunca más de una vez cada tres. Misma prueba: dos cargas y quieta.

* **Red de seguridad en las dos páginas.** Si algo impide que arranquen, en vez
  de una pantalla en blanco sale un aviso con qué hacer y el detalle del error
  y del navegador, para que una captura baste para arreglarlo. Está escrita en
  JavaScript viejo a propósito, para que corra en cualquier teléfono.

* **Compatibilidad con iPhones viejos.** La página del enlace ya no usa
  `replaceChildren` (no existe antes de iOS 14) y ninguna consulta se queda
  esperando para siempre. La imagen de picks ya no usa `roundRect` sin
  revisarlo (no existe antes de iOS 16: en iOS 15, "Generar imagen" no hacía
  nada).

## alfa v0.17.0

* **La semana se puede cargar en las partes que sea.** Antes, una hoja que
  repetía algunos partidos ya cargados y omitía otros se rechazaba. Ahora
  cualquier hoja parcial **suma**: agrega los partidos que falten, de los que
  repite se queda con lo nuevo (si no han empezado) y lo que no trae se
  conserva. Así se puede mandar el jueves el miércoles, el resto el sábado, y si
  a una hoja se le olvidó un partido, después solo ese; o mandar solo los
  partidos que haya que corregir.

  Los candados no cambian: ningún pick de un partido ya empezado cambia,
  aparece ni desaparece, y para sumar los participantes tienen que ser los
  mismos. La hoja completa sigue reemplazando la semana.

## alfa v0.16.2

* **La imagen de picks salía vacía en la semana 3.** Desde la v0.14.0, con la
  semana a medias, el generador ofrece los partidos que faltan por repartir,
  pero la imagen seguía cruzando los picks con los partidos ya cargados (solo
  el del jueves): salía "0 PICKS", sin renglones, y se veía cortada. El
  contador tenía el mismo error ("5 de 1 elegidos"). Ahora los dos salen de los
  partidos que ofrece el generador, y el borrador guardado ya no cuenta picks de
  partidos que dejaron de ofrecerse. Hay prueba para que no vuelva.
* `herramientas/llaves.py --help` tronaba: el enlace del formulario del token
  traía un `%` que argparse toma como formato. Ahora `token` muestra ese enlace
  al correr, antes de pedir el token.
* `herramientas/llaves.py token` tronaba con `CERTIFICATE_VERIFY_FAILED` en el
  Python de python.org para Mac, que no trae certificados hasta instalarlos
  aparte. Ahora usa los de `certifi` o los de macOS (`/etc/ssl/cert.pem`), sin
  dejar de validarlos, y un problema de conexión se explica en vez de soltar un
  traceback. Probado con los cuatro Python de la Mac.

## alfa v0.16.1

* Página del enlace: los rótulos chicos van en mayúsculas, como en el portal (la
  fuente recortada no tiene minúsculas), y un envío que no se pudo revisar dice
  "No se cargó" en vez de "No se subió", que contradecía al texto de abajo.
* `herramientas/llaves.py token` comprueba el token con una escritura inofensiva
  (habilitar el workflow de carga, que ya lo está): un token que solo puede leer
  se descubre al guardarlo. Usa solo la biblioteca estándar, así que corre con el
  `python3` del sistema, y el token nunca pasa por la línea de comandos.

## alfa v0.16.0

* **Carga por enlace, sin cuenta de nada.** Quien carga la semana recibe su
  propio enlace; lo abre en el teléfono, elige el archivo y la página le dice
  cómo quedó, con lo que cambió o lo que hay que corregir. Solo quien tiene el
  enlace puede cargar, y cada enlace se anula por separado.

  Como el portal no tiene servidor, el archivo lo recibe una función de
  Supabase (`angabave-carga`, en el proyecto de la app pero aparte: su cubeta,
  sus secretos, ninguna tabla). La función comprueba la llave, guarda el
  archivo y le pide a GitHub que lo revise con la misma puerta de siempre,
  `quiniela/carga.py`; el resultado vuelve a la página.

  La llave va después del `#`, que nunca viaja al servidor del portal ni a la
  vista previa de WhatsApp, y no se guarda en ningún lado: solo su huella. El
  token con que la función llama a GitHub solo puede correr workflows de este
  repo. La página solo puede hablar con la función.

* `herramientas/llaves.py` crea, lista y anula enlaces, y guarda el token.

* La forma de Issues sigue, para quien sí tiene cuenta de GitHub.

## alfa v0.15.0

* **El organizador carga la semana él mismo.** Hay una forma en GitHub, "Cargar
  semana", donde adjunta el archivo tal como lo reparte —Excel o PDF, la semana
  completa o una tanda— desde el teléfono o la computadora. En uno o dos
  minutos le contesta en el mismo hilo: o quedó publicado y qué cambió, o qué
  corregir, sin tocar nada. No necesita acceso al repo; solo pueden usarla las
  cuentas de `data/cargadores.json`, reconocidas por su número de cuenta.

* **Una sola puerta para los picks** (`quiniela/carga.py`), la misma para la
  forma y para `importar`. Revisa que el archivo sea lo que dice ser (sin
  contraseña, sin .xls viejo, sin zips tramposos, 10 MB como máximo), todo lo
  del lector, de qué semana es, que no se salte ninguna, que cada partido exista
  esa semana con local y visitante en su lugar, cómo encaja con lo que ya
  estaba y que no cambie ni un pick de un partido que ya empezó. Avisa de
  nombres nuevos, ausentes o parecidos a otros.

  La semana se guarda siempre en la rejilla de siempre, escrita por el propio
  programa y vuelta a leer para comprobarla, y en **un solo archivo**: si había
  PDF, se quita. La tanda del domingo se junta sola con la del jueves.

* **Tres huecos cerrados** que la carga habría vuelto frecuentes:

  * **Los sellos no se subían.** Los workflows los calculaban en la nube y se
    perdían al terminar; solo valían los sellados desde la Mac. Ahora se suben
    con el sitio, y la carga además compara contra lo publicado.
  * **Un reintento podía deshacer una carga.** Cuando dos corridas chocaban, la
    segunda reintentaba con `reset --soft` y volvía a subir sus archivos viejos:
    en un repo de prueba, una carga del organizador quedó revertida a los picks
    anteriores. Ahora recalcula encima de lo publicado.
  * **La página no escapaba los nombres.** La plantilla se llama
    `index.html.j2` y el autoescape solo miraba `.html`, así que un nombre con
    código habría entrado tal cual. Ahora se escapa todo (la página sale
    idéntica byte por byte) y el lector rechaza nombres con signos raros,
    caracteres invisibles o más de 40 caracteres.

* Un partido capturado con local y visitante al revés ahora lo dice así.

## alfa v0.14.0

* **La semana puede llegar en partes.** El organizador manda la hoja del jueves
  aparte del resto, porque esa tanda cierra el miércoles y la del domingo el
  sábado. Ahora el proyecto lee esa hoja suelta y publica la semana con los
  partidos que ya tiene; cuando llega la hoja completa, la reemplaza sin más.

  Tres cosas tuvieron que ceder para eso:

  * **El margen de la columna de nombres ya no es un número fijo.** La hoja de
    una sola tanda viene centrada y los nombres empiezan pasados los 160 pt, no
    antes de los 110. Ahora el margen se deduce de la celda "Semana N", que es
    justo el encabezado de esa columna.
  * **Una hoja puede traer un solo partido.** La búsqueda del encabezado pedía
    al menos dos equipos por fila; ahora le basta uno, y lo que sostiene la
    búsqueda sigue siendo que las filas de visitantes y locales vengan pegadas
    y que todas sus celdas sean equipos válidos.
  * **El aviso de partidos que faltan se agrupa.** Con quince partidos por
    llegar eran quince líneas en cada corrida; ahora es una sola, y dice que
    seguramente es una tanda sin repartir.

* **El sello es por partido, no por semana.** Antes se congelaba la jornada
  entera en cuanto arrancaba el primer partido, y eso ya no corresponde a cómo
  cierra la quiniela: con el jueves jugado, los picks del domingo todavía se
  entregan hasta el sábado a las 23:59. Ahora cada partido se congela cuando
  arranca **ese** partido.

  Es más estricto donde importa y más fiel a las reglas: sigue siendo imposible
  cambiar el pick de un partido ya jugado —y el error dice cuál—, pero la
  segunda hoja de la semana entra sin pelear. Los sellos de las semanas 1 y 2 se
  convierten solos al formato nuevo, y solo si el archivo sigue siendo idéntico:
  si cambió, truena igual que antes.

## alfa v0.13.0

* **Los partidos van en el orden de la NFL**: por hora de inicio —jueves,
  domingo temprano, domingo tarde, domingo por la noche, lunes—, que es como
  publica la liga la jornada y como la lee todo el mundo.

  Antes la base era el orden del Excel del organizador, y ESPN devuelve un
  tercero distinto (en la Semana 2 pone el Giants @ Rams del lunes en primer
  lugar). Ahora el orden se fija en un solo sitio, al armar los datos, así que
  sale igual en "Quién le fue a quién", en la boleta de cada quien, en el
  generador de picks y en la imagen que se manda. Los partidos a la misma hora
  conservan el orden del archivo, para que no bailen de una semana a otra.

  La pestaña **Partidos** sigue con su propio criterio a propósito: primero lo
  que falta por jugarse.

* **Prueba nueva contra el error silencioso.** Reordenar los partidos obliga a
  reordenar los picks de cada quien con ellos; si se despegan, el conteo entero
  queda mal y no se nota a simple vista. Hay una prueba que arma una semana con
  los horarios al revés del archivo y verifica **pick por pick** —los 544 de
  esta semana— que cada quien conserva el suyo.

## alfa v0.12.1

* **El sitio ya no se queda pegado en una versión vieja.** GitHub Pages sirve
  el HTML con `cache-control: max-age=600` y esa cabecera no se puede cambiar
  publicando por rama, así que cualquiera podía estar diez minutos viendo una
  copia atrasada —justo en domingo, que es cuando importa—. Ahora se publica
  `version.json`, de unos cien bytes, y la página lo consulta sin caché cada
  minuto y medio: si detecta que el sitio se regeneró, se recarga sola con un
  parámetro nuevo para saltarse el caché.

## alfa v0.12.0

Generador de picks para la semana que todavía no se carga.

* **"Arma tu quiniela y mándala"**, donde antes solo había un letrero de
  "picks por cargar". Eliges los partidos que quieras —no tienen que ser todos—
  y el sitio genera una **imagen membretada** con tu nombre y tus picks.
* **Se comparte o se descarga** según el teléfono: en móvil abre el menú de
  compartir con la imagen adjunta; en escritorio la descarga. Y hay un enlace
  de correo a `quinielanfl@hotmail.com` con el asunto ya puesto.
* **Dice hasta cuándo se reciben.** Cada tanda muestra su cierre, calculado
  como las 23:59 del día anterior a su primer partido: la del jueves cierra el
  miércoles, la del domingo y el lunes cierra el sábado. Si ya pasó, lo marca
  en rojo.
* **Lo que elijas se guarda en tu navegador** mientras armas la quiniela, así
  que puedes cerrar y volver sin perderlo.
* **No sube ni registra nada.** La tabla la sigue armando el organizador con su
  compilado; esto solo produce la imagen para mandársela. Hay una prueba que
  falla si alguien mete un POST o un envío de formulario.

La imagen quedó en **192 KB**: el primer intento pesaba 1.7 MB por un degradado
de fondo que el PNG no comprime, y esta imagen está hecha para mandarse por
correo y por WhatsApp.

## alfa v0.11.0

Identidad visual: tipografía propia, jerarquía y movimiento que informa.

* **Tipografía propia.** El sitio usaba una sola familia, la del sistema, y por
  eso se sentía a panel de control y no a producto de deportes. Ahora los
  marcadores, las cifras y los rótulos van en **Oswald condensada** (SIL OFL),
  recortada a mayúsculas y dígitos: pesa **8 KB** y viaja incrustada en el
  HTML, así que el sitio sigue sin pedirle un archivo a nadie. Los nombres de
  los participantes siguen en la fuente del sistema a propósito: llevan
  minúsculas, que el recorte no incluye, y se partirían a media palabra.
* **Jerarquía.** Los marcadores, los puntos del podio y los montos crecieron de
  verdad. Antes todo pesaba lo mismo: el ganador de la semana se leía igual que
  una etiqueta.
* **El marcador avisa cuando cambia.** Si estabas viendo la pantalla en el
  momento de la anotación, no pasaba nada: ahora la tarjeta destella y la cifra
  pulsa un par de veces. Solo cuando el cambio se observa en vivo, no al
  cargar.
* **Las cifras cuentan hacia arriba** al entrar, en el podio y en tu resumen de
  la semana.
* **Invitación de primera visita.** Un chip gris que decía "Identifícate" no lo
  iba a ver nadie, y con él se perdía el modo jugador entero. Ahora la primera
  vez aparece una tarjeta que pregunta cuál de los 34 eres, con el selector a
  un toque. Se muestra una sola vez.

## alfa v0.10.0

Los escenarios dicen qué falta, no solo cuánto falta.

* **Cada fila dice qué resultado hace falta**: "Necesita que gane Giants",
  "Necesitan que ganen Rams y Chiefs". Sale del mismo cálculo que ya usaba
  `cli.py escenarios` para los partidos indispensables, ahora para los 34 de
  una sola pasada y publicado en el sitio.
* **Cuando ya está resuelto se dice así**: "Ya aseguraron el primer lugar,
  compartido". Sin porcentajes que interpretar.
* **Tu fila te habla de tú** y va resaltada: "Ya aseguraste el primer lugar",
  "Necesitas que gane Giants". El resto va en tercera persona.
* Todo en una línea por fila: la idea era que dijera más, no que ocupara más.

Los requisitos se calculan acumulando dos máscaras sobre los desenlaces
favorables de cada quien —los bits encendidos en todos y los apagados en
todos— en lugar de recorrer partido por partido, que multiplicaba el trabajo
por dieciséis.

## alfa v0.9.0

Escenarios agrupados: los empatados también cuando hay posibles ganadores.

* **Los posibles ganadores se agrupan por situación.** Con un partido por
  jugarse, seis personas compartían exactamente el mismo 100 % y salían como
  seis filas idénticas. Ahora es una sola fila —"6 empatados"— desplegable con
  los nombres, igual que en el podio y en el ganador de la semana.
* **Cada grupo explica qué significa su porcentaje**, que no es obvio:
  "Terminan primeros pase lo que pase, compartiendo el premio", "Solo le
  alcanza para empatar el primer lugar", "Gana solo en N y empata en M".
* La entrada dice cuántos desenlaces quedan en vez de cuántas combinaciones,
  que se lee mejor cuando falta un solo partido.

## alfa v0.8.0

* **Los partidos se ordenan por lo que importa.** Arriba lo que falta por
  jugarse —bajo "Por jugarse", o "Falta este" cuando queda uno solo— y abajo
  "Ya jugados", del más reciente al más viejo. Antes iban en orden cronológico
  puro, así que el único partido pendiente quedaba hasta el final.
* **Tu equipo se adelanta solo mientras su partido no haya terminado.** Ya
  cerrado no tiene por qué encabezar nada, y así no estorba el nuevo orden.
* **Los empatados dicen quiénes son.** Donde antes aparecía "31 empatados" sin
  más, ahora se despliega la lista con un toque: en el podio, en el ganador de
  la semana y en los ganadores por semana. Tu nombre va resaltado dentro de la
  lista.

## alfa v0.7.0

Encabezado más chico y fichas de jugador con sustancia.

* **El encabezado bajó de cuatro filas a tres.** Los dos selectores se
  guardaron tras un botón de identidad que muestra tus iniciales y a quién le
  vas; se abre con un toque y se cierra al tocar fuera o con Escape. Son 18 px
  menos de barra fija en un teléfono.
* **La ficha de jugador dejó de ser cuatro números.** Ahora cruza los picks de
  los 34 y dice:
  * su promedio por semana y a cuántos aciertos está del primer lugar;
  * su porcentaje de acierto sobre los partidos cerrados;
  * **su equipo consentido**, cuántas veces lo eligió y cuántas le salió;
  * **cuántas veces fue contra la mayoría** de la quiniela y cuántas de esas
    le funcionó, que es la estadística que de verdad retrata a alguien en una
    quiniela;
  * las barras por semana ahora llevan el número encima.

**Lo que se intentó y no se publicó:** que el encabezado se plegara solo al
hacer scroll. El CSS quedó escrito pero en las pruebas no se pudo confirmar que
surtiera efecto, así que se retiró en vez de publicar algo sin verificar.

## alfa v0.6.0

Una pasada crítica a la interfaz.

* **Quién subió y quién bajó.** Cada fila de la general lleva ▲ o ▼ con los
  lugares que se movió desde la semana pasada. Era lo que más le faltaba a una
  tabla de posiciones.
* **El podio vuelve a decir nombres.** Estaba mostrando "4 empatados" sin
  decir quiénes: el elemento más visible de la página era el menos informativo.
  Ahora enlista hasta seis y solo cuenta a partir de ahí.
* **Los partidos se agrupan por horario** —"Domingo 20 · 11:00", "Lunes 21 ·
  18:15"— como se vive la jornada, en vez de dieciséis tarjetas seguidas. Cada
  bloque avisa cuántos le faltan por cerrar.
* **Tu equipo tiene bloque propio** arriba. Antes se colaba entre los demás y
  rompía el orden cronológico, partiendo el bloque de las once en dos.
* **La tabla general deja de desbordarse.** Muestra las últimas cuatro semanas
  y el resto queda a un clic; si no, para diciembre serían veintitrés columnas.
* **En escenarios siempre te ves**, aunque vayas abajo del lugar doce.

## alfa v0.5.0

El PDF del organizador entra solo, y la tabla se protege.

* **`leer_picks` acepta PDF o Excel.** El archivo que reparte el organizador ya
  no necesita conversión previa: se lee su capa de texto y se reconstruye la
  rejilla exacta, sin OCR. Hay una prueba que verifica que el PDF y el Excel
  producen picks idénticos.
* **`cli.py importar`** guarda el archivo tal como llega ("Quiniela 3.pdf"),
  deduce de qué semana es y lo deja validado en `data/picks/`.
* **Picks sellados.** En cuanto arranca el primer partido de una semana se
  guarda la huella del archivo. Si cambia después, el cálculo truena en vez de
  publicar una tabla con picks retocados. Antes del arranque se siguen pudiendo
  corregir.
* **Aviso de rezago.** Si la tabla lleva más de 25 minutos sin recalcularse y
  hay partidos abiertos, el sitio lo dice. Una página que se ve perfecta con
  números viejos es peor que una que avisa.
* **El PNG lleva al ganador de la semana** y su premio, que es el dato que la
  gente comparte.
* **Detección de erratas en nombres.** Avisa si dos participantes se llaman
  casi igual y nunca coinciden en la misma semana: eso es una errata que
  partiría la temporada de alguien en dos. Los que sí coinciden —como Alberto y
  Beto Alvarez— se descartan solos.
* **El directo se encadena.** Duerme hasta el arranque del próximo partido y,
  si no le alcanza el tiempo del job, lanza el siguiente eslabón. Se detiene al
  cerrar el último partido o si el próximo está a más de 12 horas.
* De 100 a 132 pruebas: se agregaron las del CLI (que no tenía ninguna), las
  del PDF y las del sellado.

## alfa v0.4.2

* **Directo se sincroniza en cada vuelta.** Antes el job se quedaba con el
  código del momento en que arrancó: una corrección publicada a media tarde se
  habría perdido en la siguiente vuelta, y un Excel nuevo no habría entrado
  hasta reiniciarlo. Ahora cada vuelta parte de lo que está publicado, así que
  **subir el compilado de una semana entra en el directo sin reiniciar nada**.

## alfa v0.4.1

Arreglo de la publicación automática.

* **El cron de GitHub no disparó ni una vez** en la primera ventana de domingo:
  en repos nuevos las tareas programadas tardan en activarse y GitHub avisa que
  retrasa o descarta corridas cuando hay carga. Depender de que dispare 70
  veces una tarde era frágil.
* Nuevo workflow **Directo**: necesita arrancar una sola vez por ventana y se
  queda corriendo hasta 5 horas, recalculando cada 2 minutos y parando solo
  cuando cierra el último partido. Si el cron llega tarde, el resto de la tarde
  queda cubierta igual.
* **GitHub Pages pasa a publicar por rama** en lugar de por workflow: cada
  commit a `docs/` se ve de inmediato. Antes, los commits del bucle no habrían
  aparecido en el sitio hasta que el bucle terminara, horas después.
* Comando nuevo `python cli.py pendientes`, que dice cuántos partidos siguen
  abiertos. Es lo que usa el bucle para saber cuándo parar.

## alfa v0.4.0

Temas de equipo completos y comodidades de uso.

* **Tema completo por equipo**: elegir equipo ya no cambia un acento, cambia el
  fondo, las superficies, los bordes, el resplandor y las pastillas activas.
  Cada tema se genera mezclando el color del equipo con la base oscura y pasa
  una verificación de contraste; los 64 (32 equipos × casa/visita) la cumplen.
* **Tu partido al frente**: si elegiste equipo, su juego encabeza la lista de
  la semana con una cinta que lo marca.
* **Podio rediseñado**: en el teléfono es una lista compacta que se lee de un
  vistazo; en escritorio es una peana de verdad, con la plata a la izquierda,
  el oro al centro y más alto, y el bronce a la derecha.
* **Se queda donde estabas**: al recargar vuelve a la misma vista, la misma
  pestaña y la misma altura de la página.
* Pestañas con corredera deslizante, pegadas debajo del encabezado.
* Buscador en la tabla general y en la de la semana.
* Botón para volver arriba.
* La columna de nombres ya no se colapsa cuando la tabla se desborda.

## alfa v0.3.0

Rediseño completo y herramientas.

* Logo propio: escudo con balón, en el encabezado, como favicon y como icono
  de app al guardar el sitio en el teléfono (iOS y Android, con manifiesto).
* Marcador estilo transmisión: siglas y color de cada equipo, ganador marcado.
* **Modo equipo**: eliges tu equipo y el portal se tiñe con sus colores —los de
  casa si juega de local esa semana, los de visita si va de visitante.
* **Jugadores**: buscador entre los 34, ficha de cada quien con su línea por
  semana, su mejor semana y cuántas ha ganado, y un duelo para comparar a dos
  y ver en qué partidos difieren.
* Consenso en "quién le fue a quién": marca los partidos casi unánimes y los
  divididos.
* Todos los colores de equipo pasan por una verificación de contraste (WCAG
  4.5:1) contra el fondo: ninguno queda ilegible.

## alfa v0.2.0

Marcador en vivo.

* El navegador consulta los marcadores directo a ESPN cada 60 segundos, solo
  con la pestaña al frente y solo si la semana tiene partidos abiertos.
* La capa en vivo **nunca cierra un partido ni toca el conteo oficial**: eso lo
  decide CI. Si la consulta falla tres veces seguidas, se rinde y manda lo
  publicado. Así un error de la API jamás produce una tabla equivocada.
* El cron bajó de 15 a 5 minutos, que es el mínimo de GitHub Actions.
* El paso de publicación reintenta si otra corrida se le adelanta, en vez de
  fallar en rojo.

## alfa v0.1.0

Primera versión publicada.

* Lectura del Excel semanal, marcadores de ESPN, tabla de la semana y general.
* Podio, premios, ganadores por semana y escenarios.
* Modo jugador con memoria en el navegador.
* Publicación automática en GitHub Pages e imagen para WhatsApp.
