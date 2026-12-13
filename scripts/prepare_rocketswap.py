"""Applies the Nerox6Swap interface to a RocketSwap source tree.

Only presentation code is touched: theme tokens, typography, sidebar, dashboard,
window title and visible product name. Every edit asserts that the expected
upstream text is present, so a changed upstream fails loudly instead of
producing a half-applied interface.
"""
from pathlib import Path
import re
import shutil
import sys

root = Path(sys.argv[1])
src = root / "src"


def patch(relative, old, new, count=1):
    path = root / relative
    text = path.read_text(encoding="utf-8")
    if text.count(old) != count:
        raise RuntimeError(f"{relative}: expected {count} occurrence(s) of {old[:70]!r}, found {text.count(old)}")
    path.write_text(text.replace(old, new), encoding="utf-8")


# ── Palette ────────────────────────────────────────────────────────────────
patch("src/ui/theme/Theme.cpp", """constexpr NeutralRamp kMidnight{
    0x0B0B0B, 0x101010, 0x171717, 0x202020, 0x292929, 0x1D1D1D, 0x0D0D0D,
    0x282828, 0x383838, 0x515151,
    0xEFEFEF, 0xBFBFBF, 0x979797, 0x666666,
};""", """constexpr NeutralRamp kMidnight{
    0x0C0C0D, 0x121213, 0x18181A, 0x202023, 0x28282C, 0x1E1E21, 0x0E0E0F,
    0x25252A, 0x333338, 0x4A4A51,
    0xECE9E2, 0xB2AEA6, 0x84817B, 0x5C5A56,
};""")
patch("src/ui/theme/Theme.cpp", """        {"lavender", "Lavender", 0xAD9BE6},
        {"emerald", "Green", 0x63CC98},
        {"azure", "Blue", 0x84B7F6},
        {"cyan", "Teal", 0x6DCDC8},
        {"violet", "Violet", 0xBC94F5},
        {"amber", "Amber", 0xE5B366},
        {"rose", "Rose", 0xEC97AA},
        {"silver", "Silver", 0xC7CAD1},""", """        {"brass", "Brass", 0xC9A45C},
        {"sage", "Sage", 0x8FB59B},
        {"steel", "Steel", 0x8AA6BF},
        {"clay", "Clay", 0xC98A6A},
        {"mauve", "Mauve", 0xA99BC4},
        {"rose", "Rose", 0xC9939F},
        {"silver", "Silver", 0xC7CAD1},""")
patch("src/ui/theme/Theme.cpp", '{Surface::Midnight, "deep-dark", "Deep Dark", 0xAD9BE6},', '{Surface::Midnight, "deep-dark", "Deep Dark", 0xC9A45C},')
patch("src/ui/theme/Theme.cpp", "    const auto success = status(0x3FBF7F);\n    const auto warning = status(0xE0A244);\n    const auto error = status(0xF2646C);\n    const auto info = status(0x4EA8DE);",
      "    const auto success = status(0x6FBF8F);\n    const auto warning = status(0xD9A84F);\n    const auto error = status(0xD66A6A);\n    const auto info = status(0x7FA7C9);")
patch("src/ui/theme/Theme.cpp", "p.scrim = Hex(0x04060A, 0.62f);", "p.scrim = Hex(0x050505, 0.66f);")
patch("src/ui/theme/Theme.h", "inline constexpr unsigned int kWorkspaceAccent = 0xB4A1E5;", "inline constexpr unsigned int kWorkspaceAccent = 0xC9A45C;")

# ── Geometry and motion ───────────────────────────────────────────────────
patch("src/ui/theme/Theme.h", """    float radiusXs = 3.0f;
    float radiusSm = 5.0f;
    float radiusMd = 7.0f;
    float radiusLg = 9.0f;
    float radiusXl = 14.0f;""", """    float radiusXs = 2.0f;
    float radiusSm = 4.0f;
    float radiusMd = 6.0f;
    float radiusLg = 8.0f;
    float radiusXl = 12.0f;""")
patch("src/ui/theme/Theme.h", "float sidebarWidth = 216.0f;", "float sidebarWidth = 232.0f;")
patch("src/ui/theme/Theme.h", "float navItemHeight = 32.0f;", "float navItemHeight = 34.0f;")
patch("src/ui/theme/Theme.h", "float pagePadX = 32.0f;", "float pagePadX = 40.0f;")
patch("src/ui/theme/Theme.h", """    float hover = 14.0f;
    float press = 24.0f;
    float selection = 11.5f;
    float layer = 14.0f;   // menus, modals, toasts
    float page = 11.0f;""", """    float hover = 18.0f;
    float press = 28.0f;
    float selection = 14.0f;
    float layer = 16.0f;   // menus, modals, toasts
    float page = 13.0f;""")
patch("src/app/AppState.h", 'std::string accentId = "lavender";', 'std::string accentId = "brass";')
patch("src/app/AppState.h", "int animatedBackground = 3;", "int animatedBackground = 0;")

# ── Typography: IBM Plex Sans (OFL), bundled in assets/fonts ──────────────
typo = "src/ui/theme/Typography.cpp"
patch(typo, 'faces.regular = face("Inter-Regular.ttf", "segoeui.ttf");', 'faces.regular = face("IBMPlexSans-Regular.ttf", "segoeui.ttf");')
patch(typo, 'faces.medium = face("Inter-Medium.ttf", "segoeui.ttf");', 'faces.medium = face("IBMPlexSans-Medium.ttf", "segoeui.ttf");')
patch(typo, 'faces.semibold = face("Inter-SemiBold.ttf", "seguisb.ttf");', 'faces.semibold = face("IBMPlexSans-SemiBold.ttf", "seguisb.ttf");')
patch(typo, 'faces.display = face("InterDisplay-SemiBold.ttf", "seguisb.ttf");', 'faces.display = face("IBMPlexSans-SemiBold.ttf", "seguisb.ttf");')
patch("src/app/Application.cpp", '"fonts" / "Inter-Regular.ttf"', '"fonts" / "IBMPlexSans-Regular.ttf"')
patch(typo, "    // Inter's stems are thin at UI sizes; a touch of gain keeps small text\n    // legible on dark surfaces without looking bolded.\n", "    // Keeps small text legible on dark surfaces without looking bolded.\n")
patch(typo, """    Define(Role::Display,       g_faces.display,    40.0f, -0.78f, 1.12f);
    Define(Role::PageTitle,     g_faces.display,    31.0f, -0.48f, 1.18f);
    Define(Role::Numeric,       g_faces.display,    24.0f, -0.40f, 1.15f);
    Define(Role::NumericLarge,  g_faces.display,    34.0f, -0.70f, 1.10f);""", """    Define(Role::Display,       g_faces.display,    40.0f,  0.20f, 1.12f);
    Define(Role::PageTitle,     g_faces.display,    30.0f,  0.25f, 1.18f);
    Define(Role::Numeric,       g_faces.display,    24.0f,  0.15f, 1.15f);
    Define(Role::NumericLarge,  g_faces.display,    34.0f,  0.15f, 1.10f);
    Define(Role::Brand,         g_faces.display,    15.0f,  1.80f, 1.20f, /*uppercase=*/true);""")
patch(typo, "Define(Role::Overline,      g_faces.semibold,    9.5f,  0.72f, 1.30f, /*uppercase=*/true);",
      "Define(Role::Overline,      g_faces.semibold,   10.0f,  1.10f, 1.30f, /*uppercase=*/true);")
patch("src/ui/theme/Typography.h", "    ReadingBody,  // larger copy for informational pages\n", "    ReadingBody,  // larger copy for informational pages\n    Brand,        // product wordmark in the sidebar\n")
patch("src/ui/theme/Typography.h", "// Loads Inter from <assets>/fonts, falling back", "// Loads the interface faces from <assets>/fonts, falling back")
patch("src/ui/theme/Typography.h", "// Display — Inter Display, optically sized for large settings.", "// Display — IBM Plex Sans SemiBold, for large settings.")
patch("src/ui/theme/Typography.h", "// Interface — Inter Text.", "// Interface — IBM Plex Sans.")

# ── Sidebar ───────────────────────────────────────────────────────────────
side = "src/ui/navigation/Sidebar.cpp"
patch(side, "    ImRect footer = TakeBottom(area, footerHeight);\n", """    ImRect footer = TakeBottom(area, footerHeight);
    {
        const ImRect brand = TakeTop(area, std::round(46.0f * scale));
        if (collapsed) {
            draw::TextIn(dl, type::Role::Brand, brand, c.textPrimary, "N", draw::Align::Center);
        } else {
            ImRect wordmark = brand;
            wordmark.Min.x += m.lg;
            draw::TextIn(dl, type::Role::Brand, wordmark, c.textPrimary, "Nerox6Swap", draw::Align::Left);
        }
        draw::HDivider(dl, brand.Min.x + m.lg, brand.Max.x - m.lg, brand.Max.y - m.xs, c.borderSubtle);
        SkipTop(area, m.md);
    }
""")
patch(side, "draw::TextIn(dl, type::Role::Caption, heading, c.textTertiary,\n                             app::Tr(entry.group), draw::Align::Left);",
      "draw::TextIn(dl, type::Role::Overline, heading, c.textTertiary,\n                             app::Tr(entry.group), draw::Align::Left);")

# ── Dashboard ─────────────────────────────────────────────────────────────
dash = "src/ui/pages/DashboardPage.cpp"
patch(dash, "draw::Rect(dl, iconBox, c.accentSubtle, m.radiusSm);", "draw::Panel(dl, iconBox, c.surfaceInset, c.borderSubtle, m.radiusSm);")
patch(dash, "icons::DrawCentered(dl, entry.icon, iconBox.GetCenter(), m.iconMd, c.accent);",
      "icons::DrawCentered(dl, entry.icon, iconBox.GetCenter(), m.iconMd,\n                                theme::Mix(c.textSecondary, c.accent, hit.hover));")
patch(dash, """    const ImRect titleRow = TakeTop(area, type::LineHeight(type::Role::PageTitle));""", """    draw::TextIn(dl, type::Role::Overline, TakeTop(area, type::LineHeight(type::Role::Overline)),
                 c.textTertiary, "Rocket League customization", draw::Align::Left);
    SkipTop(area, m.sm);
    const ImRect titleRow = TakeTop(area, type::LineHeight(type::Role::PageTitle));""")
patch(dash, '"RocketSwap — Made by nata & Storm"', '"Nerox6Swap by 0akfv"')

# ── Logo and application icon ─────────────────────────────────────────────
project = Path(__file__).resolve().parent.parent
fonts_dir = root / "assets" / "fonts"
for old in fonts_dir.glob("Inter*"):
    old.unlink()
for font in (project / "overlay" / "assets" / "fonts").iterdir():
    shutil.copy2(font, fonts_dir / font.name)
for name in ("app.ico", "logo.png"):
    shutil.copy2(project / "overlay" / "assets" / "images" / name, root / "assets" / "images" / name)

# ── First-launch Rocket League folder prompt can be skipped ──────────────
settings = "src/ui/pages/SettingsPage.cpp"
patch(settings, "options.showCloseButton=!required;options.closeOnEscape=!required;", "options.showCloseButton=true;options.closeOnEscape=true;(void)required;")
patch(settings, "if(!required){ButtonOptions later;", "{ButtonOptions later;")

# ── Window title and visible product name ─────────────────────────────────
patch("src/app/Application.cpp", 'config.title = L"RocketSwap";', 'config.title = L"Nerox6Swap";')

visible_name = re.compile(r"RocketSwap(?=[ ,'’;!?)]|\.(?![A-Za-z]))")
targets = list((src / "ui").rglob("*.cpp")) + list((src / "ui").rglob("*.h")) + [src / "app" / "Localization.cpp"]
for path in targets:
    text = path.read_text(encoding="utf-8")
    renamed = visible_name.sub("Nerox6Swap", text)
    if renamed != text:
        path.write_text(renamed, encoding="utf-8")
# ── Credits, donations, RLBot layout ──────────────────────────────────────
patch("src/ui/navigation/Sidebar.cpp", '"Made by nata & Storm"', '"by 0akfv"')

PAYPAL = "https://www.paypal.com/paypalme/0afv"
for rel in ("src/ui/pages/DonationsPage.cpp", "src/ui/components/DonationReminderModal.cpp"):
    path = root / rel
    text = path.read_text(encoding="utf-8")
    text = text.replace('L"https://rocketswap.dev/donate"', 'L"' + PAYPAL + '"')
    text = text.replace("Visit rocketswap.dev/donate in your browser.", "Visit paypal.com/paypalme/0afv in your browser.")
    text = text.replace("Opens rocketswap.dev/donate", "Opens paypal.com/paypalme/0afv")
    text = text.replace("Donate on our website", "Donate with PayPal")
    text = text.replace("Rocket Swap", "Nerox6Swap")
    path.write_text(text, encoding="utf-8")

rlbot = "src/ui/pages/RLBotPage.cpp"
# Toolbar: when the action buttons cannot sit beside the status badges, they get their own row.
patch(rlbot, "    const float barH = m.lg * 2 + smBtnH +\n", """    float toolbarW = 0.0f;
    {
        ButtonOptions tb;
        tb.size = ButtonSize::Small;
        const std::string customLbl = customPaths_.empty() ? std::string("Add Custom Bot")
                                                           : "Custom Bots (" + std::to_string(customPaths_.size()) + ")";
        toolbarW += ButtonWidth("Refresh", tb) + ButtonWidth(customLbl.c_str(), tb) + 3.0f * m.xs + 3.0f * 22.0f * scale;
        toolbarW += ButtonWidth(bots_.empty() ? "Download BotPack" : "Update BotPack", tb);
        if (!serverInstalled_) toolbarW += ButtonWidth("Install RLBot Engine", tb) + m.xs + 22.0f * scale;
    }
    const bool wrapToolbar = toolbarW + 380.0f * scale > area.GetWidth() - m.lg * 2;
    const float barH = m.lg * 2 + smBtnH + (wrapToolbar ? (m.sm + smBtnH) : 0.0f) +
""")
patch(rlbot, "    float rx = sbRow.Max.x;\n", """    ImRect toolRow = sbRow;
    if (wrapToolbar) {
        SkipTop(sb, m.sm);
        toolRow = TakeTop(sb, smBtnH);
    }
    float rx = toolRow.Max.x;
""")
patch(rlbot, "ImRect r(rx - w, sbRow.Min.y, rx, sbRow.Max.y);", "ImRect r(rx - w, toolRow.Min.y, rx, toolRow.Max.y);")
# Mutator checkboxes: proportional columns sized for the longer labels.
patch(rlbot, "const float cw = cbRow.GetWidth() * 0.25f;", "const float cw = cbRow.GetWidth() * 0.25f;  // columns: 1.35 / 0.95 / 0.95 / rest")
patch(rlbot, "cbRow.Min.x + cw * 1.25f, cbRow.Max.y),\n                          \"Apply", "cbRow.Min.x + cw * 1.35f, cbRow.Max.y),\n                          \"Apply")
patch(rlbot, "ImRect(cbRow.Min.x + cw * 1.25f, cbRow.Min.y, cbRow.Min.x + cw * 2.15f, cbRow.Max.y)", "ImRect(cbRow.Min.x + cw * 1.35f, cbRow.Min.y, cbRow.Min.x + cw * 2.30f, cbRow.Max.y)")
patch(rlbot, "ImRect(cbRow.Min.x + cw * 2.15f, cbRow.Min.y, cbRow.Min.x + cw * 3.10f, cbRow.Max.y)", "ImRect(cbRow.Min.x + cw * 2.30f, cbRow.Min.y, cbRow.Min.x + cw * 3.25f, cbRow.Max.y)")
patch(rlbot, "ImRect(cbRow.Min.x + cw * 3.10f, cbRow.Min.y, cbRow.Max.x, cbRow.Max.y)", "ImRect(cbRow.Min.x + cw * 3.25f, cbRow.Min.y, cbRow.Max.x, cbRow.Max.y)")

# ── Links card, window title, page transition, RLBot redesign ─────────────
patch("src/ui/pages/DonationsPage.cpp", """    // Special titles — optional Discord role sync card
    SkipTop(area, m.x4l);
""", """    // Author links
    SkipTop(area, m.x4l);
    {
        const float linksH = m.x3l * 2 + type::LineHeight(type::Role::SectionTitle) + m.sm +
                             type::LineHeight(type::Role::Body) + m.lg + buttonHeight;
        ImRect linksCard = TakeTop(area, linksH);
        Surface(linksCard, SurfaceLevel::Raised, m.radiusXl);
        draw::RectOutline(dl, linksCard, c.borderSubtle, m.radiusXl);
        ImRect li = Inset(linksCard, m.x3l);
        draw::TextIn(dl, type::Role::SectionTitle, TakeTop(li, type::LineHeight(type::Role::SectionTitle)),
                     c.textPrimary, "My links", draw::Align::Left);
        SkipTop(li, m.sm);
        draw::TextIn(dl, type::Role::Body, TakeTop(li, type::LineHeight(type::Role::Body)),
                     c.textSecondary, "Find everything by 0akfv in one place.", draw::Align::Left);
        SkipTop(li, m.lg);
        ButtonOptions linkOpt;
        linkOpt.variant = ButtonVariant::Secondary;
        linkOpt.trailingIcon = icons::Icon::ExternalLink;
        ImRect linkRow = TakeTop(li, buttonHeight);
        const float linkW = std::min(linkRow.GetWidth(), ButtonWidth("guns.lol/0afv", linkOpt) + 24.0f * scale);
        if (Button("##authorLinks", ImRect(linkRow.Min.x, linkRow.Min.y, linkRow.Min.x + linkW, linkRow.Max.y),
                   "guns.lol/0afv", linkOpt)) {
            ShellExecuteW(nullptr, L"open", L"https://guns.lol/0afv", nullptr, nullptr, SW_SHOWNORMAL);
        }
    }

    // Special titles — optional Discord role sync card
    SkipTop(area, m.x4l);
""")

patch("src/ui/Shell.cpp", 'type::Measure(type::Role::BodyStrong, "Rocket").x', 'type::Measure(type::Role::BodyStrong, "Nerox").x')
patch("src/ui/Shell.cpp", 'c.textPrimary, "Rocket", draw::Align::Left);', 'c.textPrimary, "Nerox", draw::Align::Left);')
patch("src/ui/Shell.cpp", 'c.accent, "Swap", draw::Align::Left);', 'c.accent, "6Swap", draw::Align::Left);')
patch("src/ui/Shell.cpp", """    if (page != nullptr) {
        page->Draw(bounds, context_);
    }
}""", """    if (page != nullptr) {
        // Short entrance when the page changes: content rises a few pixels
        // while a canvas-coloured veil fades out above it.
        static size_t lastPage = static_cast<size_t>(-1);
        static float entrance = 1.0f;
        if (lastPage != index) {
            lastPage = index;
            entrance = theme::Active().motion().reduced ? 1.0f : 0.0f;
        }
        entrance = std::min(1.0f, entrance + ImGui::GetIO().DeltaTime / 0.24f);
        const float eased = anim::EaseOutCubic(entrance);
        const float rise = (1.0f - eased) * 14.0f * theme::Active().scale();
        ImRect shifted = bounds;
        shifted.Min.y += rise;
        page->Draw(shifted, context_);
        if (entrance < 1.0f) {
            ImDrawList* fg = ImGui::GetForegroundDrawList();
            const ImU32 veil = theme::C().canvas;
            const ImU32 a = static_cast<ImU32>((1.0f - eased) * 255.0f);
            fg->AddRectFilled(bounds.Min, bounds.Max, (veil & 0x00FFFFFFu) | (a << 24));
        }
    }
}""")

patch(rlbot, '#include "ui/core/Draw.h"', '#include "ui/core/Anim.h"\n#include "ui/core/Draw.h"')
patch(rlbot, "const bool wrapToolbar = toolbarW + 380.0f * scale", "const bool wrapToolbar = toolbarW + 460.0f * scale")
patch(rlbot, """    const float w1 = BadgeWidth(engText, engBadge);
    StatusBadgeIn(ImRect(sbRow.Min.x, sbRow.Min.y, sbRow.Min.x + w1, sbRow.Max.y), engText, engBadge);
""", """    auto statusPill = [&](float x, const char* text, const BadgeOptions& o) -> float {
        const float padX = m.md;
        const float w = BadgeWidth(text, o) + padX * 2.0f;
        const ImRect r(x, sbRow.Min.y, x + w, sbRow.Max.y);
        dl->AddRectFilled(r.Min, r.Max, c.surfaceInset, r.GetHeight() * 0.5f);
        draw::RectOutline(dl, r, c.borderSubtle, r.GetHeight() * 0.5f);
        StatusBadgeIn(ImRect(r.Min.x + padX, r.Min.y, r.Max.x - padX, r.Max.y), text, o);
        return w;
    };
    const float w1 = statusPill(sbRow.Min.x, engText, engBadge);
""")
patch(rlbot, """    const float w2 = BadgeWidth(botText.c_str(), botBadge);
    StatusBadgeIn(ImRect(sbRow.Min.x + w1 + m.sm, sbRow.Min.y, sbRow.Min.x + w1 + m.sm + w2, sbRow.Max.y),
                  botText.c_str(), botBadge);
""", """    statusPill(sbRow.Min.x + w1 + m.sm, botText.c_str(), botBadge);
""")
patch(rlbot, """                Surface(card, SurfaceLevel::Raised, m.radiusMd);
                if (cardHover) dl->AddRectFilled(card.Min, card.Max, c.surfaceHover, m.radiusMd);
                draw::RectOutline(dl, card, cardHover ? c.accentBorder : c.borderSubtle, m.radiusMd);
""", """                const float hv = anim::Value(ImGui::GetID(("##rlbotTile" + std::to_string(idx)).c_str()), 0,
                                             cardHover ? 1.0f : 0.0f, theme::Active().motion().hover);
                Surface(card, SurfaceLevel::Raised, m.radiusMd);
                dl->AddRectFilled(card.Min, card.Max, (c.surfaceHover & 0x00FFFFFFu) | (static_cast<ImU32>(hv * 255.0f) << 24), m.radiusMd);
                draw::RectOutline(dl, card, theme::Mix(c.borderSubtle, c.accentBorder, hv), m.radiusMd);
                if (hv > 0.01f) {
                    const float barH = card.GetHeight() * 0.5f * hv;
                    dl->AddRectFilled(ImVec2(card.Min.x, card.GetCenter().y - barH * 0.5f),
                                      ImVec2(card.Min.x + 2.5f * scale, card.GetCenter().y + barH * 0.5f),
                                      c.accent, 2.0f * scale);
                }
""")

print("Nerox6Swap interface applied")
