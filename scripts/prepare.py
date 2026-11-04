import json
import shutil
import sys
from pathlib import Path

source = Path(sys.argv[1]).resolve()
project = Path(__file__).resolve().parent.parent
ui = source / 'ui'

page_path = ui / 'index.html'
page = page_path.read_text(encoding='utf-8')

if '<script src="main.js"></script>' not in page:
    raise RuntimeError('main.js')

page = page.replace('VelocityRL', 'Nerox6Swap')
page = page.replace('<span class="logo-name">Nerox6Swap</span>', '')
page = page.replace('<img src="logo.svg" width="28" height="28" alt="">', '<img class="nerox-brand-logo" src="nerox-logo.svg" alt="Nerox6Swap">')
page = page.replace('</head>', '    <link rel="stylesheet" href="nerox.css">\n</head>')
page = page.replace('<script src="main.js"></script>', '<script src="main.js"></script>\n    <script src="nerox.js"></script>')
page_path.write_text(page, encoding='utf-8')

for locale_path in (ui / 'locales').glob('locale_*.json'):
    locale_text = locale_path.read_text(encoding='utf-8')
    locale_text = locale_text.replace('VelocityRL', 'Nerox6Swap')
    locale_path.write_text(locale_text, encoding='utf-8')

main_path = ui / 'main.js'
main_lines = main_path.read_text(encoding='utf-8').splitlines(keepends=True)
for index, line in enumerate(main_lines):
    if 'VelocityRL' in line and not any(value in line for value in (
        'github.com/bitsfdb/VelocityRL',
        'raw.githubusercontent.com/bitsfdb/VelocityRL',
        'api.velocityrl.tech',
        'velocityrl.tech',
    )):
        main_lines[index] = line.replace('VelocityRL', 'Nerox6Swap')
main_text = ''.join(main_lines)
main_text = main_text.replace("item${count === 1 ? '' : 's'} selected", "objet${count === 1 ? '' : 's'} sélectionné${count === 1 ? '' : 's'}")
main_path.write_text(main_text, encoding='utf-8')

fr_path = ui / 'locales' / 'locale_fr.json'
fr = json.loads(fr_path.read_text(encoding='utf-8'))
fr.setdefault('swapper', {}).update({
    'ctrl_hint': 'Clique sur les objets pour les sélectionner.',
    'select_page': 'Sélectionner la page',
    'clear_selection': 'Effacer la sélection',
    'spawn_selected': 'Générer la sélection',
})
fr_path.write_text(json.dumps(fr, ensure_ascii=False, indent=2) + '\\n', encoding='utf-8')

shutil.copy2(project / 'theme' / 'nerox-logo.svg', ui / 'nerox-logo.svg')
shutil.copy2(project / 'theme' / 'nerox.css', ui / 'nerox.css')
shutil.copy2(project / 'theme' / 'nerox.js', ui / 'nerox.js')

config_path = source / 'src-tauri' / 'tauri.conf.json'
config = json.loads(config_path.read_text(encoding='utf-8'))
config['productName'] = 'Nerox6Swap'
config['identifier'] = 'app.0akfv.nerox6swap'
config['app']['windows'][0]['title'] = 'Nerox6Swap'
config['bundle']['targets'] = ['nsis']
config['bundle']['createUpdaterArtifacts'] = False
config['plugins']['updater']['endpoints'] = []
config['plugins']['shell']['open'] = '^https://(discord\\.gg|github\\.com|velocityrl\\.tech|www\\.paypal\\.com)'
config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
