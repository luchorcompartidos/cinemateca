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
| Última versión (Release) | v0.0.3 — 2026-12-27 |
| Se conecta con | TMDB (con un Apps Script propio que guarda la clave) y Google Sheets (planilla publicada como CSV, solo lectura) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |
| Guías del repo home que aplican | ESTANDAR-VERSIONES.md |

## 2. Etapa actual
**Etapa 2 — Descubrir relacionados con TMDB**
- Objetivo: a partir de favoritos o de cualquier título, encontrar relacionados en internet, con nivel y motivo automáticos. La búsqueda en la planilla se conserva.
- En curso: conectado y probado con datos reales; falta la prueba del usuario.

## 3. Pendientes (en orden: el primero es la próxima tarea)
1. Prueba del usuario (v0.0.3): usar Descubrir con sus favoritos en el celular y anotar relacionados que sobran, que faltan o con un nivel que no convence — listo cuando: los niveles le resultan razonables con 5 títulos distintos.
2. Si algo no convence: pesos en `buscarRelacionados`, cortes en `c.nivel`, temas ignorados en `TEMAS_VAGOS`, traducciones en `TEMAS_ES`.
3. Sumar la fila de Cinemateca a la pestaña «Accesos» de Mi Panel.
4. Ideas sin decidir: botón para copiar un título descubierto como fila de la planilla.

## 4. Decisiones vigentes
- 2026-12-27 La migración no cambia el buscador ni el diseño; solo suma el número de versión y baja el encabezado para que la barra de zoom no lo tape. NuevaPagina queda intacta: se conserva como versión vieja, solo con planilla.
- 2026-12-27 `index-3.html` (variante vieja) no se publica acá: sigue en la historia de commits y en NuevaPagina.

- 2026-12-27 (v0.0.2) Por defecto se busca en TMDB («Descubrir»); la planilla es la alternativa («Mi planilla»). Sin conexión configurada abre en la planilla.
- 2026-12-27 La clave de TMDB no va en el código (el repo es público y la pueden usar otras personas): vive en las Propiedades de un Apps Script que solo deja pasar una lista cerrada de consultas de lectura.
- 2026-12-27 Motivos y niveles se calculan con reglas, sin IA: las condiciones de TMDB no permiten usar sus datos en apps basadas en IA ni guardarlos más de 6 meses. Uso personal, sin fines comerciales. El crédito a TMDB y a JustWatch no se saca.

- 2026-12-27 (v0.0.3) La dirección del Apps Script va fija en `TMDB_URL_FIJA` (no es secreta). Las palabras de tono de TMDB («dark», «audacious») no cuentan como tema, y un único tema suelto no alcanza para relacionar.

## 5. Datos técnicos de esta app
- Archivos principales: `index.html` (Fuse.js y PapaParse desde cdnjs).
- Configuración: constante `CSV_URL` en `index.html`; columnas aceptadas en `COLUMNS`.
- Zoom guardado en localStorage (`cinemateca_zoom_level`), compartido con NuevaPagina por ser el mismo dominio.
- Cómo se publica: push a `main` → GitHub Pages («Deploy from a branch»).
- Descubrir: `TMDB_URL_FIJA` (dirección del script) o la pegada en el dispositivo (`cinemateca_tmdb_url`); favoritos en `cinemateca_favoritos`. Consultas del script: `b` buscar, `d` detalle, `k` temas y plataformas, `p` persona, `c` saga, `t` títulos por tema.
- Si cambia `apps-script/Codigo.gs`, el usuario tiene que pegarlo e implementar una versión nueva: conviene resolver los cambios en `index.html`.
- Cómo se prueba: `python3 pruebas/app.py` (Playwright; corre el `Codigo.gs` real contra el TMDB inventado de `pruebas/simulador.js`).
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit; cambios que no tocan la app van sin release).
