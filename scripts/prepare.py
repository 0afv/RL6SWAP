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

page = page.replace('<title>VelocityRL</title>', '<title>Nerox6Swap</title>')
page = page.replace('<span class="logo-name">VelocityRL</span>', '<span class="logo-name">Nerox6Swap</span>')
page = page.replace('<img src="logo.svg" width="28" height="28" alt="">', '<span class="nerox-sidebar-mark" aria-hidden="true">N6</span>')
page = page.replace('</head>', '    <link rel="stylesheet" href="nerox.css">\n</head>')
page = page.replace('<script src="main.js"></script>', '<script src="main.js"></script>\n    <script src="nerox.js"></script>')
page_path.write_text(page, encoding='utf-8')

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
