package prominence.perffixes;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

/** The mod's logger: lines show up in latest.log as [prominence_perf_fixes] with time, thread and level. */
public final class PerfLog {
    public static final Logger LOG = LogManager.getLogger("prominence_perf_fixes");

    private PerfLog() {
    }
}
