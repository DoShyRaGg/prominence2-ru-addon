package prominence.seasonal;

import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.LdcInsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

/**
 * Removes the October 20 - November 12 window from Spellblades X Prominence (sbprom).
 *
 * sbprom reads LocalDate.now() in two places: the handler its CarvedPumpkinBlockMixin merges into CarvedPumpkinBlock
 * (summoning Sir Scar Crow with the Devious Jack o'Lantern) and its server tick lambda that grants
 * prominent:halloween_check (unlocks the Scarred Night quest chapter). A @Redirect cannot reliably reach the merged
 * handler (its name is mangled, and the injection check failed with 0/1 and crashed the game), so instead this plugin
 * rewrites the bytecode in postApply, which runs after every mixin (sbprom's included) has been applied to the class.
 * Only methods that also load sbprom's own marker strings are touched, and every error is caught and logged:
 * the worst case is that nothing changes.
 */
public class SeasonalPlugin implements IMixinConfigPlugin {
    // log4j, not System.out: CarvedPumpkinBlock loads during Bootstrap, before stdout is redirected into latest.log
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_seasonal_unlock");
    private static final String NOW_OWNER = "java/time/LocalDate";
    private static final String NOW_DESC = "()Ljava/time/LocalDate;";

    @Override
    public void onLoad(String mixinPackage) {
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
        try {
            String marker;
            if (targetClassName.equals("net.minecraft.class_2276")) {
                marker = "chipped:devious_jack_o_lantern";
            } else if (targetClassName.equals("com.cleannrooster.sbprom.SpellbladesXProminence")) {
                marker = "prominent:halloween_check";
            } else {
                return;
            }
            int rewritten = 0;
            for (MethodNode method : targetClass.methods) {
                if (method.instructions == null || !loads(method, marker)) continue;
                for (AbstractInsnNode insn = method.instructions.getFirst(); insn != null; insn = insn.getNext()) {
                    if (insn.getOpcode() == Opcodes.INVOKESTATIC && insn instanceof MethodInsnNode call
                            && call.owner.equals(NOW_OWNER) && call.name.equals("now") && call.desc.equals(NOW_DESC)) {
                        call.owner = "prominence/seasonal/Halloween";
                        call.itf = false;
                        rewritten++;
                    }
                }
            }
            LOG.info("[prominence_seasonal_unlock] {}: {} date checks set to Halloween", targetClassName, rewritten);
        } catch (Throwable t) {
            LOG.warn("[prominence_seasonal_unlock] could not patch {}: {}", targetClassName, t.toString());
        }
    }

    private static boolean loads(MethodNode method, String marker) {
        for (AbstractInsnNode insn = method.instructions.getFirst(); insn != null; insn = insn.getNext()) {
            if (insn instanceof LdcInsnNode ldc && marker.equals(ldc.cst)) return true;
        }
        return false;
    }
}
