import { Link, useNavigate } from "@tanstack/react-router";
import { Bookmark, BookmarkCheck, Library, PackageSearch, Repeat } from "lucide-react";
import { useDeferredValue, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { EmptyState, ErrorState, Skeleton } from "@/components/ui/feedback";
import { SearchInput } from "@/components/ui/input";
import { Page, PageHeader } from "@/components/ui/layout";
import { Select } from "@/components/ui/select";
import { cn } from "@/lib/cn";
import { formatNumber } from "@/lib/format";
import { useUi } from "@/stores/ui";
import { useCollection } from "../collection/store";
import { type CatalogItem, SLOTS, type Slot } from "../items/api";
import { ItemGrid } from "../items/components/ItemGrid";
import { ItemThumb } from "../items/components/ItemThumb";
import { itemLabel, itemNames, SLOT_ICONS, searchKey } from "../items/constants";
import { useCatalog, useItemPaints, usePaintLabel, usePaints } from "../items/queries";
import { RARITIES, RARITY_TONE, type Rarity, rarityOf } from "./rarity";

type Sort = "name" | "nameDesc" | "rarity" | "rarityDesc";

function ItemPanel({ item }: { item: CatalogItem }) {
  const { t } = useTranslation("catalog");
  const navigate = useNavigate();
  const paintLabel = usePaintLabel();
  const allPaints = usePaints();
  const itemPaints = useItemPaints(item.id);
  const entries = useCollection((s) => s.entries);
  const add = useCollection((s) => s.add);
  const remove = useCollection((s) => s.remove);
  const requestItems = useUi((s) => s.requestItems);
  const inCollection = entries.some((e) => e.id === item.id);
  const rarity = rarityOf(item.id);
  const names = itemNames(item);
  const variants = (allPaints.data ?? []).filter((p) => itemPaints.data?.includes(p.id));
  const SlotIcon = SLOT_ICONS[item.slot];

  return (
    <aside className="nx-rise flex flex-col gap-4 rounded-lg border border-line bg-surface p-4">
      <ItemThumb item={item} className="aspect-[4/3] w-full" iconClassName="size-8" />
      <div className="min-w-0">
        <h2 className="text-[17px] leading-tight">{itemLabel(item)}</h2>
        {names.fr !== names.en ? (
          <p className="mt-0.5 text-xs text-fg-subtle">
            {names.fr === itemLabel(item) ? names.en : names.fr}
          </p>
        ) : null}
      </div>
      <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5 text-[12.5px]">
        <dt className="text-fg-subtle">{t("detail.category")}</dt>
        <dd className="flex items-center gap-1.5">
          <SlotIcon className="size-3.5 text-fg-muted" />
          {t(`slots.${item.slot}`)}
        </dd>
        <dt className="text-fg-subtle">{t("detail.rarity")}</dt>
        <dd className={RARITY_TONE[rarity]}>{t(`rarity.${rarity}`)}</dd>
        <dt className="text-fg-subtle">{t("detail.package")}</dt>
        <dd className="truncate text-fg-muted" data-selectable title={item.package}>
          {item.package}
        </dd>
        {item.sharedPackage ? (
          <>
            <dt className="text-fg-subtle">{t("detail.shared")}</dt>
            <dd className="text-fg-muted">{t("detail.sharedHint")}</dd>
          </>
        ) : null}
        {item.locked ? (
          <>
            <dt className="text-fg-subtle">{t("detail.status")}</dt>
            <dd className="text-warning">{t("detail.locked")}</dd>
          </>
        ) : null}
      </dl>
      {variants.length > 0 ? (
        <div className="flex flex-col gap-2">
          <p className="text-xs text-fg-subtle">{t("detail.variants", { count: variants.length })}</p>
          <div className="flex flex-wrap gap-1.5">
            {variants.map((p) => (
              <span
                key={p.id}
                title={paintLabel(p.label)}
                className="size-5 rounded-full border border-white/20"
                style={{ backgroundColor: p.hex }}
              />
            ))}
          </div>
        </div>
      ) : null}
      <div className="flex flex-col gap-2 border-line border-t pt-4">
        <Button
          variant={inCollection ? "secondary" : "primary"}
          onClick={() => (inCollection ? remove(item.id) : add({ id: item.id, paint: 0, color: null }))}
        >
          {inCollection ? <BookmarkCheck /> : <Bookmark />}
          {inCollection ? t("detail.removeFromCollection") : t("detail.addToCollection")}
        </Button>
        <Button
          variant="secondary"
          disabled={item.locked}
          onClick={() => {
            requestItems({ slot: item.slot, wantedId: item.id, paint: 0, color: null });
            void navigate({ to: "/items" });
          }}
        >
          <Repeat />
          {t("detail.useInSwaps")}
        </Button>
      </div>
    </aside>
  );
}

export function CatalogPage() {
  const { t } = useTranslation("catalog");
  const catalog = useCatalog();
  const entries = useCollection((s) => s.entries);
  const [slot, setSlot] = useState<Slot>("body");
  const [rarity, setRarity] = useState<Rarity | "all">("all");
  const [sort, setSort] = useState<Sort>("name");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const deferred = useDeferredValue(search);

  const items = catalog.data?.items;
  const counts = useMemo(
    () =>
      Object.fromEntries((catalog.data?.counts ?? []).map((c) => [c.slot, c.count])) as Partial<
        Record<Slot, number>
      >,
    [catalog.data],
  );
  const collected = useMemo(() => new Set(entries.map((e) => e.id)), [entries]);

  const visible = useMemo(() => {
    const q = searchKey(deferred.trim());
    const rank = (i: CatalogItem) => RARITIES.indexOf(rarityOf(i.id));
    const list = (items ?? []).filter((i) => {
      if (i.slot !== slot) return false;
      if (rarity !== "all" && rarityOf(i.id) !== rarity) return false;
      if (!q) return true;
      const labels = itemNames(i);
      return searchKey(
        `${labels.fr} ${labels.en} ${i.labelFr} ${i.labelEn} ${i.asset} ${i.package}`,
      ).includes(q);
    });
    const byName = (a: CatalogItem, b: CatalogItem) => itemLabel(a).localeCompare(itemLabel(b));
    return list.sort((a, b) => {
      if (sort === "name") return byName(a, b);
      if (sort === "nameDesc") return byName(b, a);
      const d = sort === "rarity" ? rank(a) - rank(b) : rank(b) - rank(a);
      return d || byName(a, b);
    });
  }, [items, slot, rarity, deferred, sort]);

  const selected = selectedId !== null ? items?.find((i) => i.id === selectedId) : undefined;

  return (
    <Page className="max-w-none">
      <PageHeader
        icon={Library}
        eyebrow={t("eyebrow")}
        title={t("title")}
        subtitle={t("subtitle")}
        actions={
          <Button asChild variant="secondary">
            <Link to="/collection">
              <Bookmark />
              {t("openCollection", { count: collected.size })}
            </Link>
          </Button>
        }
      />

      <div className="flex flex-wrap gap-1 border-line border-b pb-3">
        {SLOTS.map((s) => {
          const Icon = SLOT_ICONS[s];
          const active = s === slot;
          return (
            <button
              key={s}
              type="button"
              onClick={() => {
                setSlot(s);
                setSelectedId(null);
              }}
              className={cn(
                "nx-row inline-flex h-8 items-center gap-2 rounded-[6px] px-3 text-[13px] font-medium",
                active ? "bg-white/[0.07] text-fg" : "text-fg-muted hover:bg-white/[0.04] hover:text-fg",
              )}
            >
              <Icon className={cn("size-3.5", active && "text-[var(--color-accent)]")} />
              {t(`slots.${s}`)}
              <span className="text-[11px] tabular-nums text-fg-subtle">{formatNumber(counts[s] ?? 0)}</span>
            </button>
          );
        })}
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <SearchInput
          value={search}
          onValueChange={setSearch}
          placeholder={t("searchPlaceholder", { slot: t(`slots.${slot}`).toLowerCase() })}
          className="min-w-64 flex-1"
        />
        <Select
          value={rarity}
          onValueChange={setRarity}
          className="w-44"
          options={[
            { value: "all" as const, label: t("filters.allRarities") },
            ...RARITIES.map((r) => ({ value: r, label: t(`rarity.${r}`) })),
          ]}
        />
        <Select
          value={sort}
          onValueChange={setSort}
          className="w-48"
          options={[
            { value: "name" as const, label: t("sort.name") },
            { value: "nameDesc" as const, label: t("sort.nameDesc") },
            { value: "rarity" as const, label: t("sort.rarity") },
            { value: "rarityDesc" as const, label: t("sort.rarityDesc") },
          ]}
        />
        <span className="text-xs tabular-nums text-fg-subtle">
          {t("resultCount", { count: visible.length })}
        </span>
      </div>

      {catalog.error ? (
        <ErrorState error={catalog.error} onRetry={() => void catalog.refetch()} />
      ) : (
        <div className="grid min-h-[max(520px,calc(100vh-17rem))] grid-cols-[minmax(0,1fr)_300px] gap-4">
          <div className="relative min-h-[440px]">
            {catalog.isLoading ? (
              <div className="grid grid-cols-5 gap-3">
                {Array.from({ length: 15 }, (_, i) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: static placeholders
                  <Skeleton key={i} className="h-44" />
                ))}
              </div>
            ) : visible.length === 0 ? (
              <EmptyState
                icon={PackageSearch}
                title={t("empty.title")}
                description={t("empty.description")}
              />
            ) : (
              <div className="absolute inset-0">
                <ItemGrid items={visible} selectedId={selectedId} onSelect={(i) => setSelectedId(i.id)} />
              </div>
            )}
          </div>
          {selected ? (
            <ItemPanel key={selected.id} item={selected} />
          ) : (
            <EmptyState
              className="rounded-lg border border-line border-dashed"
              icon={Library}
              title={t("detail.emptyTitle")}
              description={t("detail.emptyBody")}
            />
          )}
        </div>
      )}
    </Page>
  );
}
