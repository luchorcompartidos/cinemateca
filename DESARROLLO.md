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
| Última versión (Release) | v0.0.1 — 2026-12-27 |
| Se conecta con | Google Sheets (planilla publicada como CSV, solo lectura) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |
| Guías del repo home que aplican | ESTANDAR-VERSIONES.md |

## 2. Etapa actual
**Etapa 1 — Migración desde NuevaPagina**
- Objetivo: la misma app en su propio repo, con el estándar de versiones.
- En curso: falta la prueba del usuario.

## 3. Pendientes (en orden: el primero es la próxima tarea)
1. Prueba del usuario (v0.0.1): abrir la app, ver que cargue el catálogo, buscar, filtrar y tocar el número de versión — listo cuando: todo funciona igual que en NuevaPagina.
2. Decidir qué hacer con la dirección vieja (`/NuevaPagina/`): dejarla, redirigirla a `/cinemateca/` o archivar el repo.
3. Sumar la fila de Cinemateca a la pestaña «Accesos» de Mi Panel.

## 4. Decisiones vigentes
- 2026-12-27 La migración no cambia el buscador ni el diseño; solo suma el número de versión y baja el encabezado para que la barra de zoom no lo tape. NuevaPagina queda intacta.
- 2026-12-27 `index-3.html` (variante vieja) no se publica acá: sigue en la historia de commits y en NuevaPagina.

## 5. Datos técnicos de esta app
- Archivos principales: `index.html` (Fuse.js y PapaParse desde cdnjs).
- Configuración: constante `CSV_URL` en `index.html`; columnas aceptadas en `COLUMNS`.
- Zoom guardado en localStorage (`cinemateca_zoom_level`), compartido con NuevaPagina por ser el mismo dominio.
- Cómo se publica: push a `main` → GitHub Pages («Deploy from a branch»).
- Cómo se prueba: Chrome sin pantalla con Playwright, simulando el CSV y la API de Releases.
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit; cambios que no tocan la app van sin release).
