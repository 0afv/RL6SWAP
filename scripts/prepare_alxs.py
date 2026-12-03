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

catalog_path = root / "src-tauri" / "src" / "catalog" / "game_db.rs"
catalog = catalog_path.read_text(encoding="utf-8")
old = """    let bytes = std::fs::read(&path).ok()?;
    let files = open_coalesced(&bytes, ring)?;
    let labels = product_labels(&files);
    (!labels.is_empty()).then_some(labels)"""
new = """    let bytes = match std::fs::read(&path) {
        Ok(bytes) => bytes,
        Err(error) => {
            tracing::warn!(file = %path.display(), %error, "localisation file unavailable");
            return None;
        }
    };
    let files = match open_coalesced(&bytes, ring) {
        Some(files) => files,
        None => {
            tracing::warn!(file = %path.display(), bytes = bytes.len(), keys = ring.len(), "localisation archive could not be decoded");
            return None;
        }
    };
    let labels = product_labels(&files);
    if labels.is_empty() {
        tracing::warn!(file = %path.display(), archives = files.len(), "localisation archive contains no recognised product labels");
        return None;
    }
    Some(labels)"""
if old not in catalog:
    raise RuntimeError("Catalog reader changed")

catalog = catalog.replace(old, new)
old_probe = """    for key in ring.keys() {
        let probe = crypto::ecb_decrypt(head, key);"""
new_probe = """    let mut candidates = 0usize;
    for key in ring.keys() {
        let probe = crypto::ecb_decrypt(head, key);"""
old_match = """        let plain = crypto::ecb_decrypt(&bytes[..usable], key);
        if let Some(parsed) = parse_coalesced(&plain) {
            return Some(parsed);
        }
    }
    None"""
new_match = """        candidates += 1;
        let plain = crypto::ecb_decrypt(&bytes[..usable], key);
        if let Some(parsed) = parse_coalesced(&plain) {
            return Some(parsed);
        }
    }
    tracing::warn!(keys = ring.len(), candidates, bytes = bytes.len(), "no AES key produced a valid coalesced archive");
    None"""
if old_probe not in catalog or old_match not in catalog:
    raise RuntimeError("Coalesced parser changed")
catalog = catalog.replace(old_probe, new_probe).replace(old_match, new_match)
catalog_path.write_text(catalog, encoding="utf-8")

mod_path = root / "src-tauri" / "src" / "catalog" / "mod.rs"
mod = mod_path.read_text(encoding="utf-8")
old = """    let products = source::from_game(game.unwrap_or_default());
    let index = resolver::PackageIndex::scan(&install.cooked_dir).map_err(AppError::Io)?;
    let mut snap = build_snapshot(&products, &index, build);"""
new = """    let index = resolver::PackageIndex::scan(&install.cooked_dir).map_err(AppError::Io)?;
    let products = if let Some(game) = game {
        source::from_game(game)
    } else {
        let mut found = Vec::new();
        if let Ok(entries) = std::fs::read_dir(&install.cooked_dir) {
            for entry in entries.flatten() {
                let name = entry.file_name().to_string_lossy().into_owned();
                if !name.to_ascii_lowercase().ends_with(".upk") {
                    continue;
                }
                let asset = resolver::package_base(&name);
                if asset.to_ascii_lowercase().ends_with("_t") {
                    continue;
                }
                if let Some(slot) = game_db::slot_from_asset(asset) {
                    found.push(source::Product {
                        id: game_db::synthetic_id(asset),
                        slot,
                        asset: asset.to_string(),
                        label_fr: source::humanize(asset),
                        label_en: Some(source::humanize(asset)),
                    });
                }
            }
        }
        found.sort_by(|a, b| a.asset.cmp(&b.asset));
        found.dedup_by(|a, b| a.asset.eq_ignore_ascii_case(&b.asset));
        tracing::info!(items = found.len(), "catalogue derived from local packages");
        found
    };
    let mut snap = build_snapshot(&products, &index, build);"""
if old not in mod:
    raise RuntimeError("Catalog build changed")
mod_path.write_text(mod.replace(old, new), encoding="utf-8")

source_path = root / "src-tauri" / "src" / "catalog" / "source.rs"
source = source_path.read_text(encoding="utf-8")
old = """            label_fr: fr.into(),"""
if old in source:
    raise RuntimeError("Unexpected catalog source")
old = """            .unwrap_or_else(|| humanize(&g.asset));
        out.push(Product {"""
new = """            .unwrap_or_else(|| humanize(&g.asset));
        let label_fr = friendly_name(&g.asset).unwrap_or(label_fr);
        out.push(Product {"""
if old not in source:
    raise RuntimeError("Product mapping changed")
source = source.replace(old, new)
anchor = "/// `WHEEL_AlphaRim`"
if anchor not in source:
    raise RuntimeError("Catalog source anchor changed")
mapping = """fn friendly_name(asset: &str) -> Option<String> {
    let lower = asset.to_ascii_lowercase();
    let name = match lower.as_str() {
        "body_grain" | "body_grain_sf" => "Fennec",
        "body_octane" => "Octane",
        "body_dominus" => "Dominus",
        "body_breakout" => "Breakout",
        "body_merc" => "Merc",
        "body_gizmo" => "Gizmo",
        "body_hotshot" => "Hotshot",
        "body_paladin" => "Paladin",
        "body_road_hog" | "body_roadhog" => "Road Hog",
        "body_venom" => "Venom",
        "body_xdevil" | "body_x_devil" => "X-Devil",
        _ => return None,
    };
    Some(name.to_string())
}

"""
source = source.replace(anchor, mapping + anchor)
source_path.write_text(source, encoding="utf-8")

mod = mod_path.read_text(encoding="utf-8")
old = """                        label_fr: source::humanize(asset),
                        label_en: Some(source::humanize(asset)),"""
new = """                        label_fr: source::friendly_name(asset).unwrap_or_else(|| source::humanize(asset)),
                        label_en: Some(source::humanize(asset)),"""
if old not in mod:
    raise RuntimeError("Fallback naming changed")
mod = mod.replace(old, new)
mod_path.write_text(mod, encoding="utf-8")
source = source_path.read_text(encoding="utf-8").replace("fn friendly_name(asset: &str)", "pub fn friendly_name(asset: &str)")
source_path.write_text(source, encoding="utf-8")

items_path = root / "src" / "features" / "items" / "ItemsPage.tsx"
items = items_path.read_text(encoding="utf-8")
old = """      return searchKey(`${i.labelFr} ${i.labelEn} ${i.asset} ${i.package}`).includes(q);"""
new = """      const aliases = i.slot === "body" && /grain/i.test(i.asset) ? "Fennec" : "";
      return searchKey(`${i.labelFr} ${i.labelEn} ${i.asset} ${i.package} ${aliases}`).includes(q);"""
if old not in items:
    raise RuntimeError("Search changed")
items_path.write_text(items.replace(old, new), encoding="utf-8")

colors_path = root / "src" / "features" / "items" / "components" / "ItemColorOptions.tsx"
colors = colors_path.read_text(encoding="utf-8")
anchor = "export function colorMode("
names = """const PAINT_NAMES: Record<number, string> = {
  1: "Rouge carmin",
  2: "Vert lime",
  3: "Noir",
  4: "Bleu ciel",
  5: "Bleu cobalt",
  6: "Terre de Sienne",
  7: "Vert forêt",
  8: "Violet",
  9: "Rose",
  10: "Orange",
  11: "Gris",
  12: "Blanc titane",
  13: "Jaune safran",
};

"""
if anchor not in colors:
    raise RuntimeError("Paint anchor changed")
colors = colors.replace(anchor, names + anchor)
old = """      {mode === "paint" ? (
        <div className="flex flex-wrap gap-1.5">"""
new = """      {paints.length > 0 ? (
        <div className="flex flex-col gap-2">
          <span className="text-xs text-fg-subtle">Peintures Rocket League</span>
          <div className="flex flex-wrap gap-1.5">"""
if old not in colors:
    raise RuntimeError("Paint UI changed")
colors = colors.replace(old, new)
colors = colors.replace('aria-pressed={paint === p.id}', 'aria-pressed={mode === "paint" && paint === p.id}')
colors = colors.replace('{p.label}\n            </button>', '{PAINT_NAMES[p.id] ?? p.label}\n            </button>')
old = """          ))}
        </div>
      ) : null}
      {mode === "custom" && color ? ("""
new = """          ))}
          </div>
        </div>
      ) : null}
      {mode === "custom" && color ? ("""
if old not in colors:
    raise RuntimeError("Paint layout changed")
colors = colors.replace(old, new)
colors_path.write_text(colors, encoding="utf-8")

import urllib.request

names = {}
for lang in ("FRA", "INT"):
    url = "https://api.velocityrl.tech/v2/rl/products?all=true&l=" + lang
    try:
        with urllib.request.urlopen(url, timeout=35) as response:
            payload = json.load(response)
        products = payload.get("products", [])
        if len(products) < 1000:
            raise RuntimeError("Incomplete item catalog")
        for item in products:
            asset = str(item.get("internal_name", "")).strip().lower()
            name = item.get("name")
            if asset and isinstance(name, str) and name.strip():
                names.setdefault(asset, {})["fr" if lang == "FRA" else "en"] = name.strip()
        print(f"Catalog {lang}: {len(products)} products, {len(names)} assets")
    except Exception as error:
        print(f"Catalog {lang}: {error}", file=sys.stderr)

names_path = root / "src" / "features" / "items" / "names.json"
names_path.write_text(json.dumps(names, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

constants_path = root / "src" / "features" / "items" / "constants.ts"
constants = constants_path.read_text(encoding="utf-8")
constants = 'import names from "./names.json";\n' + constants
old = """export function itemLabel(item: Pick<CatalogItem, "labelFr" | "labelEn">): string {
  return i18n.language === "fr" ? item.labelFr : item.labelEn;
}"""
new = """const catalogNames = names as Record<string, { fr?: string; en?: string }>;

function lookupName(asset: string) {
  const key = asset.toLowerCase().replace(/\\.upk$/i, "");
  const candidates = [
    key,
    key.replace(/_sf$/, ""),
    key.replace(/_t$/, ""),
    key.replace(/_t_sf$/, ""),
  ];
  for (const candidate of candidates) {
    if (catalogNames[candidate]) return catalogNames[candidate];
  }
  return undefined;
}

export function itemNames(item: Pick<CatalogItem, "asset" | "labelFr" | "labelEn">) {
  const record = lookupName(item.asset);
  return {
    fr: record?.fr ?? record?.en ?? item.labelFr,
    en: record?.en ?? record?.fr ?? item.labelEn,
  };
}

export function itemLabel(item: Pick<CatalogItem, "asset" | "labelFr" | "labelEn">): string {
  const labels = itemNames(item);
  return i18n.language.startsWith("fr") ? labels.fr : labels.en;
}"""
if old not in constants:
    raise RuntimeError("Item labels changed")
constants_path.write_text(constants.replace(old, new), encoding="utf-8")

items = items_path.read_text(encoding="utf-8")
items = items.replace('import { itemLabel, searchKey } from "./constants";', 'import { itemLabel, itemNames, searchKey } from "./constants";')
old = """      const aliases = i.slot === "body" && /grain/i.test(i.asset) ? "Fennec" : "";
      return searchKey(`${i.labelFr} ${i.labelEn} ${i.asset} ${i.package} ${aliases}`).includes(q);"""
new = """      const labels = itemNames(i);
      return searchKey(`${labels.fr} ${labels.en} ${i.labelFr} ${i.labelEn} ${i.asset} ${i.package}`).includes(q);"""
if old not in items:
    raise RuntimeError("Search mapping changed")
items_path.write_text(items.replace(old, new), encoding="utf-8")


# Reference products are matched to installed packages before being displayed.
reference_path = Path(__file__).resolve().parents[1] / "catalog" / "items.tsv"
if not reference_path.is_file():
    raise RuntimeError("Missing reference product catalog")
reference_target = root / "src-tauri" / "src" / "catalog" / "items.tsv"
reference_target.write_bytes(reference_path.read_bytes())

source_path = root / "src-tauri" / "src" / "catalog" / "source.rs"
source = source_path.read_text(encoding="utf-8")
anchor = "/// `WHEEL_AlphaRim`"
reference_code = """pub fn from_reference() -> Vec<Product> {
    include_str!("items.tsv")
        .lines()
        .filter_map(|line| {
            let parts: Vec<&str> = line.split('\\t').collect();
            if parts.len() != 7 {
                return None;
            }
            let id = parts[0].parse::<u32>().ok()?;
            let slot = match parts[1] {
                "Body" => Slot::Body,
                "Decal" => Slot::Decal,
                "Wheels" => Slot::Wheels,
                "Rocket Boost" => Slot::Boost,
                "Topper" => Slot::Topper,
                "Antenna" => Slot::Antenna,
                "Goal Explosion" => Slot::GoalExplosion,
                "Trail" => Slot::Trail,
                "Paint Finish" => Slot::PaintFinish,
                _ => return None,
            };
            let package = parts[4];
            let asset = package
                .strip_suffix(".upk")
                .or_else(|| package.strip_suffix(".UPK"))
                .unwrap_or(package)
                .trim_end_matches("_SF")
                .trim_end_matches("_sf");
            if asset.is_empty() || parts[2].is_empty() {
                return None;
            }
            Some(Product {
                id,
                slot,
                asset: asset.to_string(),
                label_fr: parts[2].to_string(),
                label_en: Some(parts[2].to_string()),
            })
        })
        .collect()
}

"""
if anchor not in source:
    raise RuntimeError("Reference source insertion point changed")
source_path.write_text(source.replace(anchor, reference_code + anchor), encoding="utf-8")

mod_path = root / "src-tauri" / "src" / "catalog" / "mod.rs"
mod = mod_path.read_text(encoding="utf-8")
old = """    let mut snap = build_snapshot(&products, &index, build);"""
new = """    let mut reference = source::from_reference();
    let known: std::collections::HashSet<String> = reference
        .iter()
        .map(|p| p.asset.to_ascii_lowercase())
        .collect();
    reference.extend(products.into_iter().filter(|p| !known.contains(&p.asset.to_ascii_lowercase())));
    let mut snap = build_snapshot(&reference, &index, build);"""
if old not in mod:
    raise RuntimeError("Reference catalog insertion point changed")
mod_path.write_text(mod.replace(old, new, 1), encoding="utf-8")

constants_path = root / "src" / "features" / "items" / "constants.ts"
constants = constants_path.read_text(encoding="utf-8")
old = """  const record = lookupName(item.asset);"""
new = """  const record = "sharedPackage" in item && item.sharedPackage ? undefined : lookupName(item.asset);"""
if old not in constants:
    raise RuntimeError("Name resolution insertion point changed")
constants = constants.replace(old, new, 1)
constants = constants.replace('Pick<CatalogItem, "asset" | "labelFr" | "labelEn">', 'Pick<CatalogItem, "asset" | "labelFr" | "labelEn" | "sharedPackage">')
constants_path.write_text(constants, encoding="utf-8")

items_path = root / "src" / "features" / "items" / "ItemsPage.tsx"
items = items_path.read_text(encoding="utf-8")
old = """      if (i.slot !== slot) return false;"""
new = """      if (i.slot !== slot) return false;"""
if old not in items:
    raise RuntimeError("Item filtering insertion point changed")
# Search continues to use both localized labels and original product names.
print("Reference products loaded from local catalog")


recolor_path = root / "src-tauri" / "src" / "upk" / "recolor.rs"
recolor = recolor_path.read_text(encoding="utf-8")
old = """        let is_material = class == "MaterialInstanceConstant";
        if !is_colour_module && !is_material {
            continue;
        }"""
new = """        let is_material = class == "MaterialInstanceConstant";
        let is_parameter = class == "MaterialExpressionVectorParameter";
        if !is_colour_module && !is_material && !is_parameter {
            continue;
        }"""
if old not in recolor:
    raise RuntimeError("Recolor export filter changed")
recolor = recolor.replace(old, new, 1)
old = """        let changed = if is_material {
            r.material(&fields, pkg)
        } else {
            let mut changed = false;"""
new = """        let changed = if is_material {
            r.material(&fields, pkg)
        } else if is_parameter {
            props::find(&fields, "DefaultValue")
                .filter(|p| p.size == 16)
                .is_some_and(|p| r.triple(p.value_pos, true))
        } else {
            let mut changed = false;"""
if old not in recolor:
    raise RuntimeError("Recolor parameter dispatch changed")
recolor = recolor.replace(old, new, 1)
recolor_path.write_text(recolor, encoding="utf-8")


engine_path = root / "src-tauri" / "src" / "swap" / "engine.rs"
engine = engine_path.read_text(encoding="utf-8")
old = """    if let Some(target) = req.custom_color() {
        let mut textures_changed = false;
        if req.color_mode == ColorMode::Exact {"""
new = """    if let Some(target) = req.custom_color() {
        let mode = if target.value == 0.0 {
            ColorMode::Exact
        } else {
            req.color_mode
        };
        let mut textures_changed = false;
        if mode == ColorMode::Exact {"""
if old not in engine:
    raise RuntimeError("Custom colour engine changed")
engine = engine.replace(old, new, 1)
old = """        out = recolor(out, &keys, target, req.color_mode, textures_changed)?;"""
new = """        out = recolor(out, &keys, target, mode, textures_changed)?;"""
if old not in engine:
    raise RuntimeError("Custom colour application changed")
engine_path.write_text(engine.replace(old, new, 1), encoding="utf-8")

recolor_path = root / "src-tauri" / "src" / "upk" / "recolor.rs"
recolor = recolor_path.read_text(encoding="utf-8")
old = """    #[test]
    fn linear_target_matches_srgb_decoding() {"""
new = """    #[test]
    fn black_exact_covers_grey_and_coloured_materials() {
        let black = Target::from_hex("#000000").unwrap().linear();
        for rgb in [[0.8, 0.8, 0.8], [0.3, 0.7, 0.9], [1.5, 0.8, 0.2]] {
            assert!(close(colorize_exact(rgb, black, true), [0.0; 3]));
        }
    }

    #[test]
    fn linear_target_matches_srgb_decoding() {"""
if old not in recolor:
    raise RuntimeError("Recolor tests changed")
recolor_path.write_text(recolor.replace(old, new, 1), encoding="utf-8")


texture_path = root / "src-tauri" / "src" / "swap" / "texture_color.rs"
texture = texture_path.read_text(encoding="utf-8")
old = """    out
}

fn decode(cooked: &Path, body: &[u8], t: &Texture2D, max_width: u32) -> Option<RgbaImage> {"""
new = """    for t in textures {
        let name = t.name.to_ascii_lowercase();
        if (name.ends_with("_d") || name.contains("diffuse"))
            && !out.iter().any(|(item, _)| item.export_index == t.export_index)
        {
            out.push((t, String::new()));
        }
    }
    out
}

fn decode(cooked: &Path, body: &[u8], t: &Texture2D, max_width: u32) -> Option<RgbaImage> {"""
if old not in texture:
    raise RuntimeError("Texture discovery changed")
texture = texture.replace(old, new, 1)
old = """    #[test]
    fn colour_textures_are_diffuse_ones() {"""
new = """    #[test]
    fn colour_textures_are_diffuse_ones() {"""
if old not in texture:
    raise RuntimeError("Texture test insertion changed")
texture_path.write_text(texture, encoding="utf-8")

engine_path = root / "src-tauri" / "src" / "swap" / "engine.rs"
engine = engine_path.read_text(encoding="utf-8")
old = """        if req.color_mode == ColorMode::Exact {"""
if old in engine:
    raise RuntimeError("Expected black paint patch is missing")
old = """        let mut textures_changed = false;
        if mode == ColorMode::Exact {"""
new = """        let mut textures_changed = false;
        if mode == ColorMode::Exact || req.slot == crate::catalog::Slot::Decal {"""
if old not in engine:
    raise RuntimeError("Exact colour engine changed")
engine = engine.replace(old, new, 1)
old = """        out = recolor(out, &keys, target, mode, textures_changed)?;"""
new = """        let mode = if req.slot == crate::catalog::Slot::Decal {
            ColorMode::Exact
        } else {
            mode
        };
        out = recolor(out, &keys, target, mode, textures_changed)?;"""
if old not in engine:
    raise RuntimeError("Recolor call changed")
engine_path.write_text(engine.replace(old, new, 1), encoding="utf-8")


# ── Interface ────────────────────────────────────────────────────────────────

def deep_merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def replace_once(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise RuntimeError(f"{path.name}: expected section changed: {old[:60]!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


shutil.copy2(project / "theme" / "nerox.css", root / "public" / "nerox.css")
shutil.copy2(project / "theme" / "nerox-icon.svg", root / "public" / "nerox-icon.svg")

overlay = project / "overlay" / "src"
for source_file in sorted(overlay.rglob("*")):
    if not source_file.is_file():
        continue
    relative = source_file.relative_to(overlay)
    if relative.parts[0] == "locales":
        target = root / "src" / "lib" / "i18n" / "locales" / relative.parts[1] / relative.parts[2]
        merged = deep_merge(json.loads(target.read_text(encoding="utf-8")), json.loads(source_file.read_text(encoding="utf-8")))
        target.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        continue
    target = root / "src" / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_file, target)

rarity = {}
for line in (project / "catalog" / "items.tsv").read_text(encoding="utf-8").splitlines():
    parts = line.split("\t")
    if len(parts) == 7 and parts[0].isdigit():
        rarity[parts[0]] = parts[3]
(root / "src" / "features" / "catalog" / "rarity.json").write_text(json.dumps(rarity, separators=(",", ":")), encoding="utf-8")

globals_path = root / "src" / "styles" / "globals.css"
replace_once(globals_path, '@import "@fontsource-variable/inter";\n', "")
replace_once(globals_path, "  --accent: #7c6cff;\n  --accent-2: #2f7bff;", "  --accent: #c9a45c;\n  --accent-2: #2f7bff;")
replace_once(root / "src" / "stores" / "fx.ts", '["#7c6cff", "#2f7bff", "#ff7a1a"]', '["#c9a45c", "#2f7bff", "#ff7a1a"]')
replace_once(
    root / "src" / "components" / "ui" / "button.tsx",
    '"bg-[var(--color-accent)] text-white shadow-[inset_0_1px_0_rgb(255_255_255/0.14)]',
    '"bg-[var(--color-accent)] text-[#17130b]',
)

replace_once(
    root / "src" / "app" / "router.tsx",
    '  page("/items", () => import("@/features/items/ItemsPage"), "ItemsPage"),',
    '  page("/items", () => import("@/features/items/ItemsPage"), "ItemsPage"),\n'
    '  page("/catalog", () => import("@/features/catalog/CatalogPage"), "CatalogPage"),\n'
    '  page("/collection", () => import("@/features/collection/CollectionPage"), "CollectionPage"),\n'
    '  page("/customize", () => import("@/features/customize/CustomizePage"), "CustomizePage"),',
)

ui_path = root / "src" / "stores" / "ui.ts"
replace_once(ui_path, 'interface UiState {', 'export interface ItemsIntent {\n  slot: Slot;\n  wantedId?: number;\n  paint?: number;\n  color?: string | null;\n}\n\ninterface UiState {')
replace_once(ui_path, 'import { persist } from "zustand/middleware";', 'import { persist } from "zustand/middleware";\nimport type { Slot } from "@/features/items/api";')
replace_once(ui_path, '  /** Preset the Presets page', '  /** Slot (and optionally wanted item) the swaps page should open on, then clears it. */\n  itemsIntent: ItemsIntent | null;\n  /** Preset the Presets page')
replace_once(ui_path, '  editPreset: (id: string | null) => void;', '  editPreset: (id: string | null) => void;\n  requestItems: (intent: ItemsIntent | null) => void;')
replace_once(ui_path, '      presetToEdit: null,', '      presetToEdit: null,\n      itemsIntent: null,')
replace_once(ui_path, '      editPreset: (presetToEdit) => set({ presetToEdit }),', '      editPreset: (presetToEdit) => set({ presetToEdit }),\n      requestItems: (itemsIntent) => set({ itemsIntent }),')

replace_once(
    root / "src" / "features" / "items" / "ItemsPage.tsx",
    "  const lockedInSlot = useMemo(",
    """  const itemsIntent = useUi((s) => s.itemsIntent);
  const requestItems = useUi((s) => s.requestItems);
  useEffect(() => {
    if (!itemsIntent || !swaps.data) return;
    requestItems(null);
    if (itemsIntent.wantedId === undefined) return changeSlot(itemsIntent.slot);
    setSlot(itemsIntent.slot);
    setOwnedId(null);
    setWantedId(itemsIntent.wantedId);
    setPaint(itemsIntent.paint ?? 0);
    setColor(itemsIntent.color ?? null);
    setBodyFilter("auto");
    setSearch("");
    setStep("owned");
    // biome-ignore lint/correctness/useExhaustiveDependencies: changeSlot only reads swaps
  }, [itemsIntent, swaps.data, requestItems]);

  const lockedInSlot = useMemo(""",
)
print("Interface applied")
