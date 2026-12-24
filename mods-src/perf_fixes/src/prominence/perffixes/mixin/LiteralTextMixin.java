package prominence.perffixes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

import net.minecraft.class_2585;
import prominence.perffixes.HardText;

/**
 * Hard-coded English literals of mods (Prominent artifact and item tooltips, Eldritch End corruption): both visit
 * methods of the literal text content (what drawing, width and getString use) read the text through HardText, which
 * swaps in our translation by the hash of the English. The stored text itself (saves, network) is untouched.
 * Intermediary: class_2585 LiteralTextContent (comp_737 text, method_27659 visit(Visitor), method_27660 visit(StyledVisitor, Style)).
 */
@Mixin(value = class_2585.class, remap = false)
public abstract class LiteralTextMixin {
    @Redirect(method = "method_27659", at = @At(value = "FIELD", target = "Lnet/minecraft/class_2585;comp_737:Ljava/lang/String;"), require = 0)
    private String prominence$visit(class_2585 self) {
        return HardText.of(self.comp_737());
    }

    @Redirect(method = "method_27660", at = @At(value = "FIELD", target = "Lnet/minecraft/class_2585;comp_737:Ljava/lang/String;"), require = 0)
    private String prominence$visitStyled(class_2585 self) {
        return HardText.of(self.comp_737());
    }
}
