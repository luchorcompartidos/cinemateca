/**
 * Cinemateca — intermediario de TMDB (Google Apps Script)
 *
 * La clave de TMDB queda guardada en las Propiedades del script: nunca viaja al navegador.
 * Solo deja pasar las consultas de lectura que usa la app (lista cerrada, ver RUTAS).
 *
 * Propiedad del script (Configuración del proyecto ⚙️ → Propiedades del script):
 *   CLAVE_TMDB   la «Clave de la API» o el «Token de acceso de lectura» de TMDB (sirve cualquiera de los dos)
 *
 * Implementar → Nueva implementación → Aplicación web
 *   Ejecutar como: Yo · Quién tiene acceso: Cualquier usuario
 */
const BASE = "https://api.themoviedb.org/3/";
const IDIOMA = "es-MX";
const PAIS = "AR";
const MAX_CONSULTAS = 24;   // por pedido
const TANDA = 12;           // consultas simultáneas a TMDB
const CACHE_SEG = 21600;    // 6 horas
const CACHE_VER = "3:";     // cambiar cuando cambian los datos que se guardan

const TIPO = {m: "movie", t: "tv"};
const numero = s => /^\d{1,9}$/.test(s);
const RUTAS = {
  // b.texto       buscar películas y series
  b: p => p[0] ? ["search/multi", {query: p.join(".").slice(0, 80), include_adult: "false"}] : null,
  // d.m.123       detalle completo de un título del eje
  d: p => TIPO[p[0]] && numero(p[1]) ? [TIPO[p[0]] + "/" + p[1],
        {append_to_response: (p[0] === "t" ? "aggregate_credits" : "credits") + ",keywords,recommendations,similar"}] : null,
  // k.t.1396      datos de un título relacionado: temas, duración y dónde verlo
  k: p => TIPO[p[0]] && numero(p[1]) ? [TIPO[p[0]] + "/" + p[1], {append_to_response: "keywords,watch/providers"}] : null,
  // p.17419       todo lo que hizo una persona
  p: p => numero(p[0]) ? ["person/" + p[0] + "/combined_credits", {}] : null,
  // c.10          películas de una saga
  c: p => numero(p[0]) ? ["collection/" + p[0], {}] : null,
  // t.m.12-34     títulos que tratan alguno de esos temas
  t: p => TIPO[p[0]] && /^\d{1,9}(-\d{1,9}){0,9}$/.test(p[1] || "") ? ["discover/" + TIPO[p[0]],
        {with_keywords: p[1].replace(/-/g, "|"), sort_by: "vote_count.desc", include_adult: "false"}] : null
};

function doGet(e){
  try{
    const clave = String(PropertiesService.getScriptProperties().getProperty("CLAVE_TMDB") || "").trim();
    if(!clave) return salida({ok: false, error: "Falta la propiedad CLAVE_TMDB en el script."});
    const q = String((e && e.parameter && e.parameter.q) || "");
    if(!q){   // prueba de conexión: comprueba que TMDB acepte la clave
      const r = UrlFetchApp.fetchAll([pedido("configuration", {}, clave)])[0];
      return salida(r.getResponseCode() === 200 ? {ok: true, app: "cinemateca-tmdb"}
        : {ok: false, error: r.getResponseCode() === 401 ? "TMDB no aceptó la clave: revisá CLAVE_TMDB." : "TMDB respondió " + r.getResponseCode()});
    }
    const ops = q.split("~");
    if(ops.length > MAX_CONSULTAS) return salida({ok: false, error: "Demasiadas consultas juntas."});
    return salida({ok: true, r: resolver(ops, clave)});
  } catch(err){
    // El mensaje de UrlFetch puede incluir la dirección con la clave: no se devuelve tal cual
    return salida({ok: false, error: "El intermediario no pudo consultar TMDB."});
  }
}

function resolver(ops, clave){
  const cache = CacheService.getScriptCache();
  const guardado = cache.getAll(ops.map(o => CACHE_VER + o));
  const res = ops.map(o => guardado[CACHE_VER + o] ? JSON.parse(guardado[CACHE_VER + o]) : null);
  let faltan = [];
  ops.forEach((o, i) => {
    if(res[i]) return;
    const p = o.split("."), ruta = RUTAS[p[0]] ? RUTAS[p[0]](p.slice(1)) : null;
    if(ruta) faltan.push({i: i, tipo: p[0], req: pedido(ruta[0], ruta[1], clave)});
    else res[i] = {e: 400};
  });
  for(let vuelta = 0; vuelta < 2 && faltan.length; vuelta++){
    const otraVez = [];
    for(let n = 0; n < faltan.length; n += TANDA){
      const grupo = faltan.slice(n, n + TANDA);
      UrlFetchApp.fetchAll(grupo.map(x => x.req)).forEach((r, j) => {
        const x = grupo[j], cod = r.getResponseCode();
        if(cod === 429 || cod >= 500){ res[x.i] = {e: cod}; otraVez.push(x); return; }
        if(cod !== 200){ res[x.i] = {e: cod}; return; }
        const dato = recortar(x.tipo, JSON.parse(r.getContentText()));
        res[x.i] = dato;
        const txt = JSON.stringify(dato);
        if(txt.length < 45000) try{ cache.put(CACHE_VER + ops[x.i], txt, CACHE_SEG); }catch(_){}
      });
    }
    faltan = otraVez;
    if(faltan.length && !vuelta) Utilities.sleep(1200);
  }
  return res;
}

function pedido(ruta, params, clave){
  const v4 = clave.length > 60;   // el token de lectura es largo; la clave de la API tiene 32 caracteres
  const p = Object.assign({language: IDIOMA}, params);
  if(!v4) p.api_key = clave;
  return {
    url: BASE + ruta + "?" + Object.keys(p).map(k => k + "=" + encodeURIComponent(p[k])).join("&"),
    headers: v4 ? {Authorization: "Bearer " + clave} : {},
    muteHttpExceptions: true
  };
}

/* Se devuelve solo lo que la app usa: menos datos y respuestas más rápidas. */
function titulo(x, tipo){
  return {id: x.id, t: (x.media_type || tipo) === "tv" ? "t" : "m", n: x.title || x.name, o: x.original_title || x.original_name,
    a: String(x.release_date || x.first_air_date || "").slice(0, 4), f: x.poster_path || "", g: x.genre_ids || (x.genres || []).map(g => g.id),
    v: x.vote_count || 0, p: x.vote_average || 0};
}
function temas(x){ const k = x.keywords || {}; return (k.keywords || k.results || []).map(y => [y.id, y.name]); }
function recortar(op, x){
  const soloTitulos = l => (l || []).filter(y => !y.media_type || y.media_type === "movie" || y.media_type === "tv");
  if(op === "b") return soloTitulos(x.results).slice(0, 10).map(y => titulo(y));
  if(op === "c") return {n: x.name, r: (x.parts || []).map(y => titulo(y, "movie"))};
  if(op === "t") return (x.results || []).map(y => titulo(y, y.first_air_date !== undefined || y.name ? "tv" : "movie"));
  if(op === "p") return {
    cast: soloTitulos(x.cast).map(y => Object.assign(titulo(y), {r: y.character || "", ep: y.episode_count || 0})),
    crew: soloTitulos(x.crew).map(y => Object.assign(titulo(y), {r: y.job || "", ep: y.episode_count || 0}))
  };
  const tipo = x.first_air_date !== undefined || x.name ? "tv" : "movie";
  const s = Object.assign(titulo(x, tipo), {s: x.overview || "", gn: (x.genres || []).map(g => g.name), k: temas(x)});
  if(op === "k"){
    s.d = x.runtime || 0;   // duración en minutos (películas), para reconocer los cortos
    const w = ((x["watch/providers"] || {}).results || {})[PAIS] || {};
    const nombres = l => (l || []).map(y => y.provider_name);
    s.w = Array.from(new Set(nombres(w.flatrate).concat(nombres(w.free), nombres(w.ads))));
    s.wa = Array.from(new Set(nombres(w.rent).concat(nombres(w.buy))));
    return s;
  }
  s.saga = x.belongs_to_collection ? x.belongs_to_collection.id : 0;
  s.crea = (x.created_by || []).map(y => [y.id, y.name]);
  const c = x.credits || x.aggregate_credits || {};
  s.elenco = (c.cast || []).slice(0, 12).map(y => [y.id, y.name, y.character || ((y.roles || [])[0] || {}).character || ""]);   // con su personaje
  s.equipo = [];
  (c.crew || []).forEach(y => (y.jobs || [{job: y.job, episode_count: 0}]).forEach(j => {
    if(/^(Director|Screenplay|Writer|Novel|Original Story|Story)$/.test(j.job)) s.equipo.push([y.id, y.name, j.job, j.episode_count || 0]);
  }));
  s.equipo = s.equipo.sort((a, b) => b[3] - a[3]).slice(0, 12);
  s.rec = ((x.recommendations || {}).results || []).map(y => titulo(y, tipo));
  s.sim = ((x.similar || {}).results || []).map(y => titulo(y, tipo));
  return s;
}

function salida(o){ return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
