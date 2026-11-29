package prominence.taczscaling;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.resource.index.CommonGunIndex;
import net.minecraft.class_1799;
import net.minecraft.class_2960;

import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/** TACZ gun id -> skill-tree class (the gun pack's "type": pistol, smg, shotgun, rifle, sniper, mg, rpg) */
public final class GunClasses {
    private static final Map<class_2960, String> CACHE = new ConcurrentHashMap<>();

    private GunClasses() {
    }

    /**
     * Forget the cached classes. A gun pack can change between worlds, servers and /reload (a gun's "type" with it),
     * so GunsInit clears this on a data pack reload and on server start, GunsClientInit on joining a server.
     */
    public static void clear() {
        CACHE.clear();
    }

    public static String of(class_2960 gunId) {
        if (gunId == null) {
            return GunAttrs.ALL_GUNS;
        }
        String cached = CACHE.get(gunId);
        if (cached != null) {
            return cached;
        }
        Optional<CommonGunIndex> index = TimelessAPI.getCommonGunIndex(gunId);
        if (index.isEmpty()) {
            return GunAttrs.ALL_GUNS; // gun packs not loaded yet: don't cache
        }
        String type = index.get().getType();
        String cls = GunAttrs.ALL_GUNS;
        if (type != null) {
            String t = type.toLowerCase(Locale.ROOT);
            if (t.equals("dmr")) {
                t = "sniper"; // TaCZ 1.0.1 added the DMR type: marksman rifles level and use the sniper tree
            }
            for (String c : GunAttrs.CLASSES) {
                if (c.equals(t)) {
                    cls = c;
                }
            }
        }
        CACHE.put(gunId, cls);
        return cls;
    }

    /** class of the gun in this stack, or null when it is not a TACZ gun */
    public static String ofStack(class_1799 stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun == null ? null : of(gun.getGunId(stack));
    }
}
