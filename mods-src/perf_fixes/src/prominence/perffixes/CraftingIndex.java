package prominence.perffixes;

import net.minecraft.class_1263;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_1856;
import net.minecraft.class_1860;
import net.minecraft.class_1863;
import net.minecraft.class_1867;
import net.minecraft.class_1869;
import net.minecraft.class_1937;
import net.minecraft.class_2960;
import net.minecraft.class_3956;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * Polymorph asks RecipeManager.getAllMatches for every change of a crafting grid (it needs all matches to offer a
 * choice between conflicting recipes). getAllMatches runs matches() on every crafting recipe of the pack - shapeless
 * ones through RecipeMatcher with fresh IntAVLTreeSets - which took 250-320 ms per call on the server thread
 * (2026-11-24 session: 16 long ticks, "Can't keep up" up to 7 s), so items put into a grid showed up seconds later.
 * <p>
 * This answers the same question from an index: plain ShapedRecipe/ShapelessRecipe objects are filed under every item
 * any of their ingredients accepts. A recipe that matches must accept every item in the grid, so the recipes filed
 * under the grid item with the shortest list are a complete superset. Every other recipe class (special recipes:
 * map cloning, fireworks, dyeing, repair, modded crafting types) and any recipe with an ingredient that lists no items
 * is always tested, as is everything when the grid is empty. Result order = vanilla's (output translation key).
 * The index is rebuilt when the recipe list changes (datapack reload). Intermediary: class_1863 RecipeManager
 * (method_30027 listAllOfType, method_17877 getAllMatches), class_3956.field_17545 CRAFTING, class_1860 Recipe
 * (method_8115 matches, method_8117 ingredients, method_8110 output), class_1856 Ingredient (method_8103 isEmpty,
 * method_8105 matching stacks), class_1263 Inventory (method_5439 size, method_5438 stack).
 */
public final class CraftingIndex {
    // listAllOfType returns a fresh list each call: the recipe set is recognised by its size and first/last recipe objects
    // (a datapack reload creates new recipe objects)
    private static int builtSize = -1;
    private static Object builtFirst, builtLast;
    private static Map<class_1792, List<class_1860<?>>> byItem = Collections.emptyMap();
    private static List<class_1860<?>> always = Collections.emptyList();
    private static Map<class_1860<?>, Integer> position = Collections.emptyMap();
    private static boolean logged;
    private static final boolean BCLIB = net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("bclib");

    private CraftingIndex() {
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static List allMatches(class_1863 manager, class_3956 type, class_1263 inv, class_1937 world) {
        if (type != class_3956.field_17545 || inv == null || world == null) {
            return manager.method_17877(type, inv, world);
        }
        try {
            List all = manager.method_30027(type);
            Set<class_1792> items = new LinkedHashSet<>();
            for (int i = 0; i < inv.method_5439(); i++) {
                class_1799 s = inv.method_5438(i);
                if (!s.method_7960()) {
                    items.add(s.method_7909());
                }
            }
            if (items.isEmpty()) {
                return manager.method_17877(type, inv, world);
            }
            Map<class_1792, List<class_1860<?>>> index;
            List<class_1860<?>> special;
            synchronized (CraftingIndex.class) {
                if (all.isEmpty()) {
                    return manager.method_17877(type, inv, world);
                }
                if (builtSize != all.size() || builtFirst != all.get(0) || builtLast != all.get(all.size() - 1)) {
                    build(all);
                }
                index = byItem;
                special = always;
            }
            List<class_1860<?>> best = null;
            for (class_1792 item : items) {
                List<class_1860<?>> l = index.getOrDefault(item, Collections.emptyList());
                if (best == null || l.size() < best.size()) {
                    best = l;
                }
            }
            List out = new ArrayList();
            for (class_1860 r : best) {
                if (r.method_8115(inv, world)) {
                    out.add(r);
                }
            }
            for (class_1860 r : special) {
                if (r.method_8115(inv, world)) {
                    out.add(r);
                }
            }
            if (out.size() > 1) {
                out.sort(Comparator.comparing((class_1860 r) -> r.method_8110(world.method_30349()).method_7922()));
            }
            return out;
        } catch (RuntimeException e) {
            return manager.method_17877(type, inv, world);
        }
    }

    /**
     * RecipeManager.getFirstMatch(CRAFTING) from the index (The Graveyard asks it on every crafting-grid change, on top of
     * vanilla; BCLib turns every call into a scan of all recipes for the lowest id). Same answer: with BCLib the matching
     * recipe BCLib would pick (non-minecraft namespaces first, then by id), without it the first one in the recipe map's
     * order. An empty grid only tests the special recipes (a shaped/shapeless recipe always needs an item).
     * Returns null when it cannot answer, and the caller does the normal lookup.
     */
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static Optional<?> firstMatch(class_1863 manager, class_1263 inv, class_1937 world) {
        if (inv == null || world == null) {
            return null;
        }
        try {
            List all = manager.method_30027(class_3956.field_17545);
            Set<class_1792> items = new LinkedHashSet<>();
            for (int i = 0; i < inv.method_5439(); i++) {
                class_1799 s = inv.method_5438(i);
                if (!s.method_7960()) {
                    items.add(s.method_7909());
                }
            }
            Map<class_1792, List<class_1860<?>>> index;
            List<class_1860<?>> special;
            Map<class_1860<?>, Integer> pos;
            synchronized (CraftingIndex.class) {
                if (all.isEmpty()) {
                    return Optional.empty();
                }
                if (builtSize != all.size() || builtFirst != all.get(0) || builtLast != all.get(all.size() - 1)) {
                    build(all);
                }
                index = byItem;
                special = always;
                pos = position;
            }
            List<class_1860<?>> best = items.isEmpty() ? Collections.emptyList() : null;
            for (class_1792 item : items) {
                List<class_1860<?>> l = index.getOrDefault(item, Collections.emptyList());
                if (best == null || l.size() < best.size()) {
                    best = l;
                }
            }
            class_1860 found = null;
            for (List<class_1860<?>> list : List.of(best, special)) {
                for (class_1860 r : list) {
                    if (found != null && compare(r, found, pos) >= 0) {
                        continue;
                    }
                    if (r.method_8115(inv, world)) {
                        found = r;
                    }
                }
            }
            return Optional.ofNullable(found);
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** BCLib's order (its RecipeManagerMixin.bcl_compare) when BCLib is installed, else the recipe map's order */
    private static int compare(class_1860<?> a, class_1860<?> b, Map<class_1860<?>, Integer> pos) {
        if (!BCLIB) {
            return Integer.compare(pos.getOrDefault(a, Integer.MAX_VALUE), pos.getOrDefault(b, Integer.MAX_VALUE));
        }
        class_2960 ia = a.method_8114(), ib = b.method_8114();
        String na = ia.method_12836(), nb = ib.method_12836();
        if (na.equals(nb)) {
            return ia.method_12832().compareTo(ib.method_12832());
        }
        boolean ma = na.equals("minecraft"), mb = nb.equals("minecraft");
        if (ma != mb) {
            return ma ? 1 : -1;
        }
        return na.compareTo(nb);
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void build(List all) {
        Map<class_1792, List<class_1860<?>>> map = new HashMap<>();
        List<class_1860<?>> special = new ArrayList<>();
        int indexed = 0;
        for (Object o : all) {
            class_1860<?> r = (class_1860<?>) o;
            Class<?> c = r.getClass();
            if (c != class_1869.class && c != class_1867.class) {
                special.add(r);
                continue;
            }
            Set<class_1792> accepted = Collections.newSetFromMap(new IdentityHashMap<>());
            boolean unknown = false;
            for (class_1856 ing : r.method_8117()) {
                if (ing == null || ing.method_8103()) {
                    continue;
                }
                class_1799[] stacks = ing.method_8105();
                if (stacks.length == 0) {
                    unknown = true;
                    break;
                }
                for (class_1799 s : stacks) {
                    accepted.add(s.method_7909());
                }
            }
            if (unknown || accepted.isEmpty()) {
                special.add(r);
                continue;
            }
            for (class_1792 it : accepted) {
                map.computeIfAbsent(it, k -> new ArrayList<>()).add(r);
            }
            indexed++;
        }
        Map<class_1860<?>, Integer> pos = new IdentityHashMap<>();
        for (int i = 0; i < all.size(); i++) {
            pos.put((class_1860<?>) all.get(i), i);
        }
        byItem = map;
        always = special;
        position = pos;
        builtSize = all.size();
        builtFirst = all.get(0);
        builtLast = all.get(all.size() - 1);
        if (!logged) {
            logged = true;
            System.out.println("[prominence_perf_fixes] crafting recipe index (Polymorph, getFirstMatch): " + indexed + " shaped/shapeless recipes indexed by "
                    + map.size() + " items, " + special.size() + " other recipes always checked");
        }
    }
}
