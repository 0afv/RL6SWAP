from pathlib import Path
import json
import shutil
import sys

root = Path(sys.argv[1])
project = Path(__file__).resolve().parent.parent
config_path = root / "src-tauri" / "tauri.conf.json"
config = json.loads(config_path.read_text(encoding="utf-8"))
config["productName"] = "Nerox6Swap"
config["identifier"] = "app.0akfv.nerox6swap"
config["app"]["windows"][0]["title"] = "Nerox6Swap"
config["bundle"]["createUpdaterArtifacts"] = False
config["plugins"]["updater"]["endpoints"] = []
config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

index_path = root / "index.html"
index = index_path.read_text(encoding="utf-8")
index = index.replace("<title>ALXS-RL-Mod</title>", "<title>Nerox6Swap</title>")
index = index.replace("</head>", '    <link rel="stylesheet" href="/nerox.css" />\n  </head>')
index_path.write_text(index, encoding="utf-8")

sidebar_path = root / "src" / "components" / "shell" / "Sidebar.tsx"
sidebar = sidebar_path.read_text(encoding="utf-8")
sidebar = sidebar.replace('bg-[rgb(10_11_15/0.55)] backdrop-blur-xl', 'bg-[#111319]')
sidebar_path.write_text(sidebar, encoding="utf-8")

shutil.copy2(project / "theme" / "alxs.css", root / "public" / "nerox.css")

install_path = root / "src-tauri" / "src" / "game" / "install.rs"
install = install_path.read_text(encoding="utf-8")
old = """    if let Some(root) = cfg.rl_install_override {
        return RlInstall::from_root(root, InstallSource::Manual)
            .ok_or(AppError::RocketLeagueNotFound);
    }
    detect().ok_or(AppError::RocketLeagueNotFound)"""
new = """    if let Some(root) = cfg.rl_install_override {
        if let Some(found) = RlInstall::from_root(root, InstallSource::Manual) {
            return Ok(found);
        }
    }
    detect().ok_or(AppError::RocketLeagueNotFound)"""
if old not in install:
    raise RuntimeError("Install override section changed")
install = install.replace(old, new)
old = """    detect_epic()
        .and_then(|r| RlInstall::from_root(r, InstallSource::Epic))
        .or_else(|| detect_steam().and_then(|r| RlInstall::from_root(r, InstallSource::Steam)))"""
new = """    detect_epic()
        .and_then(|r| RlInstall::from_root(r, InstallSource::Epic))
        .or_else(|| detect_steam().and_then(|r| RlInstall::from_root(r, InstallSource::Steam)))
        .or_else(|| {
            for drive in 'C'..='Z' {
                let root = PathBuf::from(format!("{drive}:\\\\epicgames\\\\rocketleague"));
                if let Some(found) = RlInstall::from_root(root, InstallSource::Epic) {
                    return Some(found);
                }
            }
            None
        })"""
if old not in install:
    raise RuntimeError("Install detection section changed")
install = install.replace(old, new)
install_path.write_text(install, encoding="utf-8")

for language in ("fr", "en"):
    locale_path = root / "src" / "lib" / "i18n" / "locales" / language / "common.json"
    locale = json.loads(locale_path.read_text(encoding="utf-8"))
    locale["app"]["name"] = "Nerox6Swap"
    locale_path.write_text(json.dumps(locale, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

title_path = root / "src" / "components" / "shell" / "TitleBar.tsx"
title = title_path.read_text(encoding="utf-8")
title = title.replace('import appLogo from "@/assets/alxs-rl-mod-logo-source.png";', 'const appLogo = "/nerox-icon.svg";')
title_path.write_text(title, encoding="utf-8")

shutil.copy2(project / "theme" / "nerox-icon.svg", root / "public" / "nerox-icon.svg")
