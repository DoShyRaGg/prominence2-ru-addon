package prominence.perffixes.mixin;

import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.ModContainer;
import net.fabricmc.loader.api.metadata.ModEnvironment;
import net.fabricmc.loader.api.metadata.ModMetadata;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

import java.util.Map;
import java.util.TreeMap;

/**
 * Just Enough Structures fingerprints its loot index with the id and version of EVERY loaded mod, so adding or
 * removing any mod - even a purely visual client mod - throws the cached index away. It then generates every structure
 * in a sandbox again for ~12 minutes after joining the world, at a full CPU core and heavy GC (the "first 15 minutes
 * are laggy" problem). Client-only mods cannot add structures or loot; leave them out of the fingerprint.
 * The structure/worldgen/loot-modifier files themselves are still hashed by JES, so real data changes still rebuild.
 */
@Mixin(targets = "com.finndog.justenoughstructures.server.LootIndexStore", remap = false)
public abstract class JesFingerprintMixin {
    @Redirect(method = "fingerprintOf", require = 0,
            at = @At(value = "INVOKE", target = "Lcom/finndog/justenoughstructures/JustEnoughStructures;modVersions()Ljava/util/Map;"))
    private static Map<String, String> prominence$withoutClientMods() {
        Map<String, String> out = new TreeMap<>();
        for (ModContainer mod : FabricLoader.getInstance().getAllMods()) {
            ModMetadata meta = mod.getMetadata();
            if (meta.getEnvironment() == ModEnvironment.CLIENT) continue;
            out.put(meta.getId(), meta.getVersion().getFriendlyString());
        }
        return out;
    }
}
