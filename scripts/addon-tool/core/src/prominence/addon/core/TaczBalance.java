package prominence.addon.core;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipOutputStream;

/**
 * TaCZ gun smith recipe balance, numbers only (pack/prominence-addon/tacz_balance.json): every recipe is read from the
 * player's own TaCZ / Elite X jar or gun pack zip in tacz/, its material counts are set, our extra materials added,
 * dropped ones removed, the result count set, and the result goes into
 * config/paxi/datapacks/Prominence_tacz_balance_local.zip. Recipes of a gun pack the player does not have are skipped.
 */
final class TaczBalance {
    static final String LOCAL_ZIP = "config/paxi/datapacks/Prominence_tacz_balance_local.zip";
    private final Ctx c;

    TaczBalance(Ctx c) {
        this.c = c;
    }

    @SuppressWarnings("unchecked")
    void run(Map<String, Object> data) throws IOException {
        Path out = c.mc.resolve(LOCAL_ZIP);
        Map<String, Object> sources = (Map<String, Object>) data.get("sources");
        List<Object> recipes = (List<Object>) data.get("recipes");
        // inputs: the jars and gun packs + this data
        List<Path> packs = new ArrayList<>();
        Path tacz = c.mc.resolve("tacz");
        if (Files.isDirectory(tacz)) {
            try (DirectoryStream<Path> ds = Files.newDirectoryStream(tacz, "*.zip")) {
                for (Path p : ds) packs.add(p);
            }
        }
        packs.sort(null);
        Map<String, Path> jars = new LinkedHashMap<>();
        for (Map.Entry<String, Object> e : sources.entrySet()) {
            Path j = jar(((Map<String, Object>) e.getValue()).get("modid").toString());
            if (j != null) jars.put(e.getKey(), j);
        }
        StringBuilder sig = new StringBuilder(Ctx.sha1(Json.write(data).getBytes(StandardCharsets.UTF_8)));
        for (Path p : jars.values()) sig.append('|').append(p.getFileName()).append(':').append(Files.size(p));
        for (Path p : packs) sig.append('|').append(p.getFileName()).append(':').append(Files.size(p));
        String inputs = Ctx.sha1(sig.toString().getBytes(StandardCharsets.UTF_8));
        if (inputs.equals(c.state.get("taczBalanceInputs")) && Files.exists(out)) {
            c.log("TaCZ recipe balance: up to date");
            return;
        }
        List<ZipFile> open = new ArrayList<>();
        Map<String, ZipFile> bySource = new LinkedHashMap<>();
        try {
            for (Map.Entry<String, Path> e : jars.entrySet()) {
                ZipFile z = new ZipFile(e.getValue().toFile());
                open.add(z);
                bySource.put(e.getKey(), z);
            }
            List<ZipFile> gunpacks = new ArrayList<>();
            for (Path p : packs) {
                try {
                    ZipFile z = new ZipFile(p.toFile());
                    open.add(z);
                    gunpacks.add(z);
                } catch (IOException ignored) {
                }
            }
            int done = 0, missing = 0;
            Files.createDirectories(out.getParent());
            Path tmp = out.resolveSibling(out.getFileName() + ".tmp");
            try (ZipOutputStream zo = new ZipOutputStream(Files.newOutputStream(tmp))) {
                zo.putNextEntry(new ZipEntry("pack.mcmeta"));
                zo.write(("{\"pack\":{\"pack_format\":15,\"description\":" + Json.quote(
                        "Prominence II — баланс рецептов TaCZ (создано у вас установщиком аддона из ваших файлов)") + "}}\n").getBytes(StandardCharsets.UTF_8));
                zo.closeEntry();
                for (Object o : recipes) {
                    Map<String, Object> r = (Map<String, Object>) o;
                    String path = r.get("path").toString(), src = r.get("source").toString();
                    byte[] raw = null;
                    ZipFile z = bySource.get(src);
                    if (z != null) {
                        String pre = ((Map<String, Object>) sources.get(src)).get("prefix").toString();
                        ZipEntry e = z.getEntry(pre + path);
                        if (e != null) raw = z.getInputStream(e).readAllBytes();
                    } else if (!sources.containsKey(src)) { // a gun pack: whichever zip in tacz/ has this recipe
                        for (ZipFile g : gunpacks) {
                            ZipEntry e = g.getEntry(path);
                            if (e != null) {
                                raw = g.getInputStream(e).readAllBytes();
                                break;
                            }
                        }
                    }
                    if (raw == null) {
                        missing++;
                        continue;
                    }
                    Map<String, Object> recipe = (Map<String, Object>) Json.parse(new String(raw, StandardCharsets.UTF_8));
                    apply(recipe, r);
                    zo.putNextEntry(new ZipEntry(path));
                    zo.write(Json.write(recipe).getBytes(StandardCharsets.UTF_8));
                    zo.closeEntry();
                    done++;
                }
            }
            Files.move(tmp, out, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            c.state.put("taczBalanceInputs", inputs);
            c.log("TaCZ recipe balance: " + done + " recipes into " + c.rel(out)
                    + (missing > 0 ? "; " + missing + " skipped (gun pack not installed, e.g. the manual download)" : ""));
        } finally {
            for (ZipFile z : open) {
                try {
                    z.close();
                } catch (IOException ignored) {
                }
            }
        }
    }

    @SuppressWarnings("unchecked")
    private static void apply(Map<String, Object> recipe, Map<String, Object> r) {
        List<Object> mats = (List<Object>) recipe.computeIfAbsent("materials", k -> new ArrayList<>());
        Map<String, Object> counts = new LinkedHashMap<>();
        for (Object o : (List<Object>) r.getOrDefault("counts", List.of())) {
            List<Object> pair = (List<Object>) o;
            counts.put(canon(pair.get(0)), pair.get(1));
        }
        List<String> drop = new ArrayList<>();
        for (Object o : (List<Object>) r.getOrDefault("drop", List.of())) drop.add(canon(o));
        List<Object> kept = new ArrayList<>();
        for (Object m : mats) {
            Map<String, Object> mm = (Map<String, Object>) m;
            String k = canon(mm.get("item"));
            if (drop.contains(k)) continue;
            if (counts.containsKey(k)) mm.put("count", counts.get(k));
            kept.add(mm);
        }
        kept.addAll((List<Object>) r.getOrDefault("add", List.of()));
        recipe.put("materials", kept);
        if (r.containsKey("result_count") && recipe.get("result") instanceof Map<?, ?> res) {
            Object n = r.get("result_count");
            if (n == null) ((Map<String, Object>) res).remove("count");
            else ((Map<String, Object>) res).put("count", n);
        }
    }

    /** JSON with sorted keys, numbers as written: the same item/tag object written two ways compares equal */
    @SuppressWarnings("unchecked")
    static String canon(Object o) {
        if (o instanceof Map<?, ?> m) {
            StringBuilder b = new StringBuilder("{");
            for (Map.Entry<String, Object> e : new TreeMap<>((Map<String, Object>) m).entrySet()) {
                if (b.length() > 1) b.append(',');
                b.append(Json.quote(e.getKey())).append(':').append(canon(e.getValue()));
            }
            return b.append('}').toString();
        }
        if (o instanceof List<?> l) {
            StringBuilder b = new StringBuilder("[");
            for (Object x : l) {
                if (b.length() > 1) b.append(',');
                b.append(canon(x));
            }
            return b.append(']').toString();
        }
        return o instanceof String s ? Json.quote(s) : String.valueOf(o);
    }

    private Path jar(String modid) throws IOException {
        try (DirectoryStream<Path> ds = Files.newDirectoryStream(c.mc.resolve("mods"), "*.jar")) {
            for (Path j : ds) {
                try (ZipFile z = new ZipFile(j.toFile())) {
                    if (modid.equals(Ctx.modId(z))) return j;
                } catch (IOException ignored) {
                }
            }
        }
        return null;
    }
}
