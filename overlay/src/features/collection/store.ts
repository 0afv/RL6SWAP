import { create } from "zustand";

export interface CollectionEntry {
  id: number;
  paint: number;
  color: string | null;
}

const KEY = "nerox6swap.collection";

function load(): CollectionEntry[] {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    if (!Array.isArray(saved)) return [];
    return saved
      .filter((e): e is CollectionEntry => Number.isInteger(e?.id))
      .map((e) => ({
        id: e.id,
        paint: Number(e.paint) || 0,
        color: typeof e.color === "string" ? e.color : null,
      }));
  } catch {
    return [];
  }
}

interface CollectionState {
  entries: CollectionEntry[];
  add: (entry: CollectionEntry) => void;
  remove: (id: number) => void;
  clear: () => void;
}

/** Local cosmetic collection: it never touches the Epic Games inventory. */
export const useCollection = create<CollectionState>((set, get) => {
  const commit = (entries: CollectionEntry[]) => {
    localStorage.setItem(KEY, JSON.stringify(entries));
    set({ entries });
  };
  return {
    entries: load(),
    add: (entry) => commit([...get().entries.filter((e) => e.id !== entry.id), entry]),
    remove: (id) => commit(get().entries.filter((e) => e.id !== id)),
    clear: () => commit([]),
  };
});
