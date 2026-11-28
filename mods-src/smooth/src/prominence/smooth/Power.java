package prominence.smooth;

import com.sun.jna.Library;
import com.sun.jna.Native;
import com.sun.jna.Structure;
import com.sun.jna.platform.win32.Guid;

/**
 * Laptop power state for the freeze log: on battery Windows parks cores, lowers clocks and the GPU is capped, so the same
 * session looks worse; logs from AC and battery must not be compared blindly. Kernel32.GetSystemPowerStatus and the
 * power-mode slider (powrprof PowerGetEffectiveOverlayScheme, Windows 10 1709+) through the game's own JNA.
 */
final class Power {
    private static int state; // 0 not tried, 1 works, -1 unavailable
    private static String last;

    private Power() {
    }

    public interface Kernel32 extends Library {
        boolean GetSystemPowerStatus(Status status);
    }

    public interface PowrProf extends Library {
        int PowerGetEffectiveOverlayScheme(Guid.GUID scheme);
    }

    @Structure.FieldOrder({"ACLineStatus", "BatteryFlag", "BatteryLifePercent", "SystemStatusFlag", "BatteryLifeTime", "BatteryFullLifeTime"})
    public static class Status extends Structure {
        public byte ACLineStatus, BatteryFlag, BatteryLifePercent, SystemStatusFlag;
        public int BatteryLifeTime, BatteryFullLifeTime;
    }

    private static Kernel32 k32;
    private static PowrProf powr;

    /** e.g. "power: battery 64%, battery saver on, mode best power efficiency"; "" if unknown */
    static synchronized String describe() {
        if (state < 0) {
            return "";
        }
        try {
            if (state == 0) {
                state = -1;
                if (!System.getProperty("os.name", "").startsWith("Windows")) {
                    return "";
                }
                k32 = Native.load("kernel32", Kernel32.class);
                try {
                    powr = Native.load("powrprof", PowrProf.class);
                } catch (Throwable ignored) {
                }
                state = 1;
            }
            Status s = new Status();
            if (!k32.GetSystemPowerStatus(s)) {
                return "";
            }
            StringBuilder sb = new StringBuilder("power: ");
            sb.append(s.ACLineStatus == 1 ? "AC" : s.ACLineStatus == 0 ? "battery" : "unknown source");
            int pct = s.BatteryLifePercent & 0xFF;
            if (pct <= 100) {
                sb.append(' ').append(pct).append('%');
            }
            if ((s.SystemStatusFlag & 1) != 0) {
                sb.append(", battery saver on");
            }
            String mode = mode();
            if (mode != null) {
                sb.append(", mode ").append(mode);
            }
            return sb.toString();
        } catch (Throwable t) {
            state = -1;
            return "";
        }
    }

    private static String mode() {
        if (powr == null) {
            return null;
        }
        try {
            Guid.GUID g = new Guid.GUID();
            if (powr.PowerGetEffectiveOverlayScheme(g) != 0) {
                return null;
            }
            String id = g.toGuidString().toLowerCase().replace("{", "").replace("}", "");
            switch (id) {
                case "961cc777-2547-4f9d-8174-7d86181b8a7a":
                    return "best power efficiency";
                case "00000000-0000-0000-0000-000000000000":
                    return "balanced";
                case "3af9b8d9-7c97-431d-ad78-34a8bfea439f":
                    return "better performance";
                case "ded574b5-45a0-4f42-8737-46345c09c238":
                    return "best performance";
                default:
                    return id;
            }
        } catch (Throwable t) {
            powr = null;
            return null;
        }
    }

    /** a note when the power source or mode changed since the last check (watchdog thread, every 5 s) */
    static String changed() {
        String now = describe();
        if (now.isEmpty() || key(now).equals(last)) {
            return null;
        }
        boolean first = last == null;
        last = key(now);
        return first ? null : now.replaceFirst("^power: ", "power changed: ");
    }

    /** the power line without the battery percentage, so a slowly draining battery does not count as a change */
    static String key(String s) {
        return s.replaceAll(" \\d+%", "");
    }
}
