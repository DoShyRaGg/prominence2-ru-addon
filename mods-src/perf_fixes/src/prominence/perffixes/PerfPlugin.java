package prominence.perffixes;

import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

/**
 * Mixin config plugin of prominence_perf_fixes. Its only job: in the renderer classes that More Mob Variants mixes
 * into, replace the per-frame Entity.writeNbt call inside MMV's merged texture handlers with MmvFast.writeNbt.
 * MmvRendererTargetsMixin is an empty mixin (priority 5000, applied after MMV's) that makes Mixin call postApply for
 * those classes. Only methods whose name contains "moremobvariants" are touched; any error is logged and the class
 * stays as it was.
 */
public class PerfPlugin implements IMixinConfigPlugin {
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes");
    private static final Set<String> MMV_RENDERERS = Set.of(
            "net.minecraft.class_929", "net.minecraft.class_882", "net.minecraft.class_884", "net.minecraft.class_932",
            "net.minecraft.class_941", "net.minecraft.class_946", "net.minecraft.class_949", "net.minecraft.class_969",
            "net.minecraft.class_968");
    private static final String WRITE_NBT = "method_5647";
    private static final String WRITE_NBT_DESC = "(Lnet/minecraft/class_2487;)Lnet/minecraft/class_2487;";

    @Override
    public void onLoad(String mixinPackage) {
        NecronomiconRefmap.apply(LOG);
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        return true;
    }

    @Override
    public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }

    @Override
    public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
        if (!MMV_RENDERERS.contains(targetClassName) || !mixinClassName.endsWith("MmvRendererTargetsMixin")) return;
        try {
            int rewritten = 0;
            for (MethodNode method : targetClass.methods) {
                if (method.instructions == null || !method.name.contains("moremobvariants")) continue;
                for (AbstractInsnNode insn = method.instructions.getFirst(); insn != null; insn = insn.getNext()) {
                    if (insn.getOpcode() == Opcodes.INVOKEVIRTUAL && insn instanceof MethodInsnNode call
                            && call.name.equals(WRITE_NBT) && call.desc.equals(WRITE_NBT_DESC)) {
                        method.instructions.set(call, new MethodInsnNode(Opcodes.INVOKESTATIC, "prominence/perffixes/MmvFast", "writeNbt",
                                "(Lnet/minecraft/class_1297;Lnet/minecraft/class_2487;)Lnet/minecraft/class_2487;", false));
                        rewritten++;
                        break;
                    }
                }
            }
            if (rewritten > 0) LOG.info("[prominence_perf_fixes] {}: {} More Mob Variants writeNbt calls replaced", targetClassName, rewritten);
        } catch (Throwable t) {
            LOG.warn("[prominence_perf_fixes] could not patch {}: {}", targetClassName, t.toString());
        }
    }
}
