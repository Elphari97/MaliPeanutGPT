package dev.nxnative.android;

import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
import android.os.SystemClock;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * M8B-0A: Non-root battery discharge power monitor (~1 Hz sampling).
 *
 * <p>Validates OEM BatteryManager units/sign, distinguishes charging from discharging,
 * never fabricates missing telemetry (reports NaN / N/A when invalid or charging),
 * and integrates energy (Wh) using actual elapsedRealtimeNanos() deltas.
 */
public final class PowerMonitor {
    private static final long SAMPLE_INTERVAL_NS = 950_000_000L; // ~1 Hz
    private static final double MIN_PLAUSIBLE_W = 0.15;
    private static final double MAX_PLAUSIBLE_W = 45.0;

    private static final class Sample {
        long tNs;
        double watts;
    }

    private final Sample[] ring = new Sample[64];
    private int ringHead, ringCount;

    private long lastSampleNs;
    private long lastValidDischargeNs;
    private long sessionValidSamples;
    private double sessionWattsSum;
    private double energyWh;
    private double peakWatts = Double.NaN;
    private double lastWatts = Double.NaN;
    private double avg5s = Double.NaN;
    private double avg30s = Double.NaN;
    private double sessionAvg = Double.NaN;
    private double mjPerFrame = Double.NaN;

    private int lastCurrentUa = Integer.MIN_VALUE;
    private int lastCurrentAvgUa = Integer.MIN_VALUE;
    private int lastChargeCounterUah = Integer.MIN_VALUE;
    private int lastVoltageMv = -1;
    private float lastTempC = Float.NaN;
    private int lastLevel = -1;
    private boolean lastCharging;
    private boolean sensorValid;
    private String statusNote = "N/A";

    private BufferedWriter csv;
    private int csvPending;

    public static final class Snapshot {
        public final double instantW, avg5sW, avg30sW, sessionAvgW, peakW, energyWh, mjPerFrame;
        public final int currentUa, voltageMv, level;
        public final float tempC;
        public final boolean charging, valid;
        public final String note;

        Snapshot(double instantW, double avg5sW, double avg30sW, double sessionAvgW, double peakW,
                 double energyWh, double mjPerFrame, int currentUa, int voltageMv, int level,
                 float tempC, boolean charging, boolean valid, String note) {
            this.instantW = instantW;
            this.avg5sW = avg5sW;
            this.avg30sW = avg30sW;
            this.sessionAvgW = sessionAvgW;
            this.peakW = peakW;
            this.energyWh = energyWh;
            this.mjPerFrame = mjPerFrame;
            this.currentUa = currentUa;
            this.voltageMv = voltageMv;
            this.level = level;
            this.tempC = tempC;
            this.charging = charging;
            this.valid = valid;
            this.note = note;
        }
    }

    public synchronized void startCsv(Context c, String titleId) {
        closeCsv();
        try {
            File dir = new File(c.getExternalFilesDir(null), "logs");
            if (!dir.exists() && !dir.mkdirs()) return;
            String ts = new SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(new Date());
            File f = new File(dir, (titleId != null ? titleId : "session") + "-power-" + ts + ".csv");
            csv = new BufferedWriter(new FileWriter(f, false));
            csv.write("timestamp_ms,fps,frame_time_ms,gpu_busy_ms,cpu_replay_ms,current_ua,voltage_mv,power_w,battery_temp_c,thermal_status,res_scale,cpu_affinity,charging\n");
            csv.flush();
            csvPending = 0;
        } catch (IOException ignored) {
            csv = null;
        }
    }

    public synchronized void closeCsv() {
        if (csv != null) {
            try { csv.flush(); csv.close(); } catch (IOException ignored) {}
            csv = null;
        }
    }

    public synchronized Snapshot sampleIfDue(Context c, float fps, float frameMs, float gpuMs,
                                            float replayMs, int thermalStatus, float resScale,
                                            String cpuAffinity) {
        long nowNs = SystemClock.elapsedRealtimeNanos();
        if (lastSampleNs != 0 && (nowNs - lastSampleNs) < SAMPLE_INTERVAL_NS) {
            return snapshot();
        }
        lastSampleNs = nowNs;

        BatteryManager bm = c.getSystemService(BatteryManager.class);
        Intent b = c.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        if (b == null || bm == null) {
            sensorValid = false;
            lastWatts = Double.NaN;
            statusNote = "N/A";
            return snapshot();
        }

        int lvl = b.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
        int scale = b.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
        int tempRaw = b.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, Integer.MIN_VALUE);
        int voltRaw = b.getIntExtra(BatteryManager.EXTRA_VOLTAGE, -1);
        int st = b.getIntExtra(BatteryManager.EXTRA_STATUS, -1);
        int plugged = b.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0);

        lastLevel = (lvl >= 0 && scale > 0) ? (lvl * 100 / scale) : -1;
        lastTempC = tempRaw != Integer.MIN_VALUE ? (tempRaw / 10f) : Float.NaN;
        // Android EXTRA_VOLTAGE is in mV (typical 3000..4600 mV); guard against uV OEM quirks
        lastVoltageMv = (voltRaw > 100_000) ? (voltRaw / 1000) : voltRaw;
        lastCharging = (st == BatteryManager.BATTERY_STATUS_CHARGING
                || st == BatteryManager.BATTERY_STATUS_FULL || plugged != 0);

        int curNow = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_NOW);
        int curAvg = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_AVERAGE);
        lastChargeCounterUah = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CHARGE_COUNTER);
        lastCurrentUa = curNow;
        lastCurrentAvgUa = curAvg;

        if (lastCharging) {
            // Do not report charging/USB net current as device discharge power
            sensorValid = false;
            lastWatts = Double.NaN;
            mjPerFrame = Double.NaN;
            lastValidDischargeNs = 0;
            statusNote = "CHG";
        } else if (curNow == Integer.MIN_VALUE || curNow == 0 || lastVoltageMv <= 2500 || lastVoltageMv > 5500) {
            sensorValid = false;
            lastWatts = Double.NaN;
            mjPerFrame = Double.NaN;
            lastValidDischargeNs = 0;
            statusNote = "N/A";
        } else {
            double pW = Math.abs((double) curNow) * (double) lastVoltageMv / 1_000_000_000.0;
            if (pW < MIN_PLAUSIBLE_W || pW > MAX_PLAUSIBLE_W) {
                sensorValid = false;
                lastWatts = Double.NaN;
                mjPerFrame = Double.NaN;
                lastValidDischargeNs = 0;
                statusNote = "N/A";
            } else {
                sensorValid = true;
                statusNote = "OK";
                lastWatts = pW;
                if (lastValidDischargeNs != 0 && nowNs > lastValidDischargeNs) {
                    double dtHours = (nowNs - lastValidDischargeNs) / 3_600_000_000_000.0;
                    energyWh += pW * dtHours;
                }
                lastValidDischargeNs = nowNs;

                sessionWattsSum += pW;
                sessionValidSamples++;
                sessionAvg = sessionWattsSum / sessionValidSamples;
                if (Double.isNaN(peakWatts) || pW > peakWatts) peakWatts = pW;
                mjPerFrame = (fps > 1.0f) ? (pW * 1000.0 / fps) : Double.NaN;

                Sample s = ring[ringHead];
                if (s == null) s = ring[ringHead] = new Sample();
                s.tNs = nowNs;
                s.watts = pW;
                ringHead = (ringHead + 1) % ring.length;
                if (ringCount < ring.length) ringCount++;

                avg5s = windowAvg(nowNs, 5_000_000_000L);
                avg30s = windowAvg(nowNs, 30_000_000_000L);
            }
        }

        if (csv != null) {
            try {
                csv.write(String.format(Locale.ROOT,
                        "%d,%.2f,%.2f,%.2f,%.2f,%d,%d,%s,%s,%d,%.2f,%s,%d\n",
                        System.currentTimeMillis(),
                        Float.isNaN(fps) ? 0f : fps,
                        Float.isNaN(frameMs) ? 0f : frameMs,
                        gpuMs >= 0 ? gpuMs : -1f,
                        replayMs >= 0 ? replayMs : -1f,
                        lastCurrentUa,
                        lastVoltageMv,
                        sensorValid ? String.format(Locale.ROOT, "%.3f", lastWatts) : "",
                        Float.isNaN(lastTempC) ? "" : String.format(Locale.ROOT, "%.1f", lastTempC),
                        thermalStatus,
                        resScale,
                        cpuAffinity != null ? cpuAffinity : "auto",
                        lastCharging ? 1 : 0));
                if (++csvPending >= 5) { csv.flush(); csvPending = 0; }
            } catch (IOException ignored) {}
        }
        return snapshot();
    }

    private double windowAvg(long nowNs, long windowNs) {
        double sum = 0;
        int n = 0;
        for (int i = 0; i < ringCount; i++) {
            int idx = (ringHead - 1 - i + ring.length) % ring.length;
            Sample s = ring[idx];
            if (s == null || (nowNs - s.tNs) > windowNs) break;
            sum += s.watts;
            n++;
        }
        return n > 0 ? (sum / n) : Double.NaN;
    }

    public synchronized Snapshot snapshot() {
        return new Snapshot(lastWatts, avg5s, avg30s, sessionAvg, peakWatts, energyWh, mjPerFrame,
                lastCurrentUa, lastVoltageMv, lastLevel, lastTempC, lastCharging, sensorValid, statusNote);
    }
}
