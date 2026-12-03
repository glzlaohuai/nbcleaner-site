#!/usr/bin/env python3
"""Copy the App Store listing and the screenshots from the app repository into this site.

Usage: python3 tools/sync.py <path to the NBPhoneCleaner repository>

Writes tools/listing/<lang>.json from the app's metadata/ folder (the files pushed to App
Store Connect), and, when <repo>/work/site-shots/<lang>-{home,tools}.png exist, converts
them to assets/shots/<folder>/{home,tools}.webp (needs cwebp). Run tools/build.py afterwards.
"""
import json, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Site language -> (App Store locale, screenshot folder)
LANGS = {'en': ('en-US', 'en'), 'zh-Hans': ('zh-Hans', 'zh'), 'zh-Hant': ('zh-Hant', 'zh-hant'), 'ja': ('ja', 'ja'), 'ko': ('ko', 'ko'),
         'de': ('de-DE', 'de'), 'fr': ('fr-FR', 'fr'), 'es': ('es-ES', 'es'), 'pt-BR': ('pt-BR', 'pt-br')}

if len(sys.argv) != 2:
    sys.exit(__doc__)
app = pathlib.Path(sys.argv[1]).expanduser().resolve()
(ROOT / 'tools' / 'listing').mkdir(parents=True, exist_ok=True)
shots = 0
for lang, (locale, folder) in LANGS.items():
    info = json.loads((app / f'metadata/app-info/{locale}.json').read_text())
    version = json.loads((app / f'metadata/version/1.0/{locale}.json').read_text())
    listing = {'name': info['name'], 'subtitle': info['subtitle'], 'promotionalText': version['promotionalText'], 'description': version['description']}
    (ROOT / f'tools/listing/{lang}.json').write_text(json.dumps(listing, ensure_ascii=False, indent=2) + '\n')
    for name in ('home', 'tools'):
        source = app / f'work/site-shots/{lang}-{name}.png'
        if not source.exists():
            continue
        if not shutil.which('cwebp'):
            sys.exit('cwebp is needed to convert screenshots (brew install webp)')
        target = ROOT / f'assets/shots/{folder}/{name}.webp'
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['cwebp', '-quiet', '-q', '84', '-resize', '600', '0', str(source), '-o', str(target)], check=True)
        shots += 1
print(f'synced {len(LANGS)} listings and {shots} screenshots')
