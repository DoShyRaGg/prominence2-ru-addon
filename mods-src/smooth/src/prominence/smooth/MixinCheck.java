package prominence.smooth;

import java.lang.reflect.Method;

/**
 * The mixins are optional (require = 0), so a target that changed in a mod update makes a fix vanish without a word.
 * Once per session this looks into each target class for the merged handler and writes one line to the freeze log.
 * Classes are loaded without being initialised (they would be loaded later anyway; the mixins apply on load).
 */
final class MixinCheck {
    private static final String[][] TARGETS = {
            {"frame", "net.minecraft.class_310", "prominence$frameStart"},
            {"serverTick", "net.minecraft.server.MinecraftServer", "prominence$tickStart"},
            {"serverStop", "net.minecraft.server.MinecraftServer", "prominence$flushSavedData"},
            {"reloadLog", "net.minecraft.class_761", "prominence$logReload"},
            {"pauseSave", "net.minecraft.class_1132", "prominence$pauseSave"},
            {"savedData", "net.minecraft.class_18", "prominence$writeInBackground"},
            {"seasons", "sereneseasons.season.SeasonHandlerClient", "prominence$seasonChanged"},
            {"sodium", "me.jellysquid.mods.sodium.client.render.chunk.RenderSectionManager", "prominence$ambientInBackground"},
            {"oreHarvester", "com.serilum.oreharvester_common_fabric.processing.OreBlockLists", "prominence$cachedIdList"},
            {"blockswap", "corgitaco.blockswap.swapper.Swapper", "prominence$paletteCheck"},
            {"seasonColour", "sereneseasons.season.SeasonColorHandlers", "prominence$seasonColour"},
            {"ftbMinimap", "dev.ftb.mods.ftbchunks.client.FTBChunksClient", "prominence$minimapRebuild"},
            {"particleRain", "pigcart.particlerain.ParticleSpawner", "prominence$biome"},
            {"irisIds", "net.irisshaders.iris.shaderpack.materialmap.BlockMaterialMapping", "prominence$cachedIds"},
            {"catchUp", "net.minecraft.class_638", "prominence$catchUp"},
            {"precipCache", "pigcart.particlerain.VersionUtil", "prominence$cachedPrecip"},
            {"rainAt", "sereneseasons.season.SeasonHooks", "prominence$rainAt"},
            {"tickCount", "net.minecraft.class_310", "prominence$clientTick"},
            {"viewport", "net.minecraft.class_757", "prominence$enter"},
            {"fbClear", "net.minecraft.class_276", "prominence$saveViewport"},
            {"estrogenVp", "dev.mayaqq.estrogen.client.content.EstrogenRenderer", "prominence$setViewport"},
            {"xaeroColour", "xaero.lib.client.level.block.BlockTextureColorUtils", "prominence$atlasColour"},
            {"dhNoGen", "com.seibel.distanthorizons.core.level.AbstractDhServerLevel", "prominence$noWorldGen"},
            {"ggtuVp", "net.minecraft.class_761", "prominence$ggtuIn"},
            {"ggtuMotion", "com.maxim.resolutionscaler.render.MotionVertexConsumer", "prominence$ggtuMotionCapture"},
    };

    private MixinCheck() {
    }

    static String report() {
        StringBuilder ok = new StringBuilder(), bad = new StringBuilder();
        ClassLoader loader = MixinCheck.class.getClassLoader();
        for (String[] t : TARGETS) {
            String state;
            try {
                state = "missing";
                for (Method m : Class.forName(t[1], false, loader).getDeclaredMethods()) {
                    if (m.getName().endsWith(t[2])) {
                        state = null;
                        break;
                    }
                }
            } catch (Throwable e) {
                state = "mod absent";
            }
            if (state == null) {
                ok.append(ok.length() == 0 ? "" : " ").append(t[0]);
            } else {
                bad.append(bad.length() == 0 ? "" : ", ").append(t[0]).append(" (").append(state).append(')');
            }
        }
        return "mixin check: applied " + ok + (bad.length() == 0 ? "; all fixes active" : "; NOT applied: " + bad);
    }
}
