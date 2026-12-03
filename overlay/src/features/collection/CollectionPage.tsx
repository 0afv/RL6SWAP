import { Link, useNavigate } from "@tanstack/react-router";
import { Bookmark, Library, Repeat, Trash2, X } from "lucide-react";
import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/feedback";
import { SearchInput } from "@/components/ui/input";
import { Page, PageHeader } from "@/components/ui/layout";
import { Tooltip } from "@/components/ui/tooltip";
import { useUi } from "@/stores/ui";
import { RARITY_TONE, rarityOf } from "../catalog/rarity";
import { SLOTS } from "../items/api";
import { ItemThumb } from "../items/components/ItemThumb";
import { itemLabel, searchKey } from "../items/constants";
import { useCatalog } from "../items/queries";
import { useCollection } from "./store";

export function CollectionPage() {
  const { t } = useTranslation("collection");
  const navigate = useNavigate();
  const catalog = useCatalog();
  const { entries, remove, clear } = useCollection();
  const requestItems = useUi((s) => s.requestItems);
  const [search, setSearch] = useState("");
  const [confirmClear, setConfirmClear] = useState(false);

  const byId = useMemo(() => new Map(catalog.data?.items.map((i) => [i.id, i])), [catalog.data]);
  const rows = useMemo(() => {
    const q = searchKey(search.trim());
    return entries
      .map((e) => ({ entry: e, item: byId.get(e.id) }))
      .filter((r) => r.item && (!q || searchKey(itemLabel(r.item)).includes(q)));
  }, [entries, byId, search]);
  const missing = entries.length - entries.filter((e) => byId.has(e.id)).length;

  return (
    <Page className="max-w-none">
      <PageHeader
        icon={Bookmark}
        eyebrow={t("eyebrow")}
        title={t("title")}
        subtitle={t("subtitle")}
        actions={
          entries.length > 0 ? (
            confirmClear ? (
              <>
                <Button
                  variant="danger"
                  onClick={() => {
                    clear();
                    setConfirmClear(false);
                  }}
                >
                  <Trash2 />
                  {t("clearConfirm")}
                </Button>
                <Button variant="ghost" onClick={() => setConfirmClear(false)}>
                  {t("cancel")}
                </Button>
              </>
            ) : (
              <Button variant="secondary" onClick={() => setConfirmClear(true)}>
                <Trash2 />
                {t("clear")}
              </Button>
            )
          ) : undefined
        }
      />

      <p className="rounded-lg border border-line bg-surface px-3.5 py-2.5 text-[12.5px] text-fg-muted">
        {t("notice")}
      </p>

      {entries.length === 0 ? (
        <EmptyState
          icon={Bookmark}
          title={t("empty.title")}
          description={t("empty.description")}
          action={
            <Button asChild variant="primary">
              <Link to="/catalog">
                <Library />
                {t("empty.cta")}
              </Link>
            </Button>
          }
        />
      ) : (
        <>
          <div className="flex items-center gap-3">
            <SearchInput
              value={search}
              onValueChange={setSearch}
              placeholder={t("search")}
              className="max-w-sm flex-1"
            />
            <span className="text-xs tabular-nums text-fg-subtle">
              {t("count", { count: entries.length })}
            </span>
            {missing > 0 ? (
              <span className="text-xs text-warning">{t("missing", { count: missing })}</span>
            ) : null}
          </div>
          {SLOTS.map((slot) => {
            const group = rows.filter((r) => r.item?.slot === slot);
            if (group.length === 0) return null;
            return (
              <section key={slot} className="flex flex-col gap-2.5">
                <h2 className="text-[13px] uppercase tracking-[0.12em] text-fg-muted">
                  {t(`slots.${slot}`)} <span className="text-fg-subtle">{group.length}</span>
                </h2>
                <div
                  className="grid gap-3"
                  style={{ gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))" }}
                >
                  {group.map(({ entry, item }) =>
                    item ? (
                      <div
                        key={entry.id}
                        className="nx-tile flex gap-3 rounded-lg border border-line bg-surface p-2.5"
                      >
                        <ItemThumb item={item} className="size-16 shrink-0" />
                        <div className="flex min-w-0 flex-1 flex-col justify-between">
                          <div className="min-w-0">
                            <p className="line-clamp-2 text-[12.5px] leading-snug font-medium">
                              {itemLabel(item)}
                            </p>
                            <p className={`text-[11px] ${RARITY_TONE[rarityOf(item.id)]}`}>
                              {t(`rarity.${rarityOf(item.id)}`)}
                            </p>
                          </div>
                          <div className="flex items-center gap-1">
                            <Tooltip content={t("useInSwaps")}>
                              <Button
                                size="icon-sm"
                                variant="ghost"
                                aria-label={t("useInSwaps")}
                                disabled={item.locked}
                                onClick={() => {
                                  requestItems({
                                    slot: item.slot,
                                    wantedId: item.id,
                                    paint: entry.paint,
                                    color: entry.color,
                                  });
                                  void navigate({ to: "/items" });
                                }}
                              >
                                <Repeat />
                              </Button>
                            </Tooltip>
                            <Tooltip content={t("remove")}>
                              <Button
                                size="icon-sm"
                                variant="ghost"
                                aria-label={t("remove")}
                                onClick={() => remove(entry.id)}
                              >
                                <X />
                              </Button>
                            </Tooltip>
                            {entry.color ? (
                              <span
                                className="ml-auto size-4 rounded-full border border-white/20"
                                style={{ backgroundColor: entry.color }}
                              />
                            ) : null}
                          </div>
                        </div>
                      </div>
                    ) : null,
                  )}
                </div>
              </section>
            );
          })}
        </>
      )}
    </Page>
  );
}
