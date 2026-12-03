import {
  Activity,
  Bookmark,
  Brush,
  Gamepad2,
  House,
  Layers,
  Library,
  type LucideIcon,
  Map as MapIcon,
  Palette,
  Puzzle,
  Repeat,
  Settings,
  SlidersHorizontal,
  Store,
  Users,
  Volleyball,
} from "lucide-react";

export type NavSection = "overview" | "garage" | "custom" | "game" | "system";

export interface NavItem {
  to: string;
  /** Key in the `common` namespace (`nav.<key>`). */
  labelKey: string;
  icon: LucideIcon;
  section: NavSection;
  /** Command palette keywords (both languages). */
  keywords: string[];
  stage?: "experimental";
  /** The page changes game files: the active mods panel opens by default. */
  modifiesGame?: boolean;
}

/** Single source of truth for the sidebar, the router and the command palette. */
export const NAV: readonly NavItem[] = [
  {
    to: "/",
    labelKey: "nav.home",
    icon: House,
    section: "overview",
    keywords: ["home", "accueil", "dashboard"],
  },
  {
    to: "/catalog",
    labelKey: "nav.catalog",
    icon: Library,
    section: "garage",
    keywords: [
      "catalog",
      "catalogue",
      "items",
      "objets",
      "rarity",
      "rareté",
      "wheels",
      "roues",
      "decal",
      "body",
    ],
  },
  {
    to: "/customize",
    labelKey: "nav.customize",
    icon: SlidersHorizontal,
    section: "garage",
    keywords: ["customize", "personnalisation", "loadout", "configuration", "garage"],
    modifiesGame: true,
  },
  {
    to: "/items",
    labelKey: "nav.items",
    icon: Repeat,
    section: "garage",
    keywords: [
      "swap",
      "échange",
      "echange",
      "wheels",
      "roues",
      "boost",
      "decal",
      "car",
      "voiture",
      "paint",
      "peinture",
    ],
    modifiesGame: true,
  },
  {
    to: "/collection",
    labelKey: "nav.collection",
    icon: Bookmark,
    section: "garage",
    keywords: ["collection", "favorites", "favoris", "wishlist", "local"],
  },
  {
    to: "/presets",
    labelKey: "nav.presets",
    icon: Layers,
    section: "custom",
    keywords: ["loadout", "preset", "configuration", "share", "partage", "save", "sauvegarde"],
    modifiesGame: true,
  },
  {
    to: "/palette",
    labelKey: "nav.palette",
    icon: Palette,
    section: "custom",
    keywords: ["colors", "couleurs", "paint", "team", "équipe"],
    modifiesGame: true,
  },
  {
    to: "/decals",
    labelKey: "nav.decals",
    icon: Brush,
    section: "custom",
    keywords: ["custom", "png", "alphaconsole", "sticker"],
    modifiesGame: true,
    stage: "experimental",
  },
  {
    to: "/ball",
    labelKey: "nav.ball",
    icon: Volleyball,
    section: "custom",
    keywords: ["ball", "balle", "texture", "alphaconsole"],
    modifiesGame: true,
    stage: "experimental",
  },
  {
    to: "/market",
    labelKey: "nav.market",
    icon: Store,
    section: "custom",
    keywords: ["marketplace", "download", "télécharger", "alphaconsole", "bakkesplugins", "rl-designer"],
  },
  {
    to: "/play",
    labelKey: "nav.play",
    icon: Gamepad2,
    section: "game",
    keywords: ["launch", "lancer", "jouer", "eac", "offline"],
  },
  {
    to: "/maps",
    labelKey: "nav.maps",
    icon: MapIcon,
    section: "game",
    keywords: ["workshop", "map", "bakkesplugins", "lethamyr"],
    modifiesGame: true,
  },
  {
    to: "/multi",
    labelKey: "nav.multi",
    icon: Users,
    section: "game",
    keywords: [
      "multiplayer",
      "multijoueur",
      "friends",
      "amis",
      "lan",
      "tailscale",
      "rocket plugin",
      "host",
      "join",
    ],
    modifiesGame: true,
    stage: "experimental",
  },
  {
    to: "/tracker",
    labelKey: "nav.tracker",
    icon: Activity,
    section: "game",
    keywords: [
      "tracker",
      "overlay",
      "stats",
      "session",
      ...(__ALXS_PERSONAL__ ? ["mmr", "rank", "rang"] : []),
    ],
  },
  {
    to: "/extras",
    labelKey: "nav.extras",
    icon: Puzzle,
    section: "system",
    keywords: ["replays", "bakkesmod"],
  },
  {
    to: "/settings",
    labelKey: "nav.settings",
    icon: Settings,
    section: "system",
    keywords: ["settings", "réglages", "paramètres", "language", "langue", "backup", "sauvegarde"],
  },
];

/** Whether `pathname` is a page that changes game files. */
export function modifiesGame(pathname: string): boolean {
  return NAV.some((n) => n.modifiesGame && n.to !== "/" && pathname.startsWith(n.to));
}

export const NAV_SECTIONS: readonly NavSection[] = ["overview", "garage", "custom", "game", "system"];
