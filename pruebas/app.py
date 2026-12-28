# Prueba de punta a punta. Necesita Playwright y fuse.min.js / papaparse.min.js en /tmp.
from playwright.sync_api import sync_playwright as P
import subprocess,time,os,json
D=os.path.dirname(os.path.abspath(__file__)); srv=subprocess.Popen(['node',D+'/simulador.js']); time.sleep(1)
GAS='https://script.google.com/macros/s/AKprueba_1-2/exec'
csv='''Título,Plataforma,Año,Tipo,Tags,Nivel de vínculo,Motivo del vínculo
Better Call Saul,Netflix,2015,Serie,BREAKING_BAD,Muy alto,Spin-off directo
Malcolm in the Middle,NO,2000,Serie,COMEDIA,Medio,Actor en común
Título raro,NO,1950,Película,X,Medio,Nada
'''
ok=0
def ver(c,t):
    global ok
    print(('OK  ' if c else 'MAL ')+t); ok+=0 if c else 1
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server'])
    for w in (360,1200):
        cx=b.new_context(viewport={'width':w,'height':800}); g=cx.new_page(); er=[]; caido=[False]; viejo=[False]
        g.on('pageerror',lambda e:er.append(str(e)))
        cx.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
        cx.route('**/pub?output=csv*',lambda r:r.fulfill(body=csv,content_type='text/csv',headers={'access-control-allow-origin':'*'}))
        cx.route('**/api.github.com/**',lambda r:r.fulfill(json=[]))
        for f in ('fuse.min.js','papaparse.min.js'): cx.route('**/'+f,lambda r,q,f=f:r.fulfill(path='/tmp/'+f,content_type='text/javascript'))
        def gas(r):
            if caido[0]: return r.abort()
            if r.request.method=='POST':   # el Apps Script anterior no recibe calificaciones, y a «cal» contesta con la prueba de conexión
                if viejo[0]: return r.abort()
                x=cx.request.post('http://localhost:8765/gas',data=r.request.post_data); return r.fulfill(body=x.body(),content_type='application/json',headers={'access-control-allow-origin':'*'})
            q=r.request.url.split('?',1); q=q[:1] if viejo[0] and 'cal=' in q[-1] else q; x=cx.request.get('http://localhost:8765/gas'+('?'+q[1] if len(q)>1 else ''))
            r.fulfill(body=x.body(),content_type='application/json',headers={'access-control-allow-origin':'*'})
        cx.route('https://script.google.com/**',gas)
        cx.request.get('http://localhost:8765/gas?borrar'); g.goto('http://localhost:8765/'); g.wait_for_timeout(700)
        ver(g.is_visible('#searchInput') and not g.is_visible('#dInput'),'sin conectar abre en la planilla')
        ver(g.locator('#results .card').count()==3,'planilla carga')
        g.click('#modoTmdb'); ver(g.is_visible('#dConectar'),'pide conectar')
        g.fill('#dUrl','https://malo.com/exec'); g.click('#dUrlOk'); ver('no parece' in g.inner_text('#dUrlMsg'),'rechaza otra dirección')
        g.fill('#dUrl',GAS); g.click('#dUrlOk'); g.wait_for_selector('#dInput'); 
        g.reload(); g.wait_for_timeout(600); ver(g.is_visible('#dInput') and not g.is_visible('#searchInput'),'conectada abre en TMDB')
        g.screenshot(path=f'/tmp/a{w}.png')
        g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); ver('Alguien' not in g.inner_text('#dSug'),'sugiere solo títulos'); g.locator('#dSug button').first.click()
        g.wait_for_selector('#dRes .card'); tx=g.inner_text('#dRes'); tit=g.locator('#dRes .title').all_inner_texts(); print('   ',tit)
        print('   ',g.locator('#dRes .card').first.inner_text().replace('\n',' | '))
        ver(tit[0].startswith('Better Call Saul'),'primero el más vinculado'); ver('Late Show' not in tx,'sin entrevistas')
        ver('Vince Gilligan (creación)' in tx and 'cartel narco' in tx and 'stinger' not in tx,'motivos'); ver('Sicario' in tx,'película por tema desde una serie')
        ver(g.locator('#dRes .d-marca').count()==2,'marca lo de la planilla')
        carta=lambda t:g.locator('#dRes .card',has=g.locator('.title',has_text=t)).first.inner_text().lower()
        nivel=lambda t:g.locator('#dRes .card',has=g.locator('.title',has_text=t)).first.locator('.d-nivel').inner_text().lower()
        ver(nivel('Obra poco vista')=='alto','mismo autor con 3 votos: Alto'); ver('Ficha sin póster' not in tx and 'Obra sin estrenar' not in tx,'sin póster o sin estrenar no aparece')
        ver('vince gilligan (dirección y guion)' in carta('El Camino') and nivel('El Camino')=='muy alto','autoría plena: dirección y guion')
        ver(g.locator('#dRes .card',has_text='Better Call Saul').count()==2 and g.locator('#dRes .card',has=g.locator('.d-marca'),has_text='Better Call Saul').count()==1,'mismo nombre: marca solo la serie')
        o=['medio','medio-alto','alto','muy alto']; n=[o.index(x.lower()) for x in g.locator('#dRes .d-nivel').all_inner_texts()]; ver(n==sorted(n,reverse=True),'ordena por nivel')
        ver(nivel('Corto del autor')=='alto' and 'corto' in carta('Corto del autor').split('\n') and 'película' not in carta('Corto del autor'),'corto: conserva el nivel y lleva etiqueta')
        ver(g.locator('#dRes .d-corto').count()==2 and 'corto' in carta('Corto sin etiqueta').split('\n') and 'película' in carta('Larga etiquetada'),'corto por duración o, si falta, por palabra clave')
        ver('vince gilligan (dirección de 4 capítulos)' in carta('Serie ajena') and 'vince gilligan (creación); género en común: género 18' in carta('Pluribus'),'el motivo explica el nivel: capítulos y géneros')
        ver(nivel('Serie ajena')=='medio-alto','unos pocos capítulos de una serie ajena: no llega a Alto por eso')
        # Acotar por palabras o temas
        fin=lambda:g.wait_for_function("!/Buscando|Comparando/.test(document.getElementById('dStatus').textContent)")
        tits=lambda:g.locator('#dRes .title').all_inner_texts(); antes=tits(); est=g.inner_text('#dStatus')
        ver(g.is_visible('#dAcotar') and g.locator('#dPalFrec .chip',has_text='cartel narco (').count()==1,'ofrece los temas frecuentes'); ver('Penal de Albuquerque' not in antes,'sin palabras no aparece lo que falta')
        g.fill('#dPalInput','pris'); ver('prisión (2)' in g.locator('#dPalSug .chip').all_inner_texts(),'sugiere con la palabra del usuario y la cantidad')
        g.fill('#dPalInput','prision'); g.press('#dPalInput','Enter'); fin(); l=tits(); ver(sorted(x.split(' The ')[0].strip() for x in l)==['Los Soprano','Motín en Santa Fe','Penal de Albuquerque','Sicario'],'queda solo lo vinculado con la palabra, y suma títulos nuevos')
        ver('por tus palabras: prisión (cárcel).' in carta('Sicario'),'dice por qué tema coincide'); ver('prisión (en la sinopsis)' in carta('Los Soprano'),'también mira la sinopsis')
        ver('con breaking bad: temas en común' in carta('Penal'),'lo que suma también se relaciona con el título'); ver(g.inner_text('#dPalSel')=='prisión ✕' and g.input_value('#dPalInput')=='','la palabra queda como chip')
        ver(nivel('Motín')=='medio','un tema en común más la palabra alcanza, con nivel Medio; solo la palabra, no')
        ver('Otro no tiene temas ni sinopsis' in g.inner_text('#dStatus') and 'Obra poco vista' not in tits(),'avisa cuántos no tienen datos'); g.locator('#dTipo .chip',has_text='Sumar los que no tienen datos (1)').click(); ver('Obra poco vista' in tits(),'y los suma si se pide'); g.locator('#dTipo .chip',has_text='Sumar los que no tienen datos (1)').click()
        ver('ver los 4 títulos' in g.inner_text('#dPalVer').lower(),'dice cuántos quedan junto a las palabras')
        g.screenshot(path=f'/tmp/p{w}.png',full_page=True)
        corto_=lambda:[x.split(' The ')[0].strip() for x in tits()]; ver(corto_()==['Los Soprano','Sicario','Penal de Albuquerque','Motín en Santa Fe'],'con una palabra, el orden de siempre')
        g.fill('#dPalInput','antihéroe,'); fin(); l=corto_(); ver(g.locator('#dPalSel .chip').count()==2 and [x for x in l if x in ('Sicario','Penal de Albuquerque')]==['Penal de Albuquerque','Sicario'] and nivel('Penal')==nivel('Sicario'),'la coma agrega otra; en cada nivel, primero lo que coincide con más')
        g.locator('#dPalSel .chip',has_text='prisión').click(); fin(); ver('Sicario' not in corto_() and 'Ozark' in corto_(),'quitar una palabra')
        g.click('#dPalLimpiar'); ver(tits()==antes and g.inner_text('#dStatus')==est,'limpiar deja todo como estaba')
        g.fill('#dPalInput','armas'); g.press('#dPalInput','Enter'); fin(); ver(g.locator('#dRes .card').count()==0 and 'Ningún título relacionado coincide' in g.inner_text('#dRes'),'«arma un plan» no cuenta como armas, y avisa si no queda nada'); g.click('#dPalLimpiar')
        g.fill('#dPalInput','cartel narco prisión'); g.press('#dPalInput','Enter'); fin(); g.click('#dPalLimpiar'); g.fill('#dPalInput','mafia prisión'); g.press('#dPalInput','Enter'); fin(); ver(g.locator('#dPalSel .chip').count()==2,'dos temas separados por espacio son dos palabras'); g.click('#dPalLimpiar')
        g.locator('#dPalFrec .chip',has_text='cartel narco (').click(); fin(); n1=g.locator('#dRes .card').count(); ver(0<n1<len(antes) and 'active' in g.locator('#dPalFrec .chip',has_text='cartel narco (').get_attribute('class'),'elegir un tema frecuente'); g.locator('#dPalFrec .chip',has_text='cartel narco (').click(); ver(tits()==antes,'y quitarlo')
        # Personas y personajes, en el mismo cuadro
        def pone(x): g.fill('#dPalInput',x); g.press('#dPalInput','Enter'); fin(); return corto_()
        g.fill('#dPalInput','gilli'); l=g.locator('#dPalSug .chip').all_inner_texts(); ver(len(l)==1 and l[0].startswith('Vince Gilligan ('),'sugiere personas '+str(l)); g.fill('#dPalInput','saul good'); g.fill('#dPalInput','jimm'); l=g.locator('#dPalSug .chip').all_inner_texts(); ver(l==['Jimmy, personaje (1)'],'sugiere personajes '+str(l))
        l=pone('bob odenkirk'); ver(l==['Better Call Saul'] and 'por tus palabras: bob odenkirk (actuación).' in carta('Better Call Saul') and g.inner_text('#dPalSel')=='Bob Odenkirk ✕','por actor '+str(l)); ver('no tiene temas' not in g.inner_text('#dStatus'),'con una persona no hay dudas por falta de temas'); g.click('#dPalLimpiar'); ver(tits()==antes,'y al limpiar vuelve')
        l=pone('jimmy'); ver(l==['Better Call Saul'] and 'jimmy (personaje de bob odenkirk)' in carta('Better Call Saul'),'por personaje '+str(l)); g.click('#dPalLimpiar')
        l=pone('gilligan'); ver('Pluribus' in l and 'Ozark' not in l and 'gilligan (vince gilligan, creación, dirección y guion)' in carta('Pluribus') and 'dirección en 4 capítulos' in carta('Serie ajena'),'por autor y solo con el apellido'); g.click('#dPalLimpiar')
        l=pone('Giancarlo Esposito'); ver(l==['Comedia del séptimo'] and nivel('Comedia')=='medio' and 'comparten a giancarlo esposito (actuación)' in carta('Comedia'),'busca también a los secundarios del título '+str(l)); g.fill('#dPalInput','2003,'); fin(); ver(corto_()==['Comedia del séptimo'],'persona y año'); g.locator('#dPalSel .chip',has_text='Giancarlo').click(); fin(); ver('Comedia del séptimo' not in tits(),'sin la persona no queda'); g.click('#dPalLimpiar'); ver(tits()==antes,'y al limpiar vuelve otra vez')
        l=pone('emily blunt'); ver(sorted(l)==['Drive','Motín en Santa Fe','Sicario'] and g.inner_text('#dPalSel')=='Emily Blunt ✕','busca a alguien que no está en el título elegido '+str(l)); g.click('#dPalLimpiar'); l=pone('kate macer'); ver(l==['Sicario'] and 'kate macer (personaje de emily blunt)' in carta('Sicario'),'personaje de alguien que no está en el título elegido '+str(l)); g.click('#dPalLimpiar'); l=pone('kim wexler'); ver(l==['Better Call Saul'],'y en una serie '+str(l)); g.click('#dPalLimpiar'); l=pone('nadie conocido'); ver(l==[] and 'Ningún título relacionado coincide' in g.inner_text('#dRes'),'avisa si no hay nadie con ese nombre'); g.click('#dPalLimpiar'); ver(tits()==antes,'nada cambió')
        pone('giancarlo esposito'); g.click('#dPalLimpiar'); l=pone('género 35'); ver('Comedia del séptimo' not in l,'lo que sumó una persona no aparece con otra palabra '+str(l)); g.click('#dPalLimpiar')
        # Año de estreno, junto con las palabras
        anio=lambda:[int(m.split(' ·')[0]) for m in g.locator('#dRes .meta-line:not(.d-nota)').all_inner_texts()]
        g.fill('#dPalInput','2015'); l=g.locator('#dPalSug .chip').all_inner_texts(); ver([x.split(' (')[0] for x in l]==['estreno 2015','estreno 2010–2019','estreno desde 2015','estreno hasta 2015'],'al escribir un año ofrece el año, la década, desde y hasta'); g.press('#dPalInput','Enter'); fin()
        ver(set(anio())=={2015} and 'estreno 2015' in g.inner_text('#dStatus') and g.inner_text('#dPalSel')=='estreno 2015 ✕','acota por año'); g.screenshot(path=f'/tmp/y{w}.png',full_page=True); g.click('#dPalLimpiar'); ver(tits()==antes,'y al limpiar vuelve todo')
        g.fill('#dPalInput','prisión 2000-2009'); g.press('#dPalInput','Enter'); fin(); ver(sorted(anio())==[2001,2005] and g.locator('#dPalSel .chip').count()==2,'palabra y período: se cumplen los dos'); g.click('#dPalLimpiar')
        g.fill('#dPalInput','desde 2000,'); fin(); g.fill('#dPalInput','hasta 2010,'); fin(); ver(g.inner_text('#dPalSel')=='estreno 2000–2010 ✕' and all(2000<=a<=2010 for a in anio()),'desde y hasta arman un período'); g.click('#dPalLimpiar')
        g.fill('#dPalInput','años 90'); l=g.locator('#dPalSug .chip').all_inner_texts(); ver(l[0].startswith('estreno 1990–1999 (') and l[1].startswith('ambientada en los años 90 ('),'distingue el estreno de la época de la historia'); g.fill('#dPalInput','')
        casos={'1999':'1999|','entre 1990 y 1995':'1990–1995|','1990 a 1995':'1990–1995|','1990-95':'1990–1995|','década del 80':'1980–1989|','los 90':'1990–1999|','antes de 1980':'hasta 1979|','después de 2010':'desde 2011|','2010 en adelante':'desde 2010|','drogas en 1999':'1999|drogas','blade 2049':'|blade 2049','años 2000':'|años 2000','desde 1990 hasta 1999':'1990–1999|','los 10 mandamientos':'|los 10 mandamientos','guerra civil':'|guerra civil','1990s':'1990–1999|','año 2001':'2001|','desde el 2000':'desde 2000|'}
        mal={k:v for k,v in ((k,g.evaluate("t=>{const r=leerAnios(t);return r.anios.map(p=>p.txt).join()+'|'+r.resto}",k)) for k in casos) if v!=casos[k]}; ver(not mal,'entiende las formas de escribir años '+str(mal))
        # Favorito desde el inicio: en las sugerencias y en el título elegido
        e=g.locator('#dEje .d-fav').first; ver(e.get_attribute('aria-pressed')=='false','el título elegido tiene su estrella y no se marca solo'); e.click(); ver(g.inner_text('#dFavsBtn').lower()=='tus favoritos (1) ▾' and g.get_attribute('#dFavsBtn','aria-expanded')=='false' and not g.is_visible('#dFavsLista'),'los favoritos arrancan colapsados, con la cantidad'); g.screenshot(path=f'/tmp/f0{w}.png'); g.click('#dFavsBtn'); g.screenshot(path=f'/tmp/f1{w}.png'); ver('Breaking Bad' in g.inner_text('#dFavs') and g.get_attribute('#dFavsBtn','aria-expanded')=='true' and g.locator('#dEje .d-fav').first.get_attribute('aria-pressed')=='true' and tits()==antes,'se expanden, y se marca sin volver a buscar'); g.locator('#dEje .d-fav').first.click(); ver('Breaking Bad' not in g.inner_text('#dFavs'),'y se desmarca')
        g.fill('#dInput','breaking'); g.wait_for_selector('#dSug .d-fav'); g.screenshot(path=f'/tmp/s{w}.png'); g.locator('#dSug .d-fav').first.click(); ver('Breaking Bad' in g.inner_text('#dFavs') and g.locator('#dSug .d-sug-fila').count()>0 and g.locator('#dEje .d-ver').count()==1,'favorito desde la lista, sin elegirlo'); g.locator('#dSug .d-fav').first.click(); g.fill('#dInput',''); g.wait_for_timeout(500)
        # Ficha del título elegido: la misma que la de un resultado, sin nivel ni motivo
        ficha=lambda:g.inner_text('#fichaContent').lower(); abierta=lambda:g.is_visible('#fichaContent')
        caido[0]=True; g.locator('#dEje .d-ver').click(); g.wait_for_function("/No se pudo consultar/.test(document.getElementById('fichaContent').innerText)"); f=ficha(); ver('incluida en\nno se pudo consultar' in f and 'temática\n' in f and 'vince gilligan\ncreación' in f,'ficha del elegido sin conexión: muestra lo que ya tenía y avisa'); g.click('#fichaClose'); caido[0]=False
        g.locator('#dEje .d-ver').click(); g.wait_for_function("/Netflix/.test(document.getElementById('fichaContent').innerText)"); f=ficha(); g.screenshot(path=f'/tmp/e{w}.png')
        ver(f.startswith('✕\nbreaking bad') and 'serie · título elegido' in f and all(x in f for x in ('sinopsis\n','temática\n','género\n','actores y personajes\n','bryan cranston','incluida en\nnetflix','puntaje tmdb\n')),'ficha del elegido con todos los datos '+f[:60]); ver('vínculo' not in f and 'con breaking bad' not in f and 'quitar de la búsqueda' in f and 'sumar a' not in f and 'buscar solo' not in f,'sin nivel ni motivo, y con quitar')
        g.click('#fichaClose'); ver(not abierta() and tits()==antes and g.locator('#dEje .d-ver').count()==1,'verla no cambia la búsqueda')
        n0=g.evaluate('memoria.size'); g.locator('#dEje .d-ver').focus(); g.keyboard.press('Enter'); ver(abierta() and 'netflix' in ficha() and g.evaluate('memoria.size')==n0,'la segunda vez abre al instante, también con el teclado'); g.locator('#dSumar').click(); ver(not abierta() and g.locator('#dEje .d-ver').count()==0 and not g.is_visible('#dAcotar'),'quitar desde la ficha')
        g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); fin(); ver(tits()==antes,'y volver a elegirlo')
        # Las palabras quedan al cambiar de título, y juntas dan lo mismo que por separado
        def con(x): g.fill('#dPalInput',x+','); fin(); r=set(tits()); g.click('#dPalLimpiar'); return r
        def otra_vez():
            g.locator('#dEje .d-quitar').first.click(); g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); fin()
        r1,r2=con('prisión'),con('nuevo méxico'); otra_vez(); g.fill('#dPalInput','prisión, nuevo méxico,'); fin(); ver(set(tits())==r1|r2 and 'Motín en Santa Fe' in r1,'juntas dan la suma de cada una')
        otra_vez(); ver(g.locator('#dPalSel .chip').count()==2 and set(tits())==r1|r2,'las palabras siguen al volver a buscar'); g.click('#dPalLimpiar'); ver(tits()==antes,'sin palabras, la lista de siempre')
        t=g.locator('#dRes .card').count(); g.locator('#dTipo .chip',has_text='Ocultar cortos (2)').click(); ver(g.locator('#dRes .card').count()==t-2 and 'Corto del autor' not in g.inner_text('#dRes'),'oculta los cortos')
        g.screenshot(path=f'/tmp/d{w}.png',full_page=True)
        g.locator('#dRes .d-fav').first.click(); ver('Better Call Saul' in g.inner_text('#dFavs'),'favorito')
        g.locator('#dFavs .chip').first.click(); g.wait_for_timeout(1200); tit=g.locator('#dRes .title').all_inner_texts(); print('   ',tit)
        c=g.locator('#dRes .card',has_text='Pluribus').first.inner_text(); print('   ',c.replace('\n',' | ')); ver('Con Breaking Bad' in c and 'Rhea Seehorn' in c,'dos ejes')
        g.screenshot(path=f'/tmp/b{w}.png',full_page=True)
        g.locator('#dEje .d-ver').nth(1).click(); f=ficha(); ver('better call saul' in f and 'tus tags (planilla)\nbreaking_bad' in f and 'buscar solo con este' in f,'con dos títulos, cada uno abre su ficha y ofrece buscar solo con él'); g.click('#dSolo'); fin(); ver(g.locator('#dEje .d-ver').count()==1 and 'Better Call Saul' in g.inner_text('#dEje'),'buscar solo con uno de los elegidos')
        ver(tit!=tits(),'y cambia la lista'); g.locator('#dEje .d-quitar').click(); g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.locator('#dFavs .chip').first.click(); g.wait_for_selector('#dRes .card'); fin(); ver(g.locator('#dRes .title').all_inner_texts()==tit,'los dos otra vez')
        g.locator('#dPlat .chip',has_text='Netflix').click(); ver(g.locator('#dRes .card').count()==1,'filtro plataforma'); g.locator('#dPlat .chip',has_text='Netflix').click()
        g.locator('#dRes .card',has_text='Pluribus').first.click(); ver('Sinopsis de prueba <b>x</b>' in g.inner_text('#fichaContent'),'ficha sin HTML ajeno'); g.wait_for_function("/Carol Sturka/.test(document.getElementById('fichaContent').innerText)"); f=g.inner_text('#fichaContent').lower(); ver('rhea seehorn\ncarol sturka' in f and 'karolina wydra' in f and 'vince gilligan\ncreación, ' in f and 'género' in f,'ficha con actores, personajes y creadores'); g.screenshot(path=f'/tmp/c{w}.png'); g.click('#fichaClose')
        g.locator('#dRes .card',has_text='Malcolm').first.click(); f=g.inner_text('#fichaContent').lower(); ver('tus tags (planilla)\ncomedia' in f,'ficha con tus tags'); g.click('#fichaClose'); g.locator('#dRes .card',has_text='El Camino').first.click(); f=g.inner_text('#fichaContent').lower(); ver('temática\nnuevo méxico' in f and 'vince gilligan\ndirección y guion' in f,'ficha con temática y autores'); g.click('#fichaClose'); caido[0]=True; g.locator('#dRes .card',has_text='Ozark').first.click(); g.wait_for_timeout(400); f=g.inner_text('#fichaContent').lower(); ver(('no se pudieron traer' in f or 'buscando' not in f) and 'temática' in f,'ficha sin conexión'); g.click('#fichaClose'); caido[0]=False
        ver('active' in g.locator('#dTipo .chip',has_text='Ocultar cortos').get_attribute('class'),'recuerda el filtro de cortos'); g.locator('#dTipo .chip',has_text='Ocultar cortos').click(); ver('Corto del autor' in g.inner_text('#dRes'),'vuelve a mostrar los cortos')
        while g.locator('#dEje .d-quitar').count(): g.locator('#dEje .d-quitar').first.click()
        ver(not g.is_visible('#dAcotar'),'sin título elegido no se acota'); g.fill('#dInput','matrix'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); tit=g.locator('#dRes .title').all_inner_texts()
        ver(sum(x.startswith('Obra ') for x in tit)==43 and sum(x.startswith('Otra ') for x in tit)==20,'quedan lugares para otros autores')
        # Calificaciones: la propia, el promedio de todos, y qué pasa sin conexión o con el Apps Script anterior
        nota=lambda:g.inner_text('#fichaNota'); quien=lambda c,n:cx.request.post('http://localhost:8765/gas',data=json.dumps({'yo':c*16,'n':n})).json()
        listo=lambda:g.wait_for_function('!sincronizando&&!pendientes().length'); marcada=lambda:g.locator('#fichaNota [aria-pressed=true]').all_inner_texts()
        g.locator('#dEje .d-quitar').first.click(); g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); fin()
        ver('alificación' not in g.inner_text('#vistaTmdb'),'sin calificaciones no se muestra ningún promedio')
        carta_=lambda:g.locator('#dRes .card',has_text='Pluribus').first
        carta_().click(); ver('todavía no tiene calificaciones' in nota().lower() and not marcada(),'ficha sin calificar'); g.locator('#fichaNota button',has_text='4').click(); listo()
        ver(marcada()==['4'] and 'Promedio: 4,0 de 5 (1 calificación).' in nota() and 'Tu calificación: 4 de 5' in carta_().inner_text(),'califica con 4 '+nota().replace('\n',' | ')); g.screenshot(path=f'/tmp/n{w}.png')
        quien('b',{'t.225171':5,'t.1396':5,'t.2004':2}); r=quien('c',{'t.225171':1,'t.1396':4,'m.1':9,'malo':3}); ver(r['yo']=={'t.225171':1,'t.1396':4} and 'b'*16 not in json.dumps(r),'el script rechaza valores fuera de escala y no muestra de quién es cada una')
        g.reload(); g.wait_for_timeout(900); ver(not g.is_visible('#dFavsLista') and g.is_visible('#dFavsBtn') and 'Abrí tus favoritos' in g.inner_text('#dStatus'),'al volver a entrar, los favoritos están colapsados')
        g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); ver('Calificación: 4,5 de 5 (2)' in g.inner_text('#dSug'),'promedio en las sugerencias'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); fin()
        ver('Calificación: 3,3 de 5 (3) · la tuya: 4' in carta_().inner_text() and 'Calificación: 4,5 de 5 (2)' in g.inner_text('#dEje'),'promedio en la tarjeta y en el título elegido'); g.screenshot(path=f'/tmp/m{w}.png')
        carta_().click(); g.locator('#fichaNota button',has_text='5').click(); ver('3,7 de 5 (3 calificaciones)' in nota(),'cambiarla no suma otra, y el promedio se ve al instante'); listo(); ver('3,7 de 5 (3 calificaciones)' in nota(),'el script da el mismo promedio')
        g.locator('#fichaNota button',has_text='Quitar').click(); listo(); ver(not marcada() and '3,0 de 5 (2 calificaciones)' in nota() and not g.locator('#fichaNota .clear-btn').is_visible(),'quitarla')
        caido[0]=True; g.locator('#fichaNota button',has_text='2').click(); g.wait_for_timeout(200); ver(marcada()==['2'] and '2,7 de 5 (3' in nota() and 'cuando vuelva la conexión' in nota(),'sin conexión queda en el dispositivo y avisa'); caido[0]=False; g.evaluate("dispatchEvent(new Event('online'))"); listo(); ver('conexión' not in nota() and quien('d',{})['cal']['t.225171']==[8,3],'y se manda sola al volver'); g.click('#fichaClose')
        # En la planilla, el mismo título tiene la misma calificación
        g.click('#modoPlanilla'); g.wait_for_timeout(500); fila=lambda t:g.locator('#results .card',has_text=t).first; ver('Calificación: 2,0 de 5 (1)' in fila('Malcolm').inner_text() and 'alificación' not in fila('Better').inner_text(),'la planilla muestra lo que calificó otra persona en Descubrir')
        fila('Better').click(); g.wait_for_selector('#fichaNota .d-calif-fila'); g.locator('#fichaNota button',has_text='5').click(); listo(); g.screenshot(path=f'/tmp/q{w}.png'); ver(quien('d',{})['cal'].get('t.60059')==[5,1],'desde la planilla se guarda con el identificador de TMDB'); g.click('#fichaClose'); ver('Tu calificación: 5 de 5' in fila('Better').inner_text(),'y se ve en su tarjeta')
        fila('Título raro').click(); g.wait_for_selector('#fichaNota .d-calif-fila'); g.locator('#fichaNota button',has_text='1').click(); listo(); ver(quien('d',{})['cal'].get('x.titulo-raro-1950')==[1,1] and 'Tu calificación: 1 de 5' in fila('Título raro').inner_text(),'lo que TMDB no tiene se califica por nombre y año'); g.click('#fichaClose')
        # Si el script pierde los datos se le vuelven a mandar; con el anterior, quedan en el dispositivo
        cx.request.get('http://localhost:8765/gas?borrar'); g.reload(); g.wait_for_timeout(900); listo(); ver(quien('d',{})['cal']=={'t.225171':[2,1],'t.60059':[5,1],'x.titulo-raro-1950':[1,1]},'se recuperan las del dispositivo')
        viejo[0]=True; g.reload(); g.wait_for_timeout(900); g.click('#modoPlanilla'); fila('Malcolm').click(); g.wait_for_selector('#fichaNota .d-calif-fila'); g.locator('#fichaNota button',has_text='3').click(); g.wait_for_timeout(300); ver(marcada()==['3'] and 'se actualice el Apps Script' in nota() and 'Tu calificación: 3 de 5' in fila('Malcolm').inner_text(),'con el Apps Script anterior avisa y la guarda acá '+nota().replace('\n',' | '))
        viejo[0]=False; g.click('#fichaClose'); g.reload(); g.wait_for_timeout(900); listo(); ver(quien('d',{})['cal'].get('t.2004')==[3,1],'y al actualizarlo se manda sola')
        g.evaluate("localStorage.removeItem('cinemateca_notas')"); g.reload(); g.wait_for_timeout(500); ver(g.evaluate("Object.keys(localStorage).filter(k=>k=='cinemateca_codigo').length")==1,'conserva el código del dispositivo')
        g.fill('#dInput','breaking'); g.wait_for_selector('#dSug button'); g.locator('#dSug button').first.click(); g.wait_for_selector('#dRes .card'); fin()
        g.click('#modoPlanilla'); ver(g.locator('#results .card').count()==3,'planilla intacta')
        g.fill('#searchInput','malcolm'); g.wait_for_timeout(200); g.locator('#results .card').first.click(); g.click('#fichaRel'); g.wait_for_timeout(1000); ver('Malcolm' in g.inner_text('#dEje'),'relacionados desde la planilla')
        g.click('#modoPlanilla'); g.fill('#searchInput','raro'); g.wait_for_timeout(200); g.locator('#results .card').first.click(); g.click('#fichaRel'); g.wait_for_timeout(900); ver('coincidencia segura' in g.inner_text('#dStatus'),'no adivina')
        caido[0]=True; g.fill('#dInput','drive'); g.wait_for_timeout(900); ver('No se pudo consultar' in g.inner_text('#dSug'),'avisa si se cae')
        ver(g.evaluate('document.documentElement.scrollWidth<=innerWidth'),'sin desborde'); ver(not er,'sin errores '+str(er))
        caido[0]=False; cx.clear_cookies(); g.evaluate('localStorage.clear()'); g.goto('http://localhost:8765/fija'); g.wait_for_timeout(500); ver(g.is_visible('#dInput') and not g.is_visible('#searchInput'),'dirección fija: abre en TMDB sin pegar nada')
        cx.close()
    b.close()
finally: srv.kill()
print('FALLAS',ok)
