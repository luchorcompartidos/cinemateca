# DESARROLLO — Cinemateca

> Se carga solo en cada chat (lo importa `CLAUDE.md`). Por eso: **corto**, idealmente menos de una página.
> Solo lo vigente. Lo terminado y el historial van a `CHANGELOG.md` (no se lee salvo necesidad).
> Lecciones que sirven para otras apps: `plantilla/GUIA-TECNICA.md` del repo home, no acá.

---

## 1. Ficha rápida
| Campo | Valor |
|---|---|
| App | Cinemateca (buscador de películas y series) |
| Repo | luchorcompartidos/cinemateca |
| URL publicada | https://luchorcompartidos.github.io/cinemateca/ |
| Tipo | Web HTML (un solo archivo, `index.html`) |
| Estado | Prototipo (a confirmar por el usuario) |
| Última versión (Release) | v0.0.11 — 2026-12-27 |
| Se conecta con | TMDB (con un Apps Script propio que guarda la clave y las calificaciones) y Google Sheets (planilla publicada como CSV, solo lectura) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |
| Guías del repo home que aplican | ESTANDAR-VERSIONES.md |

## 2. Etapa actual
**Etapa 2 — Descubrir relacionados con TMDB**
- Objetivo: a partir de favoritos o de cualquier título, encontrar relacionados en internet, con nivel y motivo automáticos. La búsqueda en la planilla se conserva.
- En curso: niveles calibrados con la planilla; temas, personas, personajes y año para acotar, y ficha con los mismos datos que la planilla, también para el título elegido (v0.0.10). Calificación de 1 a 5 con promedio entre dispositivos (v0.0.11): programada y probada con el simulador; falta que el usuario actualice el Apps Script para que haya promedio.

## 3. Pendientes (en orden: el primero es la próxima tarea)
1. Actualizar el Apps Script (lo hace el usuario, pasos en README) y calificar un título desde dos dispositivos — listo cuando: los dos ven el mismo promedio con 2 calificaciones. Si funciona, sumar a `GUIA-TECNICA.md` del repo home cómo guardar datos compartidos sin login en las Propiedades del script.
2. Prueba del usuario: usar Descubrir con sus favoritos en el celular, acotar con temas, personas y años y anotar relacionados que sobran, que faltan, con un nivel que no convence o palabras que no reconocen lo que deberían — listo cuando: los niveles y las palabras le resultan razonables con 5 títulos distintos.
3. Si algo no convence: `ALTO`, `MUY_ALTO`, `AUTOR`, `AUTOR_PLENO`, `PISO_AUTOR` y `LUGARES`; temas ignorados en `TEMAS_VAGOS`, traducciones en `TEMAS_ES`. En las palabras: `SINONIMOS`, `FAMILIAS` y `AMBIGUAS`. Comparar antes y después con `pruebas/calibrar.html`.
4. Sumar la fila de Cinemateca a la pestaña «Accesos» de Mi Panel.
5. Ideas sin decidir: login opcional (Firebase, proyecto propio) para ver las calificaciones propias en todos los dispositivos, que hoy cuentan por separado; botón para copiar un título descubierto como fila de la planilla; usar el nivel de la planilla cuando la fila nombra al título elegido; empezar la búsqueda por una persona, sin elegir un título (el script hoy descarta a las personas en `b`).

## 4. Decisiones vigentes
- 2026-12-27 NuevaPagina queda intacta, como versión vieja solo con planilla (ahí sigue también `index-3.html`).
- 2026-12-27 (v0.0.2) Por defecto se busca en TMDB («Descubrir»); la planilla es la alternativa («Mi planilla»). Sin conexión configurada abre en la planilla.
- 2026-12-27 La clave de TMDB no va en el código (el repo es público y la pueden usar otras personas): vive en las Propiedades de un Apps Script que solo deja pasar una lista cerrada de consultas de lectura.
- 2026-12-27 Motivos y niveles se calculan con reglas, sin IA: las condiciones de TMDB no permiten usar sus datos en apps basadas en IA ni guardarlos más de 6 meses. Uso personal, sin fines comerciales. El crédito a TMDB y a JustWatch no se saca.
- 2026-12-27 (v0.0.3) La dirección del Apps Script va fija en `TMDB_URL_FIJA` (no es secreta). Las palabras de tono de TMDB («dark», «audacious») no cuentan como tema, y un único tema suelto no alcanza para relacionar.
- 2026-12-27 (v0.0.4) El nivel mide solo el vínculo. Los votos de TMDB dicen cuánta gente vio algo, no cuánto se relaciona: desempatan el orden y eligen entre candidatos débiles (un tema o un actor en común), pero no bajan el nivel ni descartan obras del mismo autor (se les pide año y póster).
- 2026-12-27 (v0.0.4) Compartir director, creador, guionista o autor de la obra original es como mínimo «Alto», igual que en la planilla. Si la misma persona creó las dos series, o escribió y dirigió las dos películas, alcanza con que coincida algo más para «Muy alto». En una serie ajena hacen falta 6 capítulos.
- 2026-12-27 (v0.0.4) Un corto no es un vínculo menor: conserva el nivel, lleva etiqueta y se puede ocultar. De los 80 títulos que se comparan, 32 son para obras del mismo autor (20 por autor), 32 para obras de otros y 16 por tema.
- 2026-12-27 (v0.0.6) Las palabras acotan la búsqueda por título (tienen que cumplirse las dos cosas); entre palabras alcanza con una, como en la planilla. No cambian el nivel, que sigue midiendo el vínculo con el título: dentro de cada nivel van primero los que coinciden con más palabras.
- 2026-12-27 (v0.0.6) TMDB etiqueta de forma despareja: además de los temas se miran título, sinopsis, planilla y género, y los que no tienen temas ni sinopsis se avisan aparte. Con palabras se comparan más títulos (`LUGARES_PALABRA`); para esos, la palabra vale como segunda coincidencia si comparten otro tema con el título (Breaking Bad + «prisión» pasó de sumar 2 a sumar 11). Cada palabra se evalúa sola (`vale()`) y se busca de a una (v0.0.7): agregar otra nunca quita resultados.
- 2026-12-27 (v0.0.8) El año de estreno se escribe en el cuadro de las palabras, pero se exige además de ellas; entre períodos alcanza con uno, y «desde» más «hasta» se unen. En las series es el año en que empezaron. «años 90» sigue siendo un tema (época en que transcurre) y se rotula «ambientada en…»; «los 90» o «1990-1999» es el estreno.
- 2026-12-27 (v0.0.8) El título de referencia no se marca favorito solo: lleva su ☆ al lado y también en las sugerencias. Así los favoritos no se llenan con títulos usados para probar.
- 2026-12-27 (v0.0.9) La ficha de Descubrir sigue el orden de la ficha de la planilla. «Temática» son los temas de TMDB traducidos; los que no tienen traducción van en «Tags de TMDB». Actores y autores se piden recién al abrir la ficha.
- 2026-12-27 (v0.0.9) Una persona o un personaje se escribe en el cuadro de las palabras. Si lo escrito es un tema, manda el tema («guerra» no es un apellido). Si la persona está en el título elegido, se suma todo lo que hizo, aunque no comparta nada más; si no está, se buscan los elencos de los relacionados y lo que se suma tiene que compartir algo con el título. No cambia el nivel.
- 2026-12-27 (v0.0.10) El título elegido se ve como la fila de la que se lo eligió (póster, año y tipo) y al tocarlo abre su ficha; antes tocarlo lo quitaba. Quitar es la ✕ aparte o el botón de la ficha. Su ficha no lleva nivel ni motivo, porque es el punto de partida.
- 2026-12-27 (v0.0.11) Los favoritos arrancan siempre colapsados, con la cantidad a la vista; no se recuerda si quedaron abiertos.
- 2026-12-27 (v0.0.11) Calificación de 1 (la más baja) a 5 (Excelente), con números porque la estrella ya es «favorito». Sin login: cada dispositivo cuenta como una persona, con un código al azar. El promedio incluye la propia, se ve en tarjetas, sugerencias, título elegido, planilla y ficha, y no cambia el nivel ni el orden. El script nunca devuelve quién puso cada una.

## 5. Datos técnicos de esta app
- Archivos principales: `index.html` (Fuse.js y PapaParse desde cdnjs).
- Configuración: constante `CSV_URL` en `index.html`; columnas aceptadas en `COLUMNS`.
- Zoom guardado en localStorage (`cinemateca_zoom_level`), compartido con NuevaPagina por ser el mismo dominio.
- Cómo se publica: push a `main` → GitHub Pages («Deploy from a branch»).
- Descubrir: `TMDB_URL_FIJA` (dirección del script) o la pegada en el dispositivo (`cinemateca_tmdb_url`); favoritos en `cinemateca_favoritos`, filtro de cortos en `cinemateca_sin_cortos`. Consultas del script: `b` buscar, `d` detalle, `k` temas, duración y plataformas, `p` persona, `c` saga, `t` títulos por tema (hasta 10 ids, unidos por «o»: no puede pedir «este tema y además este otro»).
- Palabras: `palabraDe()` dice qué abarca lo escrito y `porque()` por qué coincide un título: primero `enGente()` (personas y personajes) y después `porTexto()` (temas, título, sinopsis, planilla, género). Los ids de TMDB para buscarlas se aprenden de los títulos ya consultados (`idsDe`).
- Personas: `gente()` arma el índice con los `d` y `p` ya consultados. Con el Apps Script anterior, `d` no trae personajes y la ficha los saca de `p`.
- Ficha: `abrirRelacionado()` arma las dos. `abrirElegido()` abre la del título elegido con lo ya consultado (`d`) y la completa con `k` (duración y plataformas).
- Calificaciones: `notas` (`cinemateca_notas`, `{clave: {v: la mía, s: la que tiene el script}}`), `promedios` y `sincronizarNotas()`. Script: `?cal=1` devuelve `{clave: [suma, cantidad]}`; `doPost` recibe `{yo: código, n: {clave: 0 a 5}}` (0 = quitar) y guarda todo junto en las Propiedades `NOTAS_0…` (hasta 40 trozos de 8000 caracteres: cada propiedad admite 9 KB y el proyecto deja editar 50). Lo pendiente se manda solo. La clave es la de TMDB (`m.680`); una fila de la planilla la busca al abrir su ficha (`cinemateca_filas`) y, si TMDB no la tiene, usa nombre y año (`x.titulo-1950`).
- Años: `leerAnios()` separa los períodos (`PERIODOS`) del resto de lo escrito. Se filtra con el año que ya trae cada título; el script no puede buscar por año.
- Si cambia `apps-script/Codigo.gs`, el usuario tiene que pegarlo e implementar una versión nueva: conviene resolver los cambios en `index.html`. La que informa la duración (para reconocer cortos) está implementada desde el 2026-12-27; la que manda los personajes (`CACHE_VER` «3:») y guarda las calificaciones está subida y falta que el usuario la implemente. Mientras tanto, cada calificación queda en su dispositivo y la app lo avisa.
- Cómo se prueba: `python3 pruebas/app.py` (Playwright; corre el `Codigo.gs` real contra el TMDB inventado de `pruebas/simulador.js`).
- Cómo se calibra: `pruebas/calibrar.html` (publicada) compara los niveles con la planilla usando TMDB real y sin que la app vea la planilla. Para probar una versión antes de publicarla: copiar `index.html` a `pruebas/proxima.html`, subir con `[skip release]`, abrir `calibrar.html?app=proxima.html` y borrar la copia al publicar. Con `&palabras=drogas,prisión` muestra qué deja y qué suma cada palabra (`drogas|armas` las prueba juntas). Al volver a subirla, `app=proxima.html%3Fv%3D2`: si no, el navegador usa la copia anterior.
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit; cambios que no tocan la app van sin release).
