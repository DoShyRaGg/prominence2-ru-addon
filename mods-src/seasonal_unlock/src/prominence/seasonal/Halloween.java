package prominence.seasonal;

import java.time.LocalDate;

/** Replacement for LocalDate.now() in sbprom's Halloween checks (see SeasonalPlugin): always October 31. */
public final class Halloween {
    private Halloween() {
    }

    public static LocalDate now() {
        return LocalDate.of(LocalDate.now().getYear(), 10, 31);
    }
}
