import meta from "./rarity.json";

/** Ascending order used by the "rarity" sort. */
export const RARITIES = [
  "Common",
  "Uncommon",
  "Rare",
  "VeryRare",
  "Import",
  "Exotic",
  "BlackMarket",
  "Limited",
  "Premium",
  "Legacy",
  "Unknown",
] as const;
export type Rarity = (typeof RARITIES)[number];

const byId = meta as Record<string, string>;

export function rarityOf(id: number): Rarity {
  const r = byId[String(id)];
  return (RARITIES as readonly string[]).includes(r ?? "") ? (r as Rarity) : "Unknown";
}

export const RARITY_TONE: Record<Rarity, string> = {
  Common: "text-fg-muted",
  Uncommon: "text-[#9fb7a0]",
  Rare: "text-[#8fb0d4]",
  VeryRare: "text-[#a99bd0]",
  Import: "text-[#d09b9b]",
  Exotic: "text-[#d8c98f]",
  BlackMarket: "text-[#c58a6a]",
  Limited: "text-[#d9a84f]",
  Premium: "text-[#c9a45c]",
  Legacy: "text-[#9a9a9a]",
  Unknown: "text-fg-subtle",
};
