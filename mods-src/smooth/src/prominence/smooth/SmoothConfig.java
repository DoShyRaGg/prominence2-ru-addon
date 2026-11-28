package prominence.smooth;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;

import java.nio.file.Files;
import java.nio.file.Path;

/** config/prominence_smooth.json; every feature can be switched off on its own. Read once at startup. */
public final class SmoothConfig {
    /** write logs/prominence_freezes.log: what the render/server thread was doing during every long frame or tick */
    public static boolean freezeRecorder = true;
    /** a frame longer than this (ms) is recorded */
    public static int frameThresholdMs = 70;
    /** a server tick longer than this (ms) is recorded */
    public static int serverTickThresholdMs = 250;
    /** also listen to JFR for allocation stalls, GC pauses, lock contention and VM operations */
    public static boolean jfr = true;
    /** raise Render/Server thread priority (and lower the hourly backup thread one step) */
    public static boolean threadPriorities = true;
    /** Serene Seasons: re-mesh loaded chunks in the background on a sub-season change instead of reloading the renderer */
    public static boolean seasonChangeWithoutReload = true;
    /** the full world save on pause runs at most this often (seconds); a skipped save still runs if the game stays paused. 0 = vanilla */
    public static int pauseSaveMinIntervalSec = 60;
    /** Sodium: only the player's own block changes block the frame; other nearby block updates are meshed in the background */
    public static boolean ambientRebuildsNonBlocking = true;
    /** no full save when the "pause" is only the loading screen of a respawn or dimension change */
    public static boolean noSaveOnLoadingScreens = true;
    /** Collective isInIdList (Ore Harvester etc.): compile each config id list once instead of a regex per block per entry */
    public static boolean idListCache = true;
    /** Block Swap retro-gen: skip chunks whose palettes contain nothing to swap */
    public static boolean blockswapPaletteCheck = true;
    /** FTB Chunks: no minimap texture rebuild while its minimap is switched off */
    public static boolean ftbSkipHiddenMinimap = true;
    /** world saved data (data/*.dat) is compressed and written by a background thread instead of the Server thread */
    public static boolean asyncSavedData = true;
    /** Serene Seasons: in a dimension without seasons the grass/foliage colour resolver returns the original colour at once */
    public static boolean seasonColorFastPath = true;
    public static boolean seasonColorMemo = true;
    /** load the classes the last sessions needed after the main menu in the background while the menu is open */
    public static boolean classWarmup = true;
    /** Particle Rain: one biome lookup per block position per tick instead of one per particle type */
    public static boolean particleRainBiomeCache = true;
    /** Iris: the block -> shader id table is built once per loaded shader pack instead of on every dimension change */
    public static boolean irisBlockIdCache = true;
    /** while the world renders into a smaller main framebuffer (an upscaler such as GGTU), a viewport request of the full
     *  window size is clamped to the bound target and its caller is logged once */
    public static boolean viewportGuard = true;
    /** Xaero block colours: average the block atlas sprite instead of decoding the PNG again (XaeroColours) */
    public static boolean xaeroAtlasColours = true;
    /** v1.0 behaviour: also lower world-gen, LOD, indexing and common pool threads (can stretch JVM-wide pauses) */
    public static boolean lowerBackgroundThreads = false;
    /** after a frame over 100 ms, only the first of the client ticks that frame runs spawns ambient block particles */
    public static boolean catchUpParticles = true;
    /** JFR execution samples of the Render/Server thread for every long frame/tick (exact location, not safepoint-biased) */
    public static boolean jfrSamples = true;
    /** NVIDIA: free VRAM and driver evictions in the freeze log */
    public static boolean gpuMemory = true;
    /** Particle Rain: remember rain/snow/none per block position for 30 s (Serene Seasons makes each answer expensive) */
    public static boolean particleRainPrecipCache = true;
    /** Serene Seasons: remember World.hasRain per block position for 1 s on the client (leaf drips, ambient effects) */
    public static boolean rainAtCache = true;
    /** Distant Horizons: comma-separated dimensions with no background chunk generation (empty = DH decides everywhere) */
    public static String dhNoWorldGenDimensions = "minecraft:the_nether";
    /** MB of the game Windows may not trim while it is paused or in the background: -1 automatic (heap + 2 GB), 0 off */
    public static int workingSetFloorMb = -1;

    static {
        load();
    }

    private SmoothConfig() {
    }

    private static void load() {
        Path path = FabricLoader.getInstance().getConfigDir().resolve("prominence_smooth.json");
        try {
            if (Files.exists(path)) {
                JsonObject o = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
                freezeRecorder = bool(o, "freezeRecorder", freezeRecorder);
                frameThresholdMs = Math.max(20, num(o, "frameThresholdMs", frameThresholdMs));
                serverTickThresholdMs = Math.max(60, num(o, "serverTickThresholdMs", serverTickThresholdMs));
                jfr = bool(o, "jfr", jfr);
                threadPriorities = bool(o, "threadPriorities", threadPriorities);
                seasonChangeWithoutReload = bool(o, "seasonChangeWithoutReload", seasonChangeWithoutReload);
                pauseSaveMinIntervalSec = Math.max(0, num(o, "pauseSaveMinIntervalSec", pauseSaveMinIntervalSec));
                ambientRebuildsNonBlocking = bool(o, "ambientRebuildsNonBlocking", ambientRebuildsNonBlocking);
                noSaveOnLoadingScreens = bool(o, "noSaveOnLoadingScreens", noSaveOnLoadingScreens);
                idListCache = bool(o, "idListCache", idListCache);
                blockswapPaletteCheck = bool(o, "blockswapPaletteCheck", blockswapPaletteCheck);
                ftbSkipHiddenMinimap = bool(o, "ftbSkipHiddenMinimap", ftbSkipHiddenMinimap);
                asyncSavedData = bool(o, "asyncSavedData", asyncSavedData);
                seasonColorFastPath = bool(o, "seasonColorFastPath", seasonColorFastPath);
                seasonColorMemo = bool(o, "seasonColorMemo", seasonColorMemo);
                classWarmup = bool(o, "classWarmup", classWarmup);
                particleRainBiomeCache = bool(o, "particleRainBiomeCache", particleRainBiomeCache);
                irisBlockIdCache = bool(o, "irisBlockIdCache", irisBlockIdCache);
                viewportGuard = bool(o, "viewportGuard", viewportGuard);
                xaeroAtlasColours = bool(o, "xaeroAtlasColours", xaeroAtlasColours);
                lowerBackgroundThreads = bool(o, "lowerBackgroundThreads", lowerBackgroundThreads);
                catchUpParticles = bool(o, "catchUpParticles", catchUpParticles);
                jfrSamples = bool(o, "jfrSamples", jfrSamples);
                gpuMemory = bool(o, "gpuMemory", gpuMemory);
                particleRainPrecipCache = bool(o, "particleRainPrecipCache", particleRainPrecipCache);
                rainAtCache = bool(o, "rainAtCache", rainAtCache);
                workingSetFloorMb = num(o, "workingSetFloorMb", workingSetFloorMb);
                dhNoWorldGenDimensions = o.has("dhNoWorldGenDimensions") ? o.get("dhNoWorldGenDimensions").getAsString() : dhNoWorldGenDimensions;
            }
            JsonObject o = new JsonObject();
            o.addProperty("_comment", "Prominence Smooth. freezeRecorder writes logs/prominence_freezes.log (what the game was doing during every "
                    + "frame longer than frameThresholdMs and every server tick longer than serverTickThresholdMs). The other switches are fixes; "
                    + "set one to false to turn that fix off. pauseSaveMinIntervalSec = 0 restores a full save on every pause.");
            o.addProperty("freezeRecorder", freezeRecorder);
            o.addProperty("frameThresholdMs", frameThresholdMs);
            o.addProperty("serverTickThresholdMs", serverTickThresholdMs);
            o.addProperty("jfr", jfr);
            o.addProperty("threadPriorities", threadPriorities);
            o.addProperty("seasonChangeWithoutReload", seasonChangeWithoutReload);
            o.addProperty("pauseSaveMinIntervalSec", pauseSaveMinIntervalSec);
            o.addProperty("ambientRebuildsNonBlocking", ambientRebuildsNonBlocking);
            o.addProperty("noSaveOnLoadingScreens", noSaveOnLoadingScreens);
            o.addProperty("idListCache", idListCache);
            o.addProperty("blockswapPaletteCheck", blockswapPaletteCheck);
            o.addProperty("ftbSkipHiddenMinimap", ftbSkipHiddenMinimap);
            o.addProperty("asyncSavedData", asyncSavedData);
            o.addProperty("seasonColorFastPath", seasonColorFastPath);
            o.addProperty("seasonColorMemo", seasonColorMemo);
            o.addProperty("classWarmup", classWarmup);
            o.addProperty("particleRainBiomeCache", particleRainBiomeCache);
            o.addProperty("irisBlockIdCache", irisBlockIdCache);
            o.addProperty("viewportGuard", viewportGuard);
            o.addProperty("xaeroAtlasColours", xaeroAtlasColours);
            o.addProperty("lowerBackgroundThreads", lowerBackgroundThreads);
            o.addProperty("catchUpParticles", catchUpParticles);
            o.addProperty("jfrSamples", jfrSamples);
            o.addProperty("gpuMemory", gpuMemory);
            o.addProperty("particleRainPrecipCache", particleRainPrecipCache);
            o.addProperty("rainAtCache", rainAtCache);
            o.addProperty("dhNoWorldGenDimensions", dhNoWorldGenDimensions);
            o.addProperty("workingSetFloorMb", workingSetFloorMb);
            Files.writeString(path, new GsonBuilder().setPrettyPrinting().create().toJson(o));
        } catch (Exception e) {
            System.err.println("[prominence_smooth] bad config " + path + ": " + e);
        }
    }

    private static boolean bool(JsonObject o, String k, boolean def) {
        return o.has(k) ? o.get(k).getAsBoolean() : def;
    }

    private static int num(JsonObject o, String k, int def) {
        return o.has(k) ? o.get(k).getAsInt() : def;
    }
}
