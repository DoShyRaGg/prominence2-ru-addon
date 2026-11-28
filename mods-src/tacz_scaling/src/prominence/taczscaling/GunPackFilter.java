package prominence.taczscaling;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_2960;
import net.minecraft.class_3264;
import net.minecraft.class_7367;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.Charset;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * Gun pack cleaning at load time (was tacz_packs.py, which rewrote the zips; the addon installs the original packs
 * from CurseForge, so the same rules now apply to what TaCZ serves from its gun pack resources):
 * - namespace zeta_g of Helldivers (grenades and stims are LR Tactical items, not on Fabric) is hidden;
 * - Koei's "helldiver2" pack inside the Helldivers zip is hidden (2026-11-05: weaker quality), except
 *   the animations/sounds that zeta's guns borrow; helldiver2 entries are dropped from TaCZ attachment tags;
 * - lrtactical:* tabs are dropped from the Terminal workbench (zeta terminal_data.json);
 * - lang files with // comments, missing commas or Latin-1 text (Antiques, Helldivers, Gunpowder Revolution) are
 *   repaired, otherwise the game skips them and the guns show raw keys.
 * Off switch and lists: config/prominence_tacz_gunpacks.json. Hooks: mixin/GunPackOpenMixin, GunPackFindMixin.
 */
public final class GunPackFilter {
    private static boolean enabled = true;
    private static Set<String> dropNamespaces = Set.of("zeta_g");
    private static String hiddenPack = "helldiver2";
    private static List<String> hiddenPackKeep = List.of(
            "animations/laser_democracy", "animations/muzzle_brake_diligence", "animations/muzzle_brake_freedom",
            "animations/muzzle_brake_leviathan", "animations/muzzle_conpensator_civilization", "animations/muzzle_silencer_harmony",
            "animations/sg225_breaker", "tacz_sounds/laser_democracy", "tacz_sounds/muzzle_brake_diligence",
            "tacz_sounds/muzzle_brake_freedom", "tacz_sounds/muzzle_brake_leviathan", "tacz_sounds/muzzle_conpensator_civilization",
            "tacz_sounds/muzzle_silencer_harmony", "tacz_sounds/sg225_breaker");
    private static String dropTabsPrefix = "lrtactical:";
    private static boolean loaded;
    private static final Gson GSON = new GsonBuilder().disableHtmlEscaping().create();

    private GunPackFilter() {
    }

    private static synchronized void load() {
        if (loaded) return;
        loaded = true;
        Path f = FabricLoader.getInstance().getConfigDir().resolve("prominence_tacz_gunpacks.json");
        try {
            if (Files.exists(f)) {
                JsonObject o = JsonParser.parseString(Files.readString(f)).getAsJsonObject();
                if (o.has("enabled")) enabled = o.get("enabled").getAsBoolean();
                if (o.has("hide_namespaces")) dropNamespaces = Set.copyOf(strings(o.getAsJsonArray("hide_namespaces")));
                if (o.has("hide_pack")) hiddenPack = o.get("hide_pack").getAsString();
                if (o.has("hide_pack_keep")) hiddenPackKeep = strings(o.getAsJsonArray("hide_pack_keep"));
                if (o.has("drop_terminal_tabs")) dropTabsPrefix = o.get("drop_terminal_tabs").getAsString();
            } else {
                JsonObject o = new JsonObject();
                o.addProperty("_comment", "Prominence: cleaning of the TaCZ gun packs at load time (see GunPackFilter). hide_pack_keep: "
                        + "paths under assets/<hide_pack>/ that other packs still use.");
                o.addProperty("enabled", true);
                JsonArray a = new JsonArray();
                dropNamespaces.forEach(a::add);
                o.add("hide_namespaces", a);
                o.addProperty("hide_pack", hiddenPack);
                JsonArray k = new JsonArray();
                hiddenPackKeep.forEach(k::add);
                o.add("hide_pack_keep", k);
                o.addProperty("drop_terminal_tabs", dropTabsPrefix);
                Files.writeString(f, new GsonBuilder().setPrettyPrinting().create().toJson(o));
            }
        } catch (Exception e) {
            System.out.println("[prominence_tacz_scaling] " + f.getFileName() + " not readable, defaults used: " + e);
        }
    }

    private static List<String> strings(JsonArray a) {
        List<String> l = new ArrayList<>();
        for (JsonElement e : a) l.add(e.getAsString());
        return l;
    }

    /** a namespace hidden for this resource type (assets of the hidden pack stay: some of them are kept) */
    public static boolean hideNamespace(class_3264 type, String ns) {
        load();
        if (!enabled) return false;
        return dropNamespaces.contains(ns) || (ns.equals(hiddenPack) && type == class_3264.field_14190);
    }

    public static boolean hide(class_3264 type, class_2960 id) {
        load();
        if (!enabled) return false;
        String ns = id.method_12836();
        boolean h = dropNamespaces.contains(ns);
        if (!h && ns.equals(hiddenPack)) {
            h = true;
            if (type != class_3264.field_14190) {
                String p = id.method_12832();
                for (String k : hiddenPackKeep) if (p.startsWith(k)) h = false;
            }
        }
        if (h && !saidHide) {
            saidHide = true;
            System.out.println("[prominence_tacz_scaling] gun pack filter active: hiding " + dropNamespaces + " and " + hiddenPack
                    + " (first: " + id + ")");
        }
        return h;
    }

    private static boolean saidHide, saidRepair;

    private static void saidRepair(class_2960 id) {
        if (!saidRepair) {
            saidRepair = true;
            System.out.println("[prominence_tacz_scaling] gun pack filter: repairing lang/terminal/tag files (first: " + id + ")");
        }
    }

    private static final Pattern LANG = Pattern.compile("^lang/[a-z_]+\\.json$");
    private static final Pattern ATT_TAG = Pattern.compile("^tacz_tags/attachments/.+\\.json$");

    /** the supplier for id, repaired if needed; unchanged supplier otherwise */
    public static class_7367<InputStream> wrap(class_3264 type, class_2960 id, class_7367<InputStream> sup) {
        load();
        if (!enabled || sup == null) return sup;
        String p = id.method_12832();
        int kind;
        if (type == class_3264.field_14188 && LANG.matcher(p).matches()) kind = 1;
        else if (type == class_3264.field_14190 && p.endsWith("terminal_data.json")) kind = 2;
        else if (type == class_3264.field_14190 && ATT_TAG.matcher(p).matches()) kind = 3;
        else return sup;
        final int k = kind;
        saidRepair(id);
        return () -> {
            byte[] raw;
            try (InputStream in = sup.get()) {
                raw = in.readAllBytes();
            }
            try {
                String text = decode(raw);
                String out = switch (k) {
                    case 1 -> fixLang(text);
                    case 2 -> dropTabs(text);
                    default -> dropHiddenTagEntries(text);
                };
                return new ByteArrayInputStream(out.getBytes(StandardCharsets.UTF_8));
            } catch (Exception e) {
                return new ByteArrayInputStream(raw); // leave it to TaCZ / the game as before
            }
        };
    }

    private static String decode(byte[] raw) {
        try {
            String s = StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                    .decode(java.nio.ByteBuffer.wrap(raw)).toString();
            return s.startsWith("﻿") ? s.substring(1) : s;
        } catch (CharacterCodingException e) {
            return new String(raw, Charset.forName("windows-1252")); // Gunpowder Revolution's es_es.json
        }
    }

    /** // comments outside strings */
    static String stripComments(String t) {
        StringBuilder out = new StringBuilder(t.length());
        boolean s = false;
        for (int i = 0; i < t.length(); i++) {
            char c = t.charAt(i);
            if (s) {
                out.append(c);
                if (c == '\\' && i + 1 < t.length()) out.append(t.charAt(++i));
                else if (c == '"') s = false;
            } else if (c == '"') {
                s = true;
                out.append(c);
            } else if (c == '/' && i + 1 < t.length() && t.charAt(i + 1) == '/') {
                while (i < t.length() && t.charAt(i) != '\n') i++;
                out.append('\n');
            } else {
                out.append(c);
            }
        }
        return out.toString();
    }

    static String fixLang(String text) {
        String t = stripComments(text);
        JsonElement d;
        try {
            d = JsonParser.parseString(t); // lenient: comments are fine, missing commas are not
            if (!d.isJsonObject()) return text;
        } catch (Exception e) {
            t = t.replaceAll("\"[ \\t]*\\r?\\n(\\s*\")", "\",\n$1");
            t = t.replaceAll(",(\\s*})", "$1");
            d = JsonParser.parseString(t);
        }
        return GSON.toJson(d);
    }

    static String dropTabs(String text) {
        String prefix = Pattern.quote(dropTabsPrefix);
        return text.replaceAll(",\\s*\\{\\s*\"id\"\\s*:\\s*\"" + prefix + "[a-z_]+\"(?:[^{}]|\\{(?:[^{}]|\\{[^{}]*\\})*\\})*\\}", "");
    }

    static String dropHiddenTagEntries(String text) {
        JsonElement d = JsonParser.parseString(stripComments(text));
        if (!d.isJsonArray()) return text;
        JsonArray out = new JsonArray();
        for (JsonElement e : d.getAsJsonArray()) {
            if (!(e.isJsonPrimitive() && e.getAsString().startsWith(hiddenPack + ":"))) out.add(e);
        }
        return GSON.toJson(out);
    }
}
