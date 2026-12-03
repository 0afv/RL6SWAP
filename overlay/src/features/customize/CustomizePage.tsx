import { useNavigate } from "@tanstack/react-router";
import { Check, Layers, Pencil, Plus, Repeat, SlidersHorizontal } from "lucide-react";
import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Page, PageHeader, Section } from "@/components/ui/layout";
import { formatRelative } from "@/lib/format";
import { useUi } from "@/stores/ui";
import type { Slot } from "../items/api";
import { ItemThumb } from "../items/components/ItemThumb";
import { SLOT_ICONS } from "../items/constants";
import { useCatalog, usePaints, useSwaps } from "../items/queries";
import { useApplyPreset, useCapturePreset, usePresets } from "../presets/queries";

const SLOTS_SHOWN: readonly Slot[] = [
  "body",
  "decal",
  "wheels",
  "boost",
  "topper",
  "antenna",
  "goalExplosion",
  "trail",
];

export function CustomizePage() {
  const { t } = useTranslation("customize");
  const navigate = useNavigate();
  const catalog = useCatalog();
  const swaps = useSwaps();
  const paints = usePaints();
  const presets = usePresets();
  const capture = useCapturePreset();
  const apply = useApplyPreset();
  const requestItems = useUi((s) => s.requestItems);
  const [name, setName] = useState("");

  const byId = useMemo(() => new Map(catalog.data?.items.map((i) => [i.id, i])), [catalog.data]);
  const paintHex = useMemo(() => new Map(paints.data?.map((p) => [p.id, p.hex])), [paints.data]);
  const recent = useMemo(
    () => [...(presets.data ?? [])].sort((a, b) => b.updatedAt.localeCompare(a.updatedAt)),
    [presets.data],
  );

  const edit = (slot: Slot) => {
    requestItems({ slot });
    void navigate({ to: "/items" });
  };

  return (
    <Page className="max-w-none">
      <PageHeader
        icon={SlidersHorizontal}
        eyebrow={t("eyebrow")}
        title={t("title")}
        subtitle={t("subtitle")}
      />

      <Section title={t("loadout.title")} description={t("loadout.description")}>
        <div className="grid gap-3" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))" }}>
          {SLOTS_SHOWN.map((slot) => {
            const swap = swaps.data?.find((s) => s.request.slot === slot);
            const wanted = swap ? byId.get(swap.request.wantedId) : undefined;
            const Icon = SLOT_ICONS[slot];
            const color =
              swap?.request.color ?? (swap?.request.paint ? paintHex.get(swap.request.paint) : undefined);
            return (
              <div
                key={slot}
                className="nx-tile flex items-center gap-3 rounded-lg border border-line bg-surface p-3"
              >
                {wanted ? (
                  <ItemThumb item={wanted} className="size-16 shrink-0" />
                ) : (
                  <div className="grid size-16 shrink-0 place-items-center rounded-[7px] bg-white/[0.03]">
                    <Icon className="size-5 text-fg-subtle/60" />
                  </div>
                )}
                <div className="min-w-0 flex-1">
                  <p className="flex items-center gap-1.5 text-[11px] uppercase tracking-[0.12em] text-fg-subtle">
                    <Icon className="size-3" />
                    {t(`slots.${slot}`)}
                  </p>
                  <p className="mt-0.5 truncate text-[13px] font-medium">
                    {swap ? swap.wantedLabel : t("loadout.stock")}
                  </p>
                  <div className="mt-1 flex items-center gap-1.5 text-[11px] text-fg-muted">
                    {color ? (
                      <>
                        <span
                          className="size-3 rounded-full border border-white/20"
                          style={{ backgroundColor: color }}
                        />
                        <span className="tabular-nums uppercase">
                          {swap?.request.color ?? t("loadout.officialPaint")}
                        </span>
                      </>
                    ) : swap ? (
                      <span>{t("loadout.noPaint")}</span>
                    ) : null}
                  </div>
                </div>
                <Button
                  size="icon-sm"
                  variant="ghost"
                  aria-label={swap ? t("loadout.edit") : t("loadout.choose")}
                  onClick={() => edit(slot)}
                >
                  {swap ? <Pencil /> : <Plus />}
                </Button>
              </div>
            );
          })}
        </div>
        <p className="text-xs text-fg-subtle">{t("loadout.hint")}</p>
      </Section>

      <Section title={t("configs.title")} description={t("configs.description")}>
        <form
          className="flex max-w-lg items-center gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            const trimmed = name.trim();
            if (!trimmed) return;
            capture.mutate(trimmed, { onSuccess: () => setName("") });
          }}
        >
          <Input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder={t("configs.namePlaceholder")}
            maxLength={60}
          />
          <Button type="submit" variant="primary" loading={capture.isPending} disabled={!name.trim()}>
            <Layers />
            {t("configs.save")}
          </Button>
        </form>

        {recent.length === 0 ? (
          <p className="text-[13px] text-fg-muted">{t("configs.empty")}</p>
        ) : (
          <ul className="flex flex-col divide-y divide-line rounded-lg border border-line bg-surface">
            {recent.map((p) => (
              <li key={p.id} className="flex items-center gap-3 px-3.5 py-2.5">
                <Layers className="size-4 shrink-0 text-fg-subtle" />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-[13px] font-medium">{p.name}</p>
                  <p className="text-[11px] text-fg-subtle">
                    {t("configs.swaps", { count: p.swaps.length })} · {formatRelative(p.updatedAt)}
                  </p>
                </div>
                <Button
                  size="sm"
                  variant="secondary"
                  loading={apply.isPending && apply.variables === p.id}
                  onClick={() => apply.mutate(p.id)}
                >
                  {apply.isSuccess && apply.variables === p.id ? <Check /> : <Repeat />}
                  {t("configs.apply")}
                </Button>
              </li>
            ))}
          </ul>
        )}
      </Section>
    </Page>
  );
}
