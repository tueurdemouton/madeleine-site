#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.65.2"]
# ///
"""Rendu réel du site avec Playwright : captures, mesures et contrôles.

Le site n'est pas servi par un serveur : chaque requête vers
https://madeleine-de-gout.com est interceptée et servie depuis le dossier local.
Les pages gardent donc leur URL, leur CSP et leurs chemins de production, sans
réseau. Toute autre requête est bloquée et signalée (le site n'en fait aucune).

Usage :
    uv run scripts/qa/rendu.py --sortie preview/qa/avant
    uv run scripts/qa/rendu.py --pages / /guides/ --formats mobile ordinateur
    uv run scripts/qa/rendu.py --moteurs chromium webkit --a11y

Premier lancement : uv run --with playwright==1.65.2 playwright install chromium webkit
Le rapport JSON (rapport.json) liste, par page et par format, les défauts mesurés.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import re
import sys
import tarfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import Route, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = 'https://madeleine-de-gout.com'
FORMATS = {
    'mobile-320': {'viewport': {'width': 320, 'height': 640}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True},
    'mobile': {'viewport': {'width': 390, 'height': 844}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True},
    'tablette': {'viewport': {'width': 820, 'height': 1180}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True},
    'ordinateur': {'viewport': {'width': 1440, 'height': 900}, 'device_scale_factor': 1},
}
AXE_VERSION = '4.14.1'
AXE_INTEGRITY = 'sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ=='

MESURES = r"""
() => {
  const doc = document.documentElement;
  const vw = doc.clientWidth;
  const trop_larges = [];
  for (const el of document.body.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (r.width && (r.right > vw + 1 || r.left < -1) && getComputedStyle(el).position !== 'fixed') {
      if (!el.closest('[data-qa-defile]') && !el.closest('.visually-hidden, .skip-link')) {
        trop_larges.push((el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : el.tagName.toLowerCase()) + ' ' + Math.round(r.right));
      }
    }
  }
  const cibles = [];
  for (const el of document.querySelectorAll('a[href], button, summary, [role=tab], input, select')) {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    if (!r.width || s.visibility === 'hidden' || el.closest('[hidden]')) continue;
    const enLigne = s.display === 'inline' && el.closest('p, li, td, figcaption, dd');
    if (!enLigne && (r.height < 24 || r.width < 24)) cibles.push((el.textContent || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 40) + ' ' + Math.round(r.width) + '×' + Math.round(r.height));
  }
  const images = [...document.images].filter(i => i.getClientRects().length && (!i.complete || !i.naturalWidth)).map(i => i.currentSrc || i.src);
  const polices = [...document.fonts].map(f => f.family + ' ' + f.weight + ' ' + f.status);
  const petits = new Set();
  for (const el of document.body.querySelectorAll('p, li, a, span, figcaption, td, th, small, dd, dt, label, summary')) {
    if (!el.textContent.trim() || !el.getClientRects().length) continue;
    const t = parseFloat(getComputedStyle(el).fontSize);
    if (t < 14) petits.add(el.tagName.toLowerCase() + ' ' + t + 'px « ' + el.textContent.trim().slice(0, 30) + ' »');
  }
  return {
    largeur_page: doc.scrollWidth, largeur_fenetre: vw, hauteur_page: doc.scrollHeight,
    debordements: trop_larges.slice(0, 15), petites_cibles: cibles.slice(0, 20),
    images_absentes: images, polices, textes_petits: [...petits].slice(0, 15),
    h1: [...document.querySelectorAll('h1')].map(h => h.textContent.trim()),
    titres: [...document.querySelectorAll('h1, h2, h3')].map(h => h.tagName + ' ' + h.textContent.trim().slice(0, 70)),
  };
}
"""

VITALS = r"""
() => new Promise(resolve => {
  const out = {lcp: null, cls: 0, lcp_element: null};
  new PerformanceObserver(l => { for (const e of l.getEntries()) { out.lcp = Math.round(e.startTime); out.lcp_element = e.element ? (e.element.tagName + (e.element.currentSrc ? ' ' + e.element.currentSrc.split('/').pop() : '')) : null; } }).observe({type: 'largest-contentful-paint', buffered: true});
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) out.cls += e.value; }).observe({type: 'layout-shift', buffered: true});
  const nav = performance.getEntriesByType('navigation')[0];
  const res = performance.getEntriesByType('resource');
  out.octets = res.reduce((s, r) => s + (r.encodedBodySize || r.decodedBodySize || 0), 0) + (nav ? (nav.decodedBodySize || 0) : 0);
  out.requetes = res.length + 1;
  setTimeout(() => { out.cls = Math.round(out.cls * 1000) / 1000; resolve(out); }, 1200);
})
"""


def pages_du_sitemap() -> list[str]:
    tree = ET.parse(ROOT / 'sitemap.xml')
    locs = [n.text for n in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    return [urlsplit(u).path for u in locs]


def fichier_local(base: Path, chemin: str) -> Path | None:
    cible = (base / unquote(chemin).lstrip('/')).resolve()
    if cible.is_dir():
        cible = cible / 'index.html'
    if base.resolve() not in cible.parents or not cible.is_file():
        return None
    return cible


def axe_source(cache: Path) -> str:
    fichier = cache / f'axe-{AXE_VERSION}.min.js'
    if not fichier.exists():
        cache.mkdir(parents=True, exist_ok=True)
        url = f'https://registry.npmjs.org/axe-core/-/axe-core-{AXE_VERSION}.tgz'
        data = urllib.request.urlopen(url, timeout=60).read()
        attendu = AXE_INTEGRITY.split('-', 1)[1]
        import base64
        if base64.b64encode(hashlib.sha512(data).digest()).decode() != attendu:
            sys.exit('axe-core : empreinte inattendue, téléchargement refusé')
        archive = cache / 'axe.tgz'
        archive.write_bytes(data)
        with tarfile.open(archive) as tar:
            fichier.write_bytes(tar.extractfile('package/axe.min.js').read())
        archive.unlink()
    return fichier.read_text()


def nom_fichier(chemin: str) -> str:
    nom = chemin.strip('/').replace('/', '__').replace('.html', '') or 'accueil'
    return re.sub(r'[^a-z0-9_-]', '-', nom.lower())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--racine', default=str(ROOT), help='dossier servi (par défaut le dépôt)')
    p.add_argument('--sortie', default=str(ROOT / 'preview/qa/dernier'))
    p.add_argument('--pages', nargs='*', help='chemins à rendre (par défaut tout le sitemap)')
    p.add_argument('--formats', nargs='*', default=['mobile', 'tablette', 'ordinateur'], choices=list(FORMATS))
    p.add_argument('--moteurs', nargs='*', default=['chromium'], choices=['chromium', 'webkit', 'firefox'])
    p.add_argument('--sans-js', action='store_true', help='rendre aussi chaque page sans JavaScript')
    p.add_argument('--a11y', action='store_true', help='lancer axe-core (WCAG 2.2 AA) sur chaque rendu')
    p.add_argument('--premier-ecran', action='store_true', help='capturer aussi le premier écran seul')
    p.add_argument('--sombre', action='store_true', help='rendre en mode sombre')
    args = p.parse_args()

    base = Path(args.racine).resolve()
    sortie = Path(args.sortie).resolve()
    sortie.mkdir(parents=True, exist_ok=True)
    chemins = args.pages or pages_du_sitemap()
    axe = axe_source(ROOT / 'preview/.cache') if args.a11y else None
    # Le rapport s'enrichit d'un lancement à l'autre dans le même dossier de sortie.
    precedent = sortie / 'rapport.json'
    rapport: dict = json.loads(precedent.read_text()) if precedent.exists() else {}
    rapport.update({'racine': str(base)}); rapport.setdefault('pages', {})

    def servir(route: Route) -> None:
        url = urlsplit(route.request.url)
        if url.hostname != 'madeleine-de-gout.com':
            rapport.setdefault('requetes_externes_bloquees', []).append(route.request.url)
            route.abort()
            return
        fichier = fichier_local(base, url.path)
        if fichier is None:
            route.fulfill(status=404, body='introuvable')
            return
        type_mime = mimetypes.guess_type(fichier.name)[0] or 'application/octet-stream'
        if fichier.suffix == '.webp':
            type_mime = 'image/webp'
        route.fulfill(status=200, body=fichier.read_bytes(), headers={'content-type': type_mime})

    variantes = [('js', True)] + ([('sans-js', False)] if args.sans_js else [])
    with sync_playwright() as pw:
        for moteur in args.moteurs:
            navigateur = getattr(pw, moteur).launch()
            for fmt in args.formats:
                for variante, js in variantes:
                    options = dict(FORMATS[fmt])
                    if moteur == 'firefox':
                        options.pop('is_mobile', None)
                    contexte = navigateur.new_context(java_script_enabled=js, locale='fr-FR',
                                                      color_scheme='dark' if args.sombre else 'light',
                                                      bypass_csp=bool(axe), **options)
                    contexte.route('**/*', servir)
                    for chemin in chemins:
                        page = contexte.new_page()
                        page.set_default_timeout(45000)
                        erreurs: list[str] = []
                        page.on('console', lambda m, e=erreurs: e.append(m.type + ' ' + m.text) if m.type in {'error', 'warning'} else None)
                        page.on('pageerror', lambda exc, e=erreurs: e.append('exception ' + str(exc)))
                        page.goto(ORIGIN + chemin, wait_until='load')
                        page.evaluate('document.fonts.ready')
                        page.wait_for_timeout(5200 if js else 300)  # laisser finir les animations d'ouverture
                        if args.premier_ecran:
                            cle0 = f'{nom_fichier(chemin)}--{fmt}--{moteur}' + ('' if js else '--sans-js') + ('--sombre' if args.sombre else '')
                            page.screenshot(path=str(sortie / f'{cle0}--ecran.png'))
                        # Faire défiler pour déclencher le chargement différé et les apparitions au défilement.
                        hauteur = page.evaluate('document.documentElement.scrollHeight')
                        for y in range(0, hauteur, 500):
                            page.evaluate(f'window.scrollTo(0, {y})')
                            page.wait_for_timeout(90)
                        page.evaluate('window.scrollTo(0, 0)')
                        page.wait_for_load_state('load')
                        page.wait_for_timeout(900)
                        cle = f'{nom_fichier(chemin)}--{fmt}--{moteur}' + ('' if js else '--sans-js') + ('--sombre' if args.sombre else '')
                        page.screenshot(path=str(sortie / f'{cle}.png'), full_page=True)
                        mesures = page.evaluate(MESURES)
                        if js and moteur == 'chromium':
                            mesures['vitals'] = page.evaluate(VITALS)
                        if axe:
                            page.add_script_tag(content=axe)
                            resultat = page.evaluate("""async () => { const r = await Promise.race([new Promise((_, no) => setTimeout(() => no(new Error('axe : délai dépassé')), 40000)), axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']}})]); return r.violations.map(v => ({id: v.id, impact: v.impact, aide: v.help, cibles: v.nodes.slice(0, 5).map(n => n.target.join(' '))})); }""")
                            mesures['axe'] = resultat
                        mesures['console'] = erreurs
                        rapport['pages'][cle] = mesures
                        defauts = []
                        if mesures['largeur_page'] > mesures['largeur_fenetre'] + 1:
                            defauts.append(f"défilement horizontal ({mesures['largeur_page']} px)")
                        if len(mesures['h1']) != 1:
                            defauts.append(f"{len(mesures['h1'])} h1")
                        if mesures['images_absentes']:
                            defauts.append(f"{len(mesures['images_absentes'])} image(s) non chargée(s)")
                        if erreurs:
                            defauts.append(f'{len(erreurs)} message(s) console')
                        if axe and mesures['axe']:
                            defauts.append('axe : ' + ', '.join(v['id'] for v in mesures['axe']))
                        print(f"{cle:70} {'OK' if not defauts else ' ; '.join(defauts)}")
                        page.close()
                    contexte.close()
            navigateur.close()
    (sortie / 'rapport.json').write_text(json.dumps(rapport, ensure_ascii=False, indent=1))
    print(f'\nCaptures et rapport : {sortie}')


if __name__ == '__main__':
    main()
