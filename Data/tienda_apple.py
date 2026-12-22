#!/usr/bin/env python3
# r110.py ficha|prepara|estado|build — Ruta 13 1.1.0 en App Store Connect. No envía nada a revisión.
import sys,os,re,json
sys.path.insert(0,os.path.expanduser('~/.appstoreconnect')); import asc
F='/Users/alejo/Documents/Ruta13/Docs/Tienda/Ficha.md'; APP='6850026668'; VERS='1.1.0'; BUILD='7'
C=dict(re=0)
def api(m,p,b=None):
    r=asc.call(m,p,b) if hasattr(asc,'call') else asc.request(m,p,b)
    return r
def ficha():
    s=open(F,encoding='utf-8').read(); o={}
    for loc,tit,des,prom,kw,nov in (('es-MX','## Español','**Descripción (4000)**:','**Texto promocional de Apple (170)**: ','**Palabras clave de Apple (100 bytes)**: ','**Español**'),
        ('en-US','## English','**Description (4000)**:','**Apple promotional text (170)**: ','**Apple keywords (100 bytes)**: ','**English**'),
        ('pt-BR','## Português','**Descrição (4000)**:','**Texto promocional da Apple (170)**: ','**Palavras-chave da Apple (100 bytes)**: ','**Português**')):
        t=s[s.index(tit):]; d=t[t.index(des)+len(des):]; d=d[:d.index('\n**')].strip()
        l=lambda k:(lambda z:z[:z.index('\n')])(t[t.index(k)+len(k):]+'\n').strip()
        n=s[s.index('## Novedades de la 1.1.0'):]; n=n[n.index(nov)+len(nov):]; n=re.split(r'\n\*\*|\n## ',n)[0].strip()
        o[loc]=dict(description=d,promotionalText=l(prom),keywords=l(kw),whatsNew=n)
        assert len(d)<4000 and len(n)<=500 and len(o[loc]['keywords'].encode())<=100 and len(o[loc]['promotionalText'])<=170,(loc,len(d),len(n))
    return o
NOTAS='''Ruta 13 is a road-tile puzzle game. No account is needed: open the app and tap "Jugar como invitado" (Play as guest). Story, "Bend 32", "Ruta 3013", radio, garage, shop and settings all work without signing in.

NEW IN 1.1.0
1) Sign in directly with Apple or Google (native sheets, no web page). Optional; only needed for the online ranking and cloud save.
2) App Tracking Transparency: the system prompt appears by itself when the app is opened for the first time, before any ad is loaded. If tracking is denied, everything works the same.
3) Rewarded videos (Unity LevelPlay / Unity Ads). They are only shown when the player taps a button that says "video". There are no banners and no forced ads.
4) Energy: 30 points, each level uses 5 and winning gives them back. It refills by itself.

IN-APP PURCHASES (6 new, submitted together with this version), all in "Tienda" (Shop, last icon of the bottom bar):
- Tab "Ofertas" (Offers): Upgrade pack (mejoras) and Video pack (videos), non-consumable, at the top.
- Tab "Vehículos" (Vehicles): Fire, water and lightning (elementos), three buses, non-consumable.
- Tab "Monedas" (Coins): 5,500 / 13,000 / 30,000 coins (oro5500, oro13000, oro30000), consumable.
Green buttons are real money ("Dinero real"); golden buttons use the coins earned in the game. There are no random paid items.
"Restaurar compras" (Restore purchases) is at the bottom of the shop and in Settings (gear icon).

ACCOUNT DELETION: Settings (gear icon) > "Eliminar cuenta" (or "Borrar mi viaje" for guests).'''
R=lambda t,i:{'data':{'type':t,'id':i}}
def version():
    v=[x for x in asc.get_all(f'/v1/apps/{APP}/appStoreVersions?limit=10') if x['attributes']['versionString']==VERS]
    return v[0] if v else None
def prepara():
    v=version()
    if not v: v=asc.req('POST','/v1/appStoreVersions',{'data':{'type':'appStoreVersions','attributes':{'platform':'IOS','versionString':VERS,'releaseType':'AFTER_APPROVAL'},'relationships':{'app':R('apps',APP)}}})['data']; print('creada')
    i=v['id']; f=ficha()
    for l in asc.get_all(f'/v1/appStoreVersions/{i}/appStoreVersionLocalizations'):
        asc.req('PATCH','/v1/appStoreVersionLocalizations/'+l['id'],{'data':{'type':'appStoreVersionLocalizations','id':l['id'],'attributes':f[l['attributes']['locale']]}}); print('textos',l['attributes']['locale'])
    d=asc.req('GET',f'/v1/appStoreVersions/{i}/appStoreReviewDetail').get('data')
    assert d,'sin ficha de revision'
    asc.req('PATCH','/v1/appStoreReviewDetails/'+d['id'],{'data':{'type':'appStoreReviewDetails','id':d['id'],'attributes':{'notes':NOTAS,'demoAccountRequired':False}}}); print('notas puestas')
    for a in asc.get_all(f'/v1/apps/{APP}/appInfos'):
        if a['attributes']['state']=='PREPARE_FOR_SUBMISSION':
            e=asc.req('GET','/v1/appInfos/'+a['id']+'/ageRatingDeclaration')['data']['id']
            asc.req('PATCH','/v1/ageRatingDeclarations/'+e,{'data':{'type':'ageRatingDeclarations','id':e,'attributes':{'advertising':True}}}); print('edad: lleva anuncios',a['id'])
def estado():
    v=version(); i=v['id']; print(i,v['attributes']['appStoreState'],v['attributes']['releaseType'])
    f=ficha()
    for l in asc.get_all(f'/v1/appStoreVersions/{i}/appStoreVersionLocalizations'):
        a=l['attributes']; n=[len(asc.get_all('/v1/appScreenshotSets/'+s['id']+'/appScreenshots')) for s in asc.get_all('/v1/appStoreVersionLocalizations/'+l['id']+'/appScreenshotSets')]
        print(a['locale'],'textos iguales a la ficha:',all((a[k] or '').strip()==w for k,w in f[a['locale']].items()),'capturas',n)
    b=asc.req('GET',f'/v1/appStoreVersions/{i}/build').get('data'); print('build',b and (b['attributes']['version'],b['attributes']['processingState']))
    for a in asc.get_all(f'/v1/apps/{APP}/appInfos'): print('info',a['attributes']['state'],a['attributes']['appStoreAgeRating'],a['attributes'].get('brazilAgeRating'))
    for s in asc.get_all(f'/v1/reviewSubmissions?filter[app]={APP}'): print('envio',s['id'],s['attributes']['state'],s['attributes'].get('submittedDate'))
def build():
    b=[x for x in asc.get_all(f'/v1/builds?filter[app]={APP}&limit=20') if x['attributes']['version']==BUILD]
    if not b: print('Apple aún no muestra el build'); print([(u['attributes']['cfBundleVersion'],u['attributes']['state']) for u in asc.get_all(f'/v1/apps/{APP}/buildUploads')]); return
    b=b[0]; print(b['id'],b['attributes']['processingState'],'cifrado',b['attributes'].get('usesNonExemptEncryption'))
    if b['attributes']['processingState']=='VALID': asc.req('PATCH','/v1/appStoreVersions/'+version()['id']+'/relationships/build',R('builds',b['id'])); print('puesto en la versión')
if __name__=='__main__':
    try: globals()[sys.argv[1]]()
    except asc.ApiError as e: print('ERROR',e); sys.exit(1)
