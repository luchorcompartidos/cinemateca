# Prueba de punta a punta. Necesita Playwright y fuse.min.js / papaparse.min.js en /tmp.
from playwright.sync_api import sync_playwright as P
import subprocess,time,os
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
        cx=b.new_context(viewport={'width':w,'height':800}); g=cx.new_page(); er=[]; caido=[False]
        g.on('pageerror',lambda e:er.append(str(e)))
        cx.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
        cx.route('**/pub?output=csv*',lambda r:r.fulfill(body=csv,content_type='text/csv',headers={'access-control-allow-origin':'*'}))
        cx.route('**/api.github.com/**',lambda r:r.fulfill(json=[]))
        for f in ('fuse.min.js','papaparse.min.js'): cx.route('**/'+f,lambda r,q,f=f:r.fulfill(path='/tmp/'+f,content_type='text/javascript'))
        def gas(r):
            if caido[0]: return r.abort()
            q=r.request.url.split('?',1); x=cx.request.get('http://localhost:8765/gas'+('?'+q[1] if len(q)>1 else ''))
            r.fulfill(body=x.body(),content_type='application/json',headers={'access-control-allow-origin':'*'})
        cx.route('https://script.google.com/**',gas)
        g.goto('http://localhost:8765/'); g.wait_for_timeout(700)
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
        g.locator('#dRes .d-fav').first.click(); ver('Better Call Saul' in g.inner_text('#dFavs'),'favorito')
        g.locator('#dFavs .chip').first.click(); g.wait_for_timeout(1200); tit=g.locator('#dRes .title').all_inner_texts(); print('   ',tit)
        c=g.locator('#dRes .card',has_text='Pluribus').first.inner_text(); print('   ',c.replace('\n',' | ')); ver('Con Breaking Bad' in c and 'Rhea Seehorn' in c,'dos ejes')
        g.screenshot(path=f'/tmp/b{w}.png',full_page=True)
        g.locator('#dPlat .chip',has_text='Netflix').click(); ver(g.locator('#dRes .card').count()==1,'filtro plataforma'); g.locator('#dPlat .chip',has_text='Netflix').click()
        g.locator('#dRes .card',has_text='Pluribus').first.click(); ver('Sinopsis de prueba <b>x</b>' in g.inner_text('#fichaContent'),'ficha sin HTML ajeno'); g.screenshot(path=f'/tmp/c{w}.png'); g.keyboard.press('Escape')
        g.click('#modoPlanilla'); ver(g.locator('#results .card').count()==3,'planilla intacta')
        g.fill('#searchInput','malcolm'); g.wait_for_timeout(200); g.locator('#results .card').first.click(); g.click('#fichaRel'); g.wait_for_timeout(1000); ver('Malcolm' in g.inner_text('#dEje'),'relacionados desde la planilla')
        g.click('#modoPlanilla'); g.fill('#searchInput','raro'); g.wait_for_timeout(200); g.locator('#results .card').first.click(); g.click('#fichaRel'); g.wait_for_timeout(900); ver('coincidencia segura' in g.inner_text('#dStatus'),'no adivina')
        caido[0]=True; g.fill('#dInput','matrix'); g.wait_for_timeout(900); ver('No se pudo consultar' in g.inner_text('#dSug'),'avisa si se cae')
        ver(g.evaluate('document.documentElement.scrollWidth<=innerWidth'),'sin desborde'); ver(not er,'sin errores '+str(er))
        caido[0]=False; cx.clear_cookies(); g.evaluate('localStorage.clear()'); g.goto('http://localhost:8765/fija'); g.wait_for_timeout(500); ver(g.is_visible('#dInput') and not g.is_visible('#searchInput'),'dirección fija: abre en TMDB sin pegar nada')
        cx.close()
    b.close()
finally: srv.kill()
print('FALLAS',ok)
