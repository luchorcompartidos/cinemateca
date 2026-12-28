# Cinemateca

Buscador de películas y series: descubre títulos relacionados con tus favoritos y busca en tu propio catálogo.

App: https://luchorcompartidos.github.io/cinemateca/

- **Descubrir** (por defecto): elegís uno o varios títulos y busca relacionados en TMDB, con el nivel y el motivo del vínculo. El nivel sale de lo que comparten (autoría, saga, temas, elenco), no de la popularidad. Con palabras o temas («drogas», «prisión») se acota a los que coinciden con al menos una; también valen personas y personajes («Vince Gilligan», «Carol Sturka»), y se puede sumar el año de estreno («1990-1999», «desde 2010»). La ficha muestra temática, género, actores y personajes, autores y tags, tanto de los resultados como de los títulos elegidos.
- **Mi planilla**: el catálogo propio, desde una planilla de Google publicada como CSV.
- **Calificaciones**: en la ficha de cualquier título, de 1 a 5 (5 = excelente). Se ve el promedio de todos los que lo calificaron. No hay usuarios: cada dispositivo cuenta como una persona.

La versión anterior, solo con planilla, sigue en `luchorcompartidos/NuevaPagina`.

## Conectar con TMDB

La clave queda en tu cuenta de Google y nunca llega al navegador. El mismo script guarda las calificaciones, en sus propiedades `NOTAS_0`, `NOTAS_1`… (no hay que crearlas ni editarlas).

1. En [script.google.com](https://script.google.com), **Nuevo proyecto**: borrá lo que trae y pegá [`apps-script/Codigo.gs`](apps-script/Codigo.gs). Guardá.
2. **Configuración del proyecto ⚙️ → Propiedades del script → Agregar propiedad**: `CLAVE_TMDB`, con tu clave como valor.
3. **Implementar → Nueva implementación → ⚙️ → Aplicación web**, con *Ejecutar como: Yo* y *Quién tiene acceso: Cualquier usuario*. Autorizá y copiá la URL que termina en `/exec`.
4. En la app, **Descubrir** → pegá la URL → **Probar y guardar**.

**Actualizar el script** (cuando cambia `Codigo.gs`): abrí el proyecto, reemplazá todo por el [`Codigo.gs`](apps-script/Codigo.gs) nuevo y guardá. Después, **Implementar → Gestionar implementaciones → ✏️ → Versión: Nueva versión → Implementar**. Así la dirección sigue siendo la misma.

## Créditos

This product uses the TMDB API but is not endorsed or certified by TMDB. Plataformas: datos de JustWatch.
