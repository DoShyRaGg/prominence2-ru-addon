package prominence.smooth;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;

/**
 * Collective's ConfigFunctions.isInIdList(list, id) (used by Serilum mods: Ore Harvester, Tree Harvester, ...) splits the
 * config list and compiles a regex with String.matches for every entry on every call. Ore Harvester calls it twice for
 * every block in the registry each time a client world loads (every respawn and dimension change): 2.5-4.5 s frozen frames
 * and gigabytes of garbage that pushed ZGC into allocation stalls. Same answer here, with each list parsed and compiled once.
 */
public final class IdListCache {
    private record Entry(boolean fullId, String literal, Pattern pattern) {
    }

    /** a parsed list and the answers it already gave (the same ~18k block ids are asked on every world load) */
    private record Compiled(Entry[] entries, Map<String, Boolean> answers) {
    }

    private static final Map<String, Compiled> LISTS = new ConcurrentHashMap<>();
    static volatile boolean used;

    private IdListCache() {
    }

    /** null = let the original method run */
    public static Boolean isInIdList(String list, String id) {
        if (!SmoothConfig.idListCache || list == null || id == null) {
            return null;
        }
        used = true;
        Compiled c = LISTS.get(list);
        if (c == null) {
            if (LISTS.size() > 512) {
                LISTS.clear();
            }
            c = new Compiled(parse(list), new ConcurrentHashMap<>());
            LISTS.put(list, c);
        }
        Boolean known = c.answers.get(id);
        if (known != null) {
            return known;
        }
        Boolean answer = match(c.entries, id);
        if (c.answers.size() < 200_000) {
            c.answers.put(id, answer);
        }
        return answer;
    }

    private static Boolean match(Entry[] entries, String id) {
        String name = id.substring(id.indexOf(':') + 1);
        for (Entry e : entries) {
            String target = e.fullId ? id : name;
            if (e.pattern == null ? target.equals(e.literal) : e.pattern.matcher(target).matches()) {
                return Boolean.TRUE;
            }
        }
        return Boolean.FALSE;
    }

    private static Entry[] parse(String list) {
        List<Entry> out = new ArrayList<>();
        for (String raw : list.split(",")) {
            String entry = raw.strip().toLowerCase(Locale.ROOT);
            if (entry.isEmpty()) {
                continue;
            }
            // the original: target.matches(Pattern.quote(entry).replace("*", "\\E.*\\Q")); without '*' that is plain equality
            Pattern p = entry.indexOf('*') < 0 ? null : Pattern.compile(Pattern.quote(entry).replace("*", "\\E.*\\Q"));
            out.add(new Entry(entry.contains(":"), entry, p));
        }
        return out.toArray(new Entry[0]);
    }
}
