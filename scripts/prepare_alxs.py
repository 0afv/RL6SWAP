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
