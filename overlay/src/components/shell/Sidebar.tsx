import { Link, useRouterState } from "@tanstack/react-router";
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";
import { motion } from "motion/react";
import { useTranslation } from "react-i18next";
import { NAV, NAV_SECTIONS } from "@/app/nav";
import { Tooltip } from "@/components/ui/tooltip";
import { cn } from "@/lib/cn";
import { useAppInfo, useGameStatus } from "@/lib/game";
import { useUi } from "@/stores/ui";

function ConnectionCard({ collapsed }: { collapsed: boolean }) {
  const { t } = useTranslation();
  const { data } = useGameStatus();
  const install = data?.install ?? null;
  const running = data?.running.running ?? false;
  const tone = !data ? "bg-fg-subtle" : !install ? "bg-warning" : running ? "bg-success" : "bg-fg-muted";
  const title = !data
    ? t("states.loading")
    : !install
      ? t("game.notFound")
      : running
        ? t("game.running")
        : t("game.idle");
  const detail = install ? t(`game.${install.source}`) : null;

  const card = (
    <div
      className={cn(
        "flex items-center gap-2.5 rounded-[7px] border border-line px-2.5 py-2",
        collapsed && "justify-center px-0",
      )}
    >
      <span
        className={cn("size-2 shrink-0 rounded-full", tone, running && "animate-pulse-soft")}
        aria-hidden
      />
      {!collapsed ? (
        <div className="min-w-0 leading-tight">
          <p className="truncate text-[12px] font-medium">{title}</p>
          {detail ? <p className="truncate text-[11px] text-fg-subtle">{detail}</p> : null}
        </div>
      ) : null}
    </div>
  );
  return collapsed ? (
    <Tooltip content={detail ? `${title} · ${detail}` : title} side="right">
      {card}
    </Tooltip>
  ) : (
    card
  );
}

export function Sidebar() {
  const { t } = useTranslation();
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const collapsed = useUi((s) => s.sidebarCollapsed);
  const toggle = useUi((s) => s.toggleSidebar);
  const { data: info } = useAppInfo();

  const isActive = (to: string) => (to === "/" ? pathname === "/" : pathname.startsWith(to));

  return (
    <motion.nav
      animate={{ width: collapsed ? 60 : 236 }}
      transition={{ duration: 0.16, ease: "easeOut" }}
      className="relative z-30 flex shrink-0 flex-col border-line border-r bg-[#0e0e0f]"
    >
      <div className="flex-1 overflow-y-auto overflow-x-hidden px-2.5 pt-3 pb-2">
        {NAV_SECTIONS.map((section) => {
          const items = NAV.filter((n) => n.section === section);
          return (
            <div key={section} className="mb-3.5">
              {section !== "overview" ? (
                <p
                  className={cn(
                    "mb-1.5 h-4 px-2.5 font-display text-[10.5px] uppercase tracking-[0.14em] text-fg-subtle transition-opacity",
                    collapsed && "opacity-0",
                  )}
                >
                  {t(`nav.sections.${section}`)}
                </p>
              ) : null}
              <ul className="flex flex-col gap-0.5">
                {items.map((item) => {
                  const active = isActive(item.to);
                  const Icon = item.icon;
                  const link = (
                    <Link
                      to={item.to}
                      className={cn(
                        "nx-row group relative flex h-[30px] items-center gap-2.5 rounded-[6px] px-2.5 text-[13px] font-medium",
                        active
                          ? "bg-white/[0.055] text-fg"
                          : "text-fg-muted hover:bg-white/[0.035] hover:text-fg",
                      )}
                    >
                      {active ? (
                        <motion.span
                          layoutId="sidebar-active"
                          transition={{ duration: 0.16, ease: "easeOut" }}
                          className="absolute top-1.5 bottom-1.5 left-0 w-[2px] rounded-full bg-[var(--color-accent)]"
                        />
                      ) : null}
                      <Icon
                        className={cn(
                          "size-4 shrink-0",
                          active ? "text-[var(--color-accent)]" : "text-fg-subtle group-hover:text-fg-muted",
                        )}
                      />
                      <span className={cn("truncate", collapsed && "hidden")}>{t(item.labelKey)}</span>
                      {item.stage && !collapsed ? (
                        <span className="ml-auto rounded-[3px] border border-line px-1 text-[9.5px] uppercase tracking-wide text-fg-subtle">
                          {t(`nav.stages.${item.stage}`)}
                        </span>
                      ) : null}
                    </Link>
                  );
                  return (
                    <li key={item.to}>
                      {collapsed ? (
                        <Tooltip content={t(item.labelKey)} side="right">
                          {link}
                        </Tooltip>
                      ) : (
                        link
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          );
        })}
      </div>

      <div className="flex flex-col gap-2 border-line border-t p-2.5">
        <ConnectionCard collapsed={collapsed} />
        <div className="flex items-center justify-between gap-2">
          {!collapsed ? (
            <span className="truncate px-1 text-[11px] text-fg-subtle">v{info?.version ?? "…"}</span>
          ) : null}
          <button
            type="button"
            onClick={toggle}
            aria-label="Toggle sidebar"
            className={cn(
              "grid size-7 shrink-0 place-items-center rounded-[6px] text-fg-subtle hover:bg-white/[0.06] hover:text-fg",
              collapsed && "mx-auto",
            )}
          >
            {collapsed ? <PanelLeftOpen className="size-4" /> : <PanelLeftClose className="size-4" />}
          </button>
        </div>
      </div>
    </motion.nav>
  );
}
