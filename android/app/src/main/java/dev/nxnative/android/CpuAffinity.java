package dev.nxnative.android;

import android.app.AlertDialog;
import android.content.Context;
import android.util.Log;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.TreeSet;

/**
 * M8B-0C: Optional per-game CPU affinity and runtime topology discovery.
 * Never hardcodes logical core IDs or assumes a fixed SoC layout.
 * Auto remains the default for all games; any affinity failure falls back to Auto.
 */
final class CpuAffinity {
    private CpuAffinity() {}

    static final int MODE_AUTO = 0;
    static final int MODE_PERF = 1;
    static final int MODE_BALANCED = 2;
    static final int MODE_EFFICIENCY = 3;
    static final int MODE_CUSTOM = 4;

    static final String[] MODE_NAMES = {"Auto (Android default)", "Performance (experimental)", "Balanced (experimental)", "Efficiency (experimental)", "Custom cores..."};
    static final String[] MODE_SHORT = {"Auto", "Perf", "Bal", "Eff", "Custom"};

    private static final String KEY_MODE = "cpu_affinity_mode";
    private static final String KEY_MASK = "cpu_affinity_mask";

    static final class Core {
        final int id;
        final long maxKhz;
        final boolean allowed;

        Core(int id, long maxKhz, boolean allowed) {
            this.id = id;
            this.maxKhz = maxKhz;
            this.allowed = allowed;
        }
    }

    static final class Topology {
        final long allowedMask;
        final List<Core> cores;
        final boolean hasMultiCluster;

        Topology(long allowedMask, List<Core> cores, boolean hasMultiCluster) {
            this.allowedMask = allowedMask;
            this.cores = cores;
            this.hasMultiCluster = hasMultiCluster;
        }
    }

    static Topology detect() {
        long[] raw = null;
        try {
            raw = Native.cpuTopology();
        } catch (UnsatisfiedLinkError ignored) {}

        List<Core> cores = new ArrayList<>();
        long allowedMask = 0L;
        if (raw != null && raw.length >= 2) {
            allowedMask = raw[0];
            for (int i = 1; i < raw.length; i++) {
                int id = i - 1;
                cores.add(new Core(id, raw[i], ((allowedMask >> id) & 1L) != 0L));
            }
        } else {
            int n = Math.min(64, Math.max(1, Runtime.getRuntime().availableProcessors()));
            for (int id = 0; id < n; id++) {
                long khz = readMaxKhzSysfs(id);
                allowedMask |= (1L << id);
                cores.add(new Core(id, khz, true));
            }
        }
        TreeSet<Long> freqs = new TreeSet<>();
        for (Core c : cores) if (c.allowed && c.maxKhz > 0) freqs.add(c.maxKhz);
        return new Topology(allowedMask, cores, freqs.size() >= 2);
    }

    private static long readMaxKhzSysfs(int cpu) {
        try {
            File f = new File("/sys/devices/system/cpu/cpu" + cpu + "/cpufreq/cpuinfo_max_freq");
            String s = new String(Files.readAllBytes(f.toPath()), StandardCharsets.US_ASCII).trim();
            return Long.parseLong(s);
        } catch (Exception ignored) {
            return 0L;
        }
    }

    static int mode(Context c, String titleId) {
        int m = Prefs.of(c).getInt(Prefs.gameKey(KEY_MODE, titleId), MODE_AUTO);
        return (m >= MODE_AUTO && m <= MODE_CUSTOM) ? m : MODE_AUTO;
    }

    static long customMask(Context c, String titleId, Topology topo) {
        long m = Prefs.of(c).getLong(Prefs.gameKey(KEY_MASK, titleId), topo.allowedMask);
        long eff = m & topo.allowedMask;
        return eff != 0L ? eff : topo.allowedMask;
    }

    static void set(Context c, String titleId, int mode, long customMask) {
        Prefs.of(c).edit()
                .putInt(Prefs.gameKey(KEY_MODE, titleId), mode)
                .putLong(Prefs.gameKey(KEY_MASK, titleId), customMask)
                .commit();
    }

    static long resolveMask(Context c, String titleId, Topology topo) {
        int m = mode(c, titleId);
        if (m == MODE_AUTO) return 0L;
        if (m == MODE_CUSTOM) return customMask(c, titleId, topo);

        TreeSet<Long> sorted = new TreeSet<>();
        for (Core k : topo.cores) if (k.allowed && k.maxKhz > 0) sorted.add(k.maxKhz);
        if (sorted.size() < 2) return topo.allowedMask;

        Long[] tiers = sorted.toArray(new Long[0]);
        long minFreq = tiers[0];
        long maxFreq = tiers[tiers.length - 1];
        long mask = 0L;
        for (Core k : topo.cores) {
            if (!k.allowed) continue;
            if (m == MODE_PERF && k.maxKhz > minFreq) mask |= (1L << k.id);
            else if (m == MODE_BALANCED && (tiers.length < 3 || k.maxKhz < maxFreq)) mask |= (1L << k.id);
            else if (m == MODE_EFFICIENCY && k.maxKhz < maxFreq) mask |= (1L << k.id);
        }
        return mask != 0L ? mask : topo.allowedMask;
    }

    static String label(Context c, String titleId) {
        int m = mode(c, titleId);
        if (m == MODE_AUTO) return "Auto";
        Topology topo = detect();
        long mask = resolveMask(c, titleId, topo);
        int cnt = Long.bitCount(mask);
        return MODE_SHORT[m] + " (" + cnt + " cores)";
    }

    static String shortTag(Context c, String titleId) {
        int m = mode(c, titleId);
        if (m == MODE_AUTO) return "Auto";
        Topology topo = detect();
        long mask = resolveMask(c, titleId, topo);
        return MODE_SHORT[m] + "(" + Long.bitCount(mask) + "c)";
    }

    static int applyAtRuntime(Context c, String titleId, String reason) {
        int m = mode(c, titleId);
        if (m == MODE_AUTO) return 0;
        Topology topo = detect();
        long reqMask = resolveMask(c, titleId, topo);
        long effMask = reqMask & topo.allowedMask;
        if (effMask == 0L) effMask = topo.allowedMask;
        try {
            int rc = Native.applyAffinityMask(effMask);
            if (rc < 0) {
                Log.w("nxnative", String.format(Locale.ROOT,
                        "cpu-affinity: requested=%s(0x%x) allowed=0x%x result=err(%d) fallback=Auto reason=%s",
                        MODE_SHORT[m], reqMask, topo.allowedMask, rc, reason));
                Native.applyAffinityMask(0L);
            } else if (rc > 0) {
                Log.i("nxnative", String.format(Locale.ROOT,
                        "cpu-affinity: requested=%s(0x%x) effective=0x%x allowed=0x%x threads=%d reason=%s",
                        MODE_SHORT[m], reqMask, effMask, topo.allowedMask, rc, reason));
            }
            return rc;
        } catch (UnsatisfiedLinkError e) {
            return -1;
        }
    }

    static Ui.Setting row(MainActivity a, Game g, Runnable done) {
        String id = g.titleId;
        return new Ui.Setting(a, "🧠", "CPU affinity", v -> {
            Topology topo = detect();
            int cur = mode(a, id);
            new PadFocus.Builder(a).setTitle("CPU affinity · " + g.name)
                    .setSingleChoiceItems(MODE_NAMES, cur, (d, w) -> {
                        d.dismiss();
                        if (w == MODE_CUSTOM) {
                            showCustomDialog(a, id, topo, done);
                        } else {
                            set(a, id, w, customMask(a, id, topo));
                            done.run();
                        }
                    }).setNegativeButton("Cancel", null).show();
        }).value(label(a, id)).chevron(a)
                .note("Optional core selection (Auto uses Android default scheduling). Non-Auto presets use detected CPU clusters.");
    }

    private static void showCustomDialog(MainActivity a, String id, Topology topo, Runnable done) {
        long cur = customMask(a, id, topo);
        String[] labels = new String[topo.cores.size()];
        boolean[] checked = new boolean[topo.cores.size()];
        for (int i = 0; i < topo.cores.size(); i++) {
            Core k = topo.cores.get(i);
            String f = k.maxKhz > 0 ? String.format(Locale.ROOT, "%.2f GHz", k.maxKhz / 1e6) : "unknown";
            labels[i] = "CPU " + k.id + " · " + f + (k.allowed ? "" : " (restricted)");
            checked[i] = k.allowed && ((cur >> k.id) & 1L) != 0L;
        }
        new AlertDialog.Builder(a).setTitle("Select CPU cores")
                .setMultiChoiceItems(labels, checked, (d, which, isChecked) -> {
                    if (!topo.cores.get(which).allowed) {
                        checked[which] = false;
                        ((AlertDialog) d).getListView().setItemChecked(which, false);
                    } else {
                        checked[which] = isChecked;
                    }
                })
                .setPositiveButton("Save", (d, w) -> {
                    long m = 0L;
                    for (int i = 0; i < topo.cores.size(); i++) {
                        if (checked[i] && topo.cores.get(i).allowed) m |= (1L << topo.cores.get(i).id);
                    }
                    if (m == 0L) m = topo.allowedMask; // Prevent empty CPU mask
                    set(a, id, MODE_CUSTOM, m);
                    done.run();
                })
                .setNegativeButton("Cancel", null)
                .show();
    }
}
