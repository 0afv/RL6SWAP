import { Link } from "@tanstack/react-router";
import {
  ArrowUpRight,
  Bookmark,
  Brush,
  FolderSearch,
  Gamepad2,
  KeyRound,
  Library,
  Map as MapIcon,
  Palette,
  Repeat,
  Rocket,
  SlidersHorizontal,
} from "lucide-react";
import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { Page, Section } from "@/components/ui/layout";
import { useCollection } from "@/features/collection/store";
import { useDecalStatus } from "@/features/decals/queries";
import { useCatalog, useSwapHistory, useSwaps } from "@/features/items/queries";
import { useMapSession } from "@/features/maps/queries";
import { usePaletteStatus } from "@/features/palette/queries";
import { useLaunch } from "@/features/play/queries";
import { useKeysStatus } from "@/features/settings/api";
import { cn } from "@/lib/cn";
import { formatNumber, formatRelative } from "@/lib/format";
import { useGameStatus } from "@/lib/game";

function Row({
  to,
  icon: Icon,
  label,
  value,
  active,
}: {
  to: string;
  icon: typeof Repeat;
  label: string;
  value: ReactNode;
  active: boolean;
}) {
  return (
    <Link to={to} className="nx-row group flex items-center gap-3 px-3.5 py-3 hover:bg-white/[0.03]">
      <Icon className="size-4 shrink-0 text-fg-subtle" />
      <span className="w-28 shrink-0 text-[12.5px] text-fg-muted">{label}</span>
      <span className={cn("min-w-0 flex-1 truncate text-[13px]", active ? "text-fg" : "text-fg-subtle")}>
        {value}
      </span>
      <ArrowUpRight className="size-3.5 text-fg-subtle opacity-0 transition-opacity group-hover:opacity-100" />
    </Link>
  );
}

export function HomePage() {
  const { t } = useTranslation("home");
  const game = useGameStatus();
  const keys = useKeysStatus();
  const swaps = useSwaps();
  const palette = usePaletteStatus();
  const decal = useDecalStatus();
  const mapSession = useMapSession();
  const catalog = useCatalog();
  const history = useSwapHistory(true);
  const launch = useLaunch();
  const collectionCount = useCollection((s) => s.entries.length);

  const install = game.data?.install ?? null;
  const running = game.data?.running.running ?? false;
  const swapCount = swaps.data?.length ?? 0;
  const needsSetup = game.isSuccess && (!install || keys.data?.present === false);
  const events = [...(history.data ?? [])].reverse().slice(0, 6);
  const activePalette = palette.data?.active;
  const activeDecal = decal.data?.active;
  const map = mapSession.data;

  return (
    <Page className="gap-8 pt-9">
      <section className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <p className="mb-2 text-[11px] uppercase tracking-[0.18em] text-fg-subtle">{t("eyebrow")}</p>
          <h1 className="text-[34px] leading-none uppercase">Nerox6Swap</h1>
          <p className="mt-3 max-w-xl text-[13.5px] text-fg-muted">{t("subtitle")}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button
            variant="primary"
            size="lg"
            disabled={!install || running}
            loading={launch.isPending && launch.variables === true}
            onClick={() => launch.mutate(true)}
          >
            <Rocket />
            {t("playOnline")}
          </Button>
          <Button
            size="lg"
            disabled={!install || running}
            loading={launch.isPending && launch.variables === false}
            onClick={() => launch.mutate(false)}
          >
            <Gamepad2 />
            {t("playOffline")}
          </Button>
        </div>
      </section>

      {needsSetup ? (
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-warning/30 bg-warning/[0.05] p-4">
          <div className="flex items-center gap-3">
            {!install ? (
              <FolderSearch className="size-4 text-warning" />
            ) : (
              <KeyRound className="size-4 text-warning" />
            )}
            <div>
              <p className="text-[13px] font-medium">
                {!install ? t("setup.gameTitle") : t("setup.keysTitle")}
              </p>
              <p className="text-[13px] text-fg-muted">
                {!install ? t("setup.gameBody") : t("setup.keysBody")}
              </p>
            </div>
          </div>
          <Button asChild variant="outline" size="sm">
            <Link to="/settings">{t("setup.cta")}</Link>
          </Button>
        </div>
      ) : null}

      <div className="grid gap-6 @4xl:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
        <Section title={t("current.title")}>
          <div className="flex flex-col divide-y divide-line rounded-lg border border-line bg-surface">
            <Row
              to="/customize"
              icon={Repeat}
              label={t("current.items")}
              active={swapCount > 0}
              value={
                swapCount > 0
                  ? (swaps.data ?? [])
                      .slice(0, 3)
                      .map((s) => s.wantedLabel)
                      .join(" · ")
                  : t("current.stock")
              }
            />
            <Row
              to="/palette"
              icon={Palette}
              label={t("current.palette")}
              active={Boolean(activePalette)}
              value={activePalette?.paletteName ?? t("current.stockPalette")}
            />
            <Row
              to="/decals"
              icon={Brush}
              label={t("current.decal")}
              active={Boolean(activeDecal)}
              value={activeDecal ? `${activeDecal.displayName} · ${activeDecal.bodyName}` : t("current.none")}
            />
            <Row
              to="/maps"
              icon={MapIcon}
              label={t("current.map")}
              active={Boolean(map)}
              value={map ? `${map.mapName} → ${map.target}` : t("current.stockMaps")}
            />
          </div>

          <div className="grid gap-3 @2xl:grid-cols-3">
            {[
              {
                to: "/catalog",
                icon: Library,
                title: t("quick.catalog"),
                detail: t("quick.catalogCount", { count: formatNumber(catalog.data?.items.length ?? 0) }),
              },
              {
                to: "/collection",
                icon: Bookmark,
                title: t("quick.collection"),
                detail: t("quick.collectionCount", { count: collectionCount }),
              },
              {
                to: "/customize",
                icon: SlidersHorizontal,
                title: t("quick.customize"),
                detail: t("quick.customizeHint"),
              },
            ].map((q) => (
              <Link
                key={q.to}
                to={q.to}
                className="nx-tile flex flex-col gap-2 rounded-lg border border-line bg-surface p-3.5"
              >
                <q.icon className="size-4 text-[var(--color-accent)]" />
                <div>
                  <p className="text-[13px] font-medium">{q.title}</p>
                  <p className="text-xs text-fg-subtle">{q.detail}</p>
                </div>
              </Link>
            ))}
          </div>
        </Section>

        <div className="flex flex-col gap-6">
          <Section title={t("connection.title")}>
            <div className="flex flex-col gap-2.5 rounded-lg border border-line bg-surface p-3.5 text-[13px]">
              <div className="flex items-center gap-2">
                <span
                  className={cn(
                    "size-2 rounded-full",
                    !install ? "bg-warning" : running ? "bg-success animate-pulse-soft" : "bg-fg-muted",
                  )}
                />
                <span className="font-medium">
                  {!game.data
                    ? t("connection.checking")
                    : !install
                      ? t("connection.notFound")
                      : running
                        ? t("connection.running")
                        : t("connection.closed")}
                </span>
              </div>
              {install ? (
                <p className="truncate text-xs text-fg-muted" title={install.root}>
                  {install.root}
                </p>
              ) : null}
              <p className="text-xs text-fg-subtle">
                {keys.data?.present
                  ? t("connection.keysOk", { count: keys.data.count })
                  : t("connection.keysMissing")}
              </p>
            </div>
          </Section>

          <Section title={t("recent.title")}>
            {events.length === 0 ? (
              <p className="rounded-lg border border-line border-dashed p-4 text-[13px] text-fg-muted">
                {t("recent.empty")}
              </p>
            ) : (
              <ul className="flex flex-col divide-y divide-line rounded-lg border border-line bg-surface">
                {events.map((e) => (
                  <li key={`${e.at}-${e.swapId}-${e.kind}`} className="flex items-center gap-3 px-3.5 py-2.5">
                    <span className="w-16 shrink-0 text-[11px] uppercase tracking-wide text-fg-subtle">
                      {t(`recent.kind.${e.kind}`)}
                    </span>
                    <span className="min-w-0 flex-1 truncate text-[12.5px]">
                      {e.ownedLabel} → {e.wantedLabel}
                    </span>
                    <span className="shrink-0 text-[11px] text-fg-subtle">{formatRelative(e.at)}</span>
                  </li>
                ))}
              </ul>
            )}
          </Section>
        </div>
      </div>
    </Page>
  );
}
