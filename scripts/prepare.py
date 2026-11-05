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
fr_path.write_text(json.dumps(fr, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

backend_path = source / 'src-tauri' / 'src' / 'lib.rs'
backend = backend_path.read_text(encoding='utf-8')
start = backend.index('async fn spawn_items_batch(')
end = backend.index('#[tauri::command]', start)
section = backend[start:end]
section = section.replace(
    'let save_path = savedata::locate_latest_save().ok();',
    'let save_path = savedata::locate_latest_save().map_err(|e| format!("Rocket League save not found: {e}"))?;'
)
section = section.replace(
    'if let Some(ref sp) = save_path {\\n                let slot_idx = savedata::slot_name_to_index(&wanted.slot);\\n                let base_pid = Some(wid);\\n                let _ = savedata::spawn_item_native_ext(sp, wid, paint_id, slot_idx, base_pid);\\n            }'.replace(chr(92) + 'n', chr(10)),
    'let slot_idx = savedata::slot_name_to_index(&wanted.slot);\\n            let base_pid = Some(wid);\\n            savedata::spawn_item_native_ext(&save_path, wid, paint_id, slot_idx, base_pid)\\n                .map_err(|e| format!("Failed to save item {wid}: {e}"))?;'.replace(chr(92) + 'n', chr(10))
)
section = section.replace(
    'let _ = sync_all_swaps_to_tagame(&app, &cooked, &swaps).await;',
    'sync_all_swaps_to_tagame(&app, &cooked, &swaps).await?;'
)
section = section.replace(
    'if let Some(ref sp) = save_path {\\n        applog::event(&format!("spawn_items_batch: successfully spawned {count} items into save {}", sp.display()));\\n    } else {\\n        applog::event(&format!("spawn_items_batch: successfully spawned {count} items into loadout state"));\\n    }'.replace(chr(92) + 'n', chr(10)),
    'applog::event(&format!("spawn_items_batch: wrote {count} items into save {}", save_path.display()));'
)
if 'let _ = savedata::spawn_item_native_ext' in section:
    raise RuntimeError('spawn save patch not applied')
if 'if let Some(ref sp) = save_path' in section:
    raise RuntimeError('spawn logging patch not applied')
backend = backend[:start] + section + backend[end:]
launch_command = '''
#[tauri::command]
fn nerox_launch_game() -> Result<(), String> {
    #[cfg(target_os = "windows")]
    {
        let result = std::process::Command::new("cmd")
            .args(["/C", "start", "", "com.epicgames.launcher://apps/Sugar?action=launch&silent=true"])
            .status()
            .map_err(|e| e.to_string())?;
        if !result.success() {
            return Err("Epic Games Launcher could not open the game link".to_string());
        }
        Ok(())
    }
    #[cfg(not(target_os = "windows"))]
    {
        Err("Windows only".to_string())
    }
}

'''
backend = backend.replace('#[tauri::command]\nasync fn spawn_items_batch(', launch_command + '#[tauri::command]\nasync fn spawn_items_batch(')
backend = backend.replace('            spawn_items_batch,', '            spawn_items_batch,\n            nerox_launch_game,')
backend = backend.replace('            nerox_launch_game,', '            nerox_launch_game,\\n            nerox_open_link,')
link_command = '''
#[tauri::command]
fn nerox_open_link(target: String) -> Result<(), String> {
    let url = match target.as_str() {
        "discord" => "https://discord.gg/NPYcZQq3A",
        "paypal" => "https://www.paypal.com/paypalme/6kwizzy",
        _ => return Err("Unknown link".to_string()),
    };
    #[cfg(target_os = "windows")]
    {
        std::process::Command::new("rundll32.exe")
            .args(["url.dll,FileProtocolHandler", url])
            .spawn()
            .map_err(|e| e.to_string())?;
        Ok(())
    }
    #[cfg(not(target_os = "windows"))]
    {
        Err("Windows only".to_string())
    }
}

'''
backend = backend.replace('#[tauri::command]\\nasync fn spawn_items_batch(', link_command + '#[tauri::command]\\nasync fn spawn_items_batch(')

backend_path.write_text(backend, encoding='utf-8')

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
