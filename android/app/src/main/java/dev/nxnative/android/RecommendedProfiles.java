package dev.nxnative.android;

import android.app.AlertDialog;
import android.content.Context;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * GU-D: Data-driven Recommended Game Profiles keyed by Title ID.
 * Derives solely from validated IC-G19 / Guardian gates; never forces settings without user consent.
 */
final class RecommendedProfiles {
    private RecommendedProfiles() {}

    static final class Entry {
        final String label, recommendedText, currentText, reason;
        final boolean matches;
        final Runnable apply;

        Entry(String label, String recommendedText, String currentText, String reason, boolean matches, Runnable apply) {
            this.label = label;
            this.recommendedText = recommendedText;
            this.currentText = currentText;
            this.reason = reason;
            this.matches = matches;
            this.apply = apply;
        }
    }

    static final class ProfileDef {
        final String titleId;
        final int version;
        final String summary;

        ProfileDef(String titleId, int version, String summary) {
            this.titleId = titleId;
            this.version = version;
            this.summary = summary;
        }
    }

    private static final Map<String, ProfileDef> PROFILES = new HashMap<>();
    static {
        PROFILES.put("0100C49025D3E000", new ProfileDef("0100C49025D3E000", 1,
                "Validated Mali-G925 60 FPS settings (FG, res & FPS stay yours)."));
        PROFILES.put("01007EF00011E000", new ProfileDef("01007EF00011E000", 1,
                "Validated Mali-G925 settings (Hyrule/Eclipse)."));
        PROFILES.put("010075101EF84000", new ProfileDef("010075101EF84000", 1,
                "Validated Mali-G925 settings (Eclipse)."));
        PROFILES.put("0100AD80208A8000", new ProfileDef("0100AD80208A8000", 1,
                "Validated Mali-G925 settings (FG stays yours)."));
        PROFILES.put("0100F7E00C70E000", new ProfileDef("0100F7E00C70E000", 2,
                "Validated Mali-G925 settings (res & FPS cap stay yours)."));
        PROFILES.put("010035F022078000", new ProfileDef("010035F022078000", 1,
                "Validated Mali-G925 settings (res & FPS cap stay yours)."));
    }

    private static final Set<String> PROMPTED_THIS_SESSION = new HashSet<>();

    static ProfileDef of(String titleId) {
        return titleId == null ? null : PROFILES.get(titleId.toUpperCase(java.util.Locale.ROOT));
    }

    static List<Entry> evaluate(Context c, String titleId) {
        ProfileDef def = of(titleId);
        if (def == null) return Collections.emptyList();
        List<Entry> out = new ArrayList<>();
        switch (def.titleId) {
            case "0100C49025D3E000": // FC27
                out.add(tbufGw(c, titleId, false, "Prevents texel-buffer flicker."));
                out.add(clipEmu(c, titleId, false, "Not needed."));
                out.add(classicRp(c, titleId, true, "Validated render pass mode."));
                out.add(bcnDecoder(c, titleId, Prefs.BCN_DECODE_GPU, "Offloads BCn decode to GPU."));
                out.add(bcnAlias(c, titleId, true, "Reuses BCn memory cleanly."));
                out.add(astc(c, titleId, true, "Lowers texture VRAM usage."));
                break;
            case "01007EF00011E000": // BOTW
                out.add(passDupNull(c, titleId, true, "Fixes G-buffer duplicate targets."));
                out.add(tbufGw(c, titleId, false, "Safe texel-buffer readback."));
                out.add(clipEmu(c, titleId, false, "Not needed."));
                out.add(classicRp(c, titleId, true, "Avoids Dynamic Rendering flicker."));
                break;
            case "010075101EF84000": // Stray
                out.add(tbufGw(c, titleId, false, "Prevents lighting flicker."));
                out.add(clipEmu(c, titleId, false, "Not needed."));
                out.add(classicRp(c, titleId, true, "Validated render pass mode."));
                out.add(astc(c, titleId, true, "Lowers texture VRAM usage."));
                break;
            case "0100AD80208A8000": // Demon Slayer 2
                out.add(clipEmu(c, titleId, true, "Prevents ClipDistance crash."));
                out.add(tbufGw(c, titleId, true, "Fixes white-screen flicker."));
                out.add(classicRp(c, titleId, true, "Validated render pass mode."));
                break;
            case "0100F7E00C70E000": // Hogwarts Legacy
                out.add(classicRpDynamic(c, titleId, "Avoids Classic RP crash."));
                out.add(tbufGw(c, titleId, true, "Fixes coat/skin/urn corruption."));
                out.add(envBool(c, titleId, "DM_VK_DISPATCH_ORDER", "Dispatch Order", true, "Fixes cloth/flag/Fig tearing."));
                out.add(envBool(c, titleId, "DM_VK_MALI_TBUF_GPU_SYNC", "Texel Buffer GPU Sync", true, "Faster recording (3.6-4.7 ms)."));
                out.add(bcnDecoder(c, titleId, Prefs.BCN_DECODE_AUTO, "Clean Auto BCn baseline."));
                out.add(bcnAlias(c, titleId, true, "Ordered GPU BCn alias sync."));
                out.add(clipEmu(c, titleId, false, "Not needed."));
                break;
            case "010035F022078000": // DRAGON BALL: Sparking! ZERO
                out.add(tbufGw(c, titleId, true, "Fixes black slab and skin."));
                out.add(bcnDecoder(c, titleId, Prefs.BCN_DECODE_GPU, "Avoids RVT CPU readback stalls."));
                out.add(bcnAlias(c, titleId, true, "Ordered GPU RVT alias sync."));
                out.add(classicRp(c, titleId, true, "Validated render pass mode."));
                out.add(clipEmu(c, titleId, false, "Not needed."));
                break;
        }
        return out;
    }

    private static boolean effectiveBool(Context c, String id, String envKey, boolean prefVal) {
        String ovr = Prefs.envLineValue(c, id, envKey);
        if (ovr != null) return "1".equals(ovr) || "true".equalsIgnoreCase(ovr);
        return prefVal;
    }

    private static Entry tbufGw(Context c, String id, boolean want, String reason) {
        boolean cur = effectiveBool(c, id, "DM_VK_TBUF_GW", Prefs.tbufGw(c, id));
        return new Entry("Texel Buffer GPU Writeback", want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> Prefs.tbufGw(c, id, want));
    }

    private static Entry passDupNull(Context c, String id, boolean want, String reason) {
        boolean cur = effectiveBool(c, id, "DM_VK_MALI_PASS_DUP_NULL", Prefs.maliPassDupNull(c, id));
        return new Entry("G-buffer Recovery", want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> Prefs.maliPassDupNull(c, id, want));
    }

    private static Entry clipEmu(Context c, String id, boolean want, String reason) {
        boolean cur = effectiveBool(c, id, "DM_VK_MALI_CLIP_EMU", Prefs.maliClipEmu(c, id));
        return new Entry("ClipDistance Emulation", want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> Prefs.maliClipEmu(c, id, want));
    }

    private static Entry classicRp(Context c, String id, boolean want, String reason) {
        String ovr = Prefs.envLineValue(c, id, "DM_VK_CLASSIC_RP");
        boolean cur = ovr != null ? ("1".equals(ovr) || "true".equalsIgnoreCase(ovr)) : Prefs.classicPasses(c, id);
        return new Entry("Classic render passes", want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> Prefs.classicPasses(c, id, want));
    }

    private static Entry classicRpDynamic(Context c, String id, String reason) {
        String ovr = Prefs.envLineValue(c, id, "DM_VK_CLASSIC_RP");
        boolean effectiveOn = ovr != null ? ("1".equals(ovr) || "true".equalsIgnoreCase(ovr))
                : (Prefs.classicPasses(c, id) || !Prefs.hasClassicPasses(c, id));
        return new Entry("Classic render passes", "OFF (Dynamic Rendering)", effectiveOn ? "ON" : "OFF (Dynamic Rendering)", reason, !effectiveOn,
                () -> Prefs.classicPasses(c, id, false));
    }

    private static Entry bcnDecoder(Context c, String id, int want, String reason) {
        int cur = Prefs.bcnDecoder(c, id);
        String ovr = Prefs.envLineValue(c, id, "DM_VK_MALI_BC_DECODE");
        if (ovr != null) {
            try { int parsed = Integer.parseInt(ovr); if (parsed >= 0 && parsed < Prefs.BCN_DECODERS.length) cur = parsed; } catch (NumberFormatException ignored) {}
        }
        return new Entry("BCn Decoder", Prefs.BCN_DECODERS[want], Prefs.BCN_DECODERS[cur], reason, cur == want, () -> Prefs.bcnDecoder(c, id, want));
    }

    private static Entry bcnAlias(Context c, String id, boolean want, String reason) {
        boolean cur = effectiveBool(c, id, "DM_VK_MALI_BC_ALIAS", Prefs.bcnAlias(c, id));
        return new Entry("BCn Alias", want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> Prefs.bcnAlias(c, id, want));
    }

    private static Entry astc(Context c, String id, boolean want, String reason) {
        boolean cur = effectiveBool(c, id, "DM_VK_MALI_TEX_OUTPUT", Prefs.texOutput(c, id) == Prefs.TEX_OUTPUT_ASTC4X4);
        return new Entry("ASTC Compression", want ? "ON (ASTC 4x4)" : "OFF", cur ? "ON (ASTC 4x4)" : "OFF", reason, cur == want,
                () -> Prefs.texOutput(c, id, want ? Prefs.TEX_OUTPUT_ASTC4X4 : Prefs.TEX_OUTPUT_UNCOMPRESSED));
    }

    private static Entry envBool(Context c, String id, String envKey, String label, boolean want, String reason) {
        String ovr = Prefs.envLineValue(c, id, envKey);
        boolean cur = ovr != null && ("1".equals(ovr) || "true".equalsIgnoreCase(ovr));
        return new Entry(label, want ? "ON" : "OFF", cur ? "ON" : "OFF", reason, cur == want, () -> {
            Prefs.clearEnvKey(c, id, envKey);
            String ge = Prefs.gameEnv(c, id);
            String line = envKey + "=" + (want ? "1" : "0");
            Prefs.gameEnv(c, id, ge.isEmpty() ? line : ge + "\n" + line);
        });
    }

    private static String prefKey(String id) {
        return "rec_profile_ver@" + id.toUpperCase(java.util.Locale.ROOT);
    }

    static boolean hasMismatch(Context c, String id) {
        for (Entry e : evaluate(c, id)) if (!e.matches) return true;
        return false;
    }

    static void maybePrompt(MainActivity a, Game g, Runnable again) {
        if (a == null || g == null) return;
        ProfileDef def = of(g.titleId);
        if (def == null) return;
        if (!PROMPTED_THIS_SESSION.add(def.titleId)) return;
        int seenVer = Prefs.of(a).getInt(prefKey(def.titleId), 0);
        if (seenVer >= def.version) return;
        if (!hasMismatch(a, def.titleId)) return;
        showDialog(a, g, again, false);
    }

    static void showDialog(MainActivity a, Game g, Runnable again, boolean manual) {
        if (a == null || g == null) return;
        ProfileDef def = of(g.titleId);
        if (def == null) return;

        List<Entry> entries = evaluate(a, def.titleId);
        LinearLayout box = new LinearLayout(a);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(Ui.dp(a, 16), Ui.dp(a, 6), Ui.dp(a, 16), Ui.dp(a, 4));
        TextView intro = Ui.small(a, def.summary);
        intro.setPadding(0, 0, 0, Ui.dp(a, 4));
        box.addView(intro);

        for (Entry e : entries) {
            String line = "• " + e.label + ": " + e.recommendedText
                    + (e.matches ? " (matches current)" : " (current: " + e.currentText + ")");
            if (!e.matches && e.reason != null && !e.reason.isEmpty()) line += "\n  " + e.reason;
            TextView row = Ui.body(a, line);
            row.setTextSize(12);
            row.setPadding(0, Ui.dp(a, 3), 0, 0);
            box.addView(row);
        }

        CheckBox remember = new CheckBox(a);
        remember.setText("Remember my choice for this game");
        remember.setPadding(0, Ui.dp(a, 6), 0, 0);
        box.addView(remember);

        ScrollView scroll = new ScrollView(a);
        scroll.addView(box);

        AlertDialog d = new PadFocus.Builder(a)
                .setTitle("Recommended Profile · " + g.name)
                .setView(scroll)
                .setPositiveButton("Use Recommended Settings", (dlg, w) -> {
                    for (Entry e : entries) e.apply.run();
                    if (remember.isChecked()) Prefs.of(a).edit().putInt(prefKey(def.titleId), def.version).commit();
                    again.run();
                })
                .setNegativeButton("Keep My Current Settings", (dlg, w) -> {
                    if (remember.isChecked()) Prefs.of(a).edit().putInt(prefKey(def.titleId), def.version).commit();
                })
                .setNeutralButton("Review Settings", null)
                .create();
        d.show();
    }
}
