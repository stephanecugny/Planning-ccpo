import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
html, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
mock = Path(__file__).with_name('mock_supabase.js').read_text()
res, errs, dialogs = [], [], []
def check(name, ok, info=''):
    res.append((name, bool(ok), info)); print(('OK  ' if ok else 'FAIL'), name, info)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome' if Path('/opt/pw-browsers/chromium-1243/chrome-linux64/chrome').exists() else None)
    pg = b.new_page(viewport={'width':1366,'height':900})
    pg.route('**/cdn.jsdelivr.net/**', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
    pg.route('**/*.supabase.co/**', lambda r: r.abort())
    pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.accept()))
    pg.goto(html.as_uri()); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(500)
    check('Titre', 'Planning' in pg.title(), pg.title())
    check('Libellé de période', pg.locator('#periodLabel').inner_text().startswith('Du'), pg.locator('#periodLabel').inner_text())
    check('5 jours affichés', pg.locator('#days section.day').count()==5, str(pg.locator('#days section.day').count()))
    check('Boutons admin cachés en lecture', not pg.locator('#add').is_visible())
    pg.screenshot(path=str(out/'1_lecture.png'), full_page=True)
    lbl=pg.locator('#periodLabel').inner_text(); pg.click('#next'); pg.wait_for_timeout(200)
    check('Semaine suivante', pg.locator('#periodLabel').inner_text()!=lbl and pg.locator('#week').input_value()=='2')
    pg.click('#prev'); pg.wait_for_timeout(200)
    # mauvais mot de passe
    pg.click('#mode'); pg.fill('#email','test@example.com'); pg.fill('#password','faux'); pg.click('#login'); pg.wait_for_timeout(300)
    check('Refus mauvais mot de passe', dialogs and 'incorrect' in dialogs[-1], str(dialogs[-1:]))
    pg.fill('#password','ok'); pg.click('#login'); pg.wait_for_timeout(300)
    check('Connexion admin', pg.locator('#mode').inner_text()=='Déconnexion' and pg.locator('#add').is_visible())
    pg.screenshot(path=str(out/'2_admin.png'), full_page=True)
    # ajout d'une affectation
    pg.locator('#days section.day').first.get_by_text('+ Ajouter à cette journée').click(); pg.wait_for_timeout(300)
    check('Fenêtre affectation ouverte', pg.locator('#editM').is_visible())
    opts={s:pg.locator(f'#{s} option').all_inner_texts() for s in ['route','vehicle','driver','loader1']}
    check('Listes référentiels remplies', all(len(v)>0 for v in opts.values()), json.dumps(opts,ensure_ascii=False))
    pg.select_option('#route', label='Tournée A')
    for s,v in [('vehicle','CAMION 1'),('driver','Dupont'),('loader1','Martin')]:
        try: pg.select_option('#'+s, label=v)
        except Exception as e: print('select',s,e)
    if pg.locator('#tonnage').is_visible(): pg.fill('#tonnage','12.5')
    pg.screenshot(path=str(out/'3_formulaire.png'), full_page=True)
    n0=len(pg.evaluate('__store.data.assignments')); pg.click('#saveA'); pg.wait_for_timeout(500)
    st=pg.evaluate('__store.data')
    check('Affectation sauvegardée', len(st['assignments'])==n0+1, json.dumps(st['assignments'][-1:],ensure_ascii=False))
    check('Affectation visible', 'Tournée A' in pg.locator('#days').inner_text())
    check('Tonnage conservé', any(str(a.get('tonnage',''))in('12.5','12,5') for a in st['assignments']), '')
    pg.screenshot(path=str(out/'4_apres_ajout.png'), full_page=True)
    # rechargement : la donnée revient-elle ?
    pg.evaluate('load()'); pg.wait_for_timeout(400)
    check('Donnée relue après rechargement', 'Tournée A' in pg.locator('#days').inner_text())
    # filtre agent
    o=pg.locator('#agentFilter option').all_inner_texts(); check('Filtre agent rempli', len(o)>1, str(o))
    # mobile
    m=b.new_page(viewport={'width':390,'height':844}); m.route('**/cdn.jsdelivr.net/**', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
    m.goto(html.as_uri()); m.wait_for_load_state('networkidle'); m.wait_for_timeout(400)
    sw=m.evaluate('document.documentElement.scrollWidth'); check('Pas de débordement horizontal mobile', sw<=392, f'scrollWidth={sw}')
    m.screenshot(path=str(out/'5_mobile.png'), full_page=True)
    b.close()
check('Aucune erreur JavaScript', not errs, ' | '.join(errs[:5]))
print('ALERTES:', dialogs)
print(f"\n{sum(r[1] for r in res)}/{len(res)} tests OK")
