package prominence.smooth;

import com.sun.jna.Library;
import com.sun.jna.Native;
import com.sun.jna.Structure;
import com.sun.jna.platform.win32.Advapi32;
import com.sun.jna.platform.win32.BaseTSD;
import com.sun.jna.platform.win32.Kernel32;
import com.sun.jna.platform.win32.WinDef;
import com.sun.jna.platform.win32.WinNT;
import net.minecraft.class_310;

import java.lang.management.ManagementFactory;

/**
 * The game's RAM while it waits. On 2026-11-26 the game sat paused for 45 min with ~3 GB of the machine's 32 GB free;
 * back in the world it ran at ~10 FPS for 1.5 minutes, every frame slow wherever it was (CPU 100%, 2-3 client ticks per
 * frame, 2 MB ZGC page allocations taking 20-30 ms). That is Windows having trimmed the idle game's memory (compressed
 * or written to the page file) and every touched page coming back one fault at a time.
 * <p>
 * Fix: a hard working-set floor (SetProcessWorkingSetSizeEx with QUOTA_LIMITS_HARDWS_MIN_ENABLE): Windows does not
 * trim the game below it. Default floor = heap max + 2 GB (the whole game), at most RAM - 10 GB; if Windows refuses,
 * 2 GB less until it accepts. Needs SeIncreaseWorkingSetPrivilege, which every user account holds (enabled here).
 * config prominence_smooth.json workingSetFloorMb: -1 automatic, 0 off, else MB.
 * The memory line of the freeze log gets the working set and the page faults, and idle stretches are logged.
 */
final class WorkingSet {
    private static final int HARDWS_MIN_ENABLE = 0x1, HARDWS_MAX_DISABLE = 0x8;
    private static int state; // 0 not tried, 1 works, -1 unavailable
    private static long floorMb;
    private static long lastFaults = -1;

    private WorkingSet() {
    }

    public interface K32 extends Library {
        boolean SetProcessWorkingSetSizeEx(WinNT.HANDLE process, BaseTSD.SIZE_T min, BaseTSD.SIZE_T max, int flags);

        boolean K32GetProcessMemoryInfo(WinNT.HANDLE process, Counters counters, int cb);
    }

    /** PROCESS_MEMORY_COUNTERS (64-bit: SIZE_T = 8 bytes) */
    @Structure.FieldOrder({"cb", "PageFaultCount", "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
            "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage"})
    public static class Counters extends Structure {
        public int cb, PageFaultCount;
        public long PeakWorkingSetSize, WorkingSetSize, QuotaPeakPagedPoolUsage, QuotaPagedPoolUsage, QuotaPeakNonPagedPoolUsage,
                QuotaNonPagedPoolUsage, PagefileUsage, PeakPagefileUsage;
    }

    private static K32 k32;

    private static K32 k32() {
        if (k32 == null) {
            k32 = Native.load("kernel32", K32.class);
        }
        return k32;
    }

    /** once, from the watchdog thread when the main menu is up; returns a line for the freeze log or null */
    static synchronized String apply() {
        if (state != 0) {
            return null;
        }
        state = -1;
        if (!System.getProperty("os.name", "").startsWith("Windows") || SmoothConfig.workingSetFloorMb == 0) {
            return null;
        }
        try {
            long ram = totalRamMb();
            long heap = Runtime.getRuntime().maxMemory() >> 20;
            long want = SmoothConfig.workingSetFloorMb > 0 ? SmoothConfig.workingSetFloorMb : Math.min(heap + 2048, ram - 10240);
            if (want < 2048) {
                return "working set floor: not set (RAM " + ram + " MB too small)";
            }
            String priv = enablePrivilege();
            K32 k = k32();
            WinNT.HANDLE self = Kernel32.INSTANCE.GetCurrentProcess();
            int err = 0;
            for (long mb = want; mb >= 2048; mb -= 2048) {
                if (k.SetProcessWorkingSetSizeEx(self, new BaseTSD.SIZE_T(mb << 20), new BaseTSD.SIZE_T(Math.max(ram, mb + 1024) << 20),
                        HARDWS_MIN_ENABLE | HARDWS_MAX_DISABLE)) {
                    floorMb = mb;
                    state = 1;
                    return "working set floor: Windows keeps at least " + mb + " MB of the game in RAM (asked " + want + " MB, RAM "
                            + ram + " MB" + priv + ")";
                }
                err = Native.getLastError();
            }
            return "working set floor: refused, error " + err + priv;
        } catch (Throwable t) {
            return "working set floor: unavailable (" + t + ")";
        }
    }

    private static String enablePrivilege() {
        WinNT.HANDLEByReference token = new WinNT.HANDLEByReference();
        if (!Advapi32.INSTANCE.OpenProcessToken(Kernel32.INSTANCE.GetCurrentProcess(), WinNT.TOKEN_ADJUST_PRIVILEGES | WinNT.TOKEN_QUERY, token)) {
            return ", token not opened";
        }
        try {
            WinNT.LUID luid = new WinNT.LUID();
            if (!Advapi32.INSTANCE.LookupPrivilegeValue(null, "SeIncreaseWorkingSetPrivilege", luid)) {
                return ", privilege unknown";
            }
            WinNT.TOKEN_PRIVILEGES tp = new WinNT.TOKEN_PRIVILEGES(1);
            tp.Privileges[0] = new WinNT.LUID_AND_ATTRIBUTES(luid, new WinDef.DWORD(WinNT.SE_PRIVILEGE_ENABLED));
            boolean ok = Advapi32.INSTANCE.AdjustTokenPrivileges(token.getValue(), false, tp, 0, null, null);
            int err = Native.getLastError();
            return ok && err == 0 ? "" : ", privilege not enabled (" + err + ")";
        } finally {
            Kernel32.INSTANCE.CloseHandle(token.getValue());
        }
    }

    private static long totalRamMb() {
        if (ManagementFactory.getOperatingSystemMXBean() instanceof com.sun.management.OperatingSystemMXBean os) {
            return os.getTotalMemorySize() >> 20;
        }
        return 0;
    }

    /** " | game RAM 17012 MB (floor 18432 MB), page faults +123456" for the memory line; "" if unknown */
    static synchronized String describe() {
        if (!System.getProperty("os.name", "").startsWith("Windows")) {
            return "";
        }
        try {
            Counters c = new Counters();
            c.cb = c.size();
            if (!k32().K32GetProcessMemoryInfo(Kernel32.INSTANCE.GetCurrentProcess(), c, c.size())) {
                return "";
            }
            long faults = c.PageFaultCount & 0xFFFFFFFFL;
            String s = " | game RAM " + (c.WorkingSetSize >> 20) + " MB" + (floorMb > 0 ? " (floor " + floorMb + " MB)" : "")
                    + ", page faults " + (lastFaults < 0 ? faults : "+" + (faults - lastFaults));
            lastFaults = faults;
            return s;
        } catch (Throwable t) {
            return "";
        }
    }

    /** paused or the window in the background: the stretches Windows trims an idle game in */
    static boolean idle() {
        class_310 mc = class_310.method_1551();
        return mc != null && (mc.method_1493() || !mc.method_1569());
    }
}
