package prominence.taczscaling;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IAttachment;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.resource.index.CommonAttachmentIndex;
import com.tacz.guns.resource.index.CommonGunIndex;
import net.minecraft.class_1799;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_332;
import net.minecraft.class_3675;
import net.minecraft.class_437;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * "Which guns take this attachment" / "which attachments fit this gun", by name. Opened by holding a key (W by default,
 * like Create's Ponder) over a gun or an attachment in any inventory or item list; TACZ's own tooltip only shows a grid
 * of gun icons on Shift. Compatibility is TACZ's own check: IGun.allowAttachment(gun, attachment).
 * Intermediary: class_437 Screen (method_25426 init, method_25394 render, method_25420 renderBackground,
 * method_25401 mouseScrolled, method_25404 keyPressed, method_25419 close, method_25421 shouldPause,
 * field_22789/field_22790 width/height, field_22793 textRenderer, field_22787 client), class_332 DrawContext
 * (method_51427 drawItem, method_51439 drawText, method_27534 centered text, method_25294 fill, method_44379/80 scissor,
 * method_51446 item tooltip), class_327.method_27525 width, field_2000 font height.
 */
public final class CompatScreen extends class_437 {
    private static final String[] GUN_CLASSES = {"pistol", "smg", "rifle", "dmr", "shotgun", "sniper", "mg", "rpg"};
    private static final int ROW = 20, COL_W = 190, TOP = 34, BOTTOM = 22;

    private final class_437 parent;
    private final class_1799 subject;
    private final boolean isGun;
    // the list opens while the hold key is still down, and GLFW keeps sending repeats of it (keyPressed again):
    // the hold key only closes the list after it has been released once (1.5.0 closed it on the first repeat)
    private boolean holdKeyReleased;
    private final List<Object> rows = new ArrayList<>(); // String = group header key, class_1799 = entry
    private int columns = 1, scroll, contentHeight;
    private int total;

    public CompatScreen(class_437 parent, class_1799 subject) {
        super(class_2561.method_43469(IGun.getIGunOrNull(subject) != null ? "prominence.compat.title.gun" : "prominence.compat.title.attachment",
                subject.method_7964()));
        this.parent = parent;
        this.subject = subject.method_7972(); // copy
        this.isGun = IGun.getIGunOrNull(subject) != null;
        build();
    }

    /** the stack is a TACZ gun or attachment */
    public static boolean handles(class_1799 stack) {
        return stack != null && !stack.method_7960() && (IGun.getIGunOrNull(stack) != null || IAttachment.getIAttachmentOrNull(stack) != null);
    }

    private void build() {
        Map<String, List<class_1799>> groups = new LinkedHashMap<>();
        try {
            if (isGun) {
                IGun gun = IGun.getIGunOrNull(subject);
                for (AttachmentType t : AttachmentType.values()) {
                    groups.put("prominence.compat.type." + t.name().toLowerCase(Locale.ROOT), new ArrayList<>());
                }
                for (Map.Entry<class_2960, CommonAttachmentIndex> e : TimelessAPI.getAllCommonAttachmentIndex()) {
                    class_1799 att = AttachmentItemBuilder.create().setId(e.getKey()).build();
                    if (gun.allowAttachment(subject, att)) {
                        AttachmentType t = e.getValue().getType();
                        String key = "prominence.compat.type." + (t == null ? "none" : t.name().toLowerCase(Locale.ROOT));
                        groups.computeIfAbsent(key, k -> new ArrayList<>()).add(att);
                    }
                }
            } else {
                for (String c : GUN_CLASSES) {
                    groups.put("prominence.compat.class." + c, new ArrayList<>());
                }
                for (Map.Entry<class_2960, CommonGunIndex> e : TimelessAPI.getAllCommonGunIndex()) {
                    class_1799 g = GunItemBuilder.create().setId(e.getKey()).build();
                    IGun gun = IGun.getIGunOrNull(g);
                    if (gun != null && gun.allowAttachment(g, subject)) {
                        String type = e.getValue().getType() == null ? "other" : e.getValue().getType().toLowerCase(Locale.ROOT);
                        groups.computeIfAbsent("prominence.compat.class." + type, k -> new ArrayList<>()).add(g);
                    }
                }
            }
        } catch (RuntimeException ex) {
            GunPerks.LOG.warn("[prominence_tacz_scaling] compatibility list failed: {}", ex.toString());
        }
        for (Map.Entry<String, List<class_1799>> e : groups.entrySet()) {
            if (e.getValue().isEmpty()) {
                continue;
            }
            e.getValue().sort(Comparator.comparing(s -> s.method_7964().getString()));
            rows.add(e.getKey());
            rows.addAll(e.getValue());
            total += e.getValue().size();
        }
    }

    @Override
    protected void method_25426() {
        columns = Math.max(1, Math.min(4, (field_22789 - 40) / COL_W));
        layoutHeight();
    }

    /** headers take a full row, entries flow in `columns` columns */
    private void layoutHeight() {
        int y = 0, col = 0;
        for (Object r : rows) {
            if (r instanceof String) {
                if (col > 0) {
                    y += ROW;
                    col = 0;
                }
                y += ROW;
            } else if (++col == columns) {
                col = 0;
                y += ROW;
            }
        }
        contentHeight = y + (col > 0 ? ROW : 0);
        scroll = Math.max(0, Math.min(scroll, contentHeight - viewHeight()));
    }

    private int viewHeight() {
        return field_22790 - TOP - BOTTOM;
    }

    @Override
    public void method_25394(class_332 ctx, int mouseX, int mouseY, float delta) {
        method_25420(ctx);
        ctx.method_27534(field_22793, field_22785, field_22789 / 2, 10, 0xFFFFFF);
        ctx.method_27534(field_22793, class_2561.method_43469("prominence.compat.count", total), field_22789 / 2, 21, 0xA0A0A0);
        int width = columns * COL_W, left = (field_22789 - width) / 2;
        int top = TOP, bottom = field_22790 - BOTTOM;
        class_1799 hovered = null;
        ctx.method_44379(left - 4, top, left + width + 4, bottom);
        if (rows.isEmpty()) {
            ctx.method_27534(field_22793, class_2561.method_43471("prominence.compat.empty"), field_22789 / 2, top + 10, 0xFF8080);
        }
        int y = top - scroll, col = 0;
        for (Object r : rows) {
            if (r instanceof String key) {
                if (col > 0) {
                    y += ROW;
                    col = 0;
                }
                if (y + ROW > top && y < bottom) {
                    ctx.method_25294(left, y + ROW - 3, left + width, y + ROW - 2, 0x60FFFFFF);
                    ctx.method_51439(field_22793, class_2561.method_43471(key), left + 2, y + 6, 0xFFD27F, true);
                }
                y += ROW;
                continue;
            }
            class_1799 s = (class_1799) r;
            int x = left + col * COL_W;
            if (y + ROW > top && y < bottom) {
                boolean over = mouseX >= x && mouseX < x + COL_W - 4 && mouseY >= y && mouseY < y + ROW && mouseY >= top && mouseY < bottom;
                if (over) {
                    ctx.method_25294(x, y, x + COL_W - 4, y + ROW, 0x40FFFFFF);
                    hovered = s;
                }
                ctx.method_51427(s, x + 2, y + 2);
                String name = s.method_7964().getString();
                while (name.length() > 3 && field_22793.method_27525(class_2561.method_43470(name)) > COL_W - 30) {
                    name = name.substring(0, name.length() - 2);
                }
                if (!name.equals(s.method_7964().getString())) {
                    name = name + "…";
                }
                ctx.method_51439(field_22793, class_2561.method_43470(name), x + 22, y + 6, 0xFFFFFF, false);
            }
            if (++col == columns) {
                col = 0;
                y += ROW;
            }
        }
        ctx.method_44380();
        ctx.method_27534(field_22793, class_2561.method_43471("prominence.compat.footer"), field_22789 / 2, field_22790 - 15, 0x808080);
        super.method_25394(ctx, mouseX, mouseY, delta);
        if (hovered != null) {
            ctx.method_51446(field_22793, hovered, mouseX, mouseY);
        }
    }

    @Override
    public boolean method_25401(double mouseX, double mouseY, double amount) {
        scroll = (int) Math.max(0, Math.min(Math.max(0, contentHeight - viewHeight()), scroll - amount * ROW * 2));
        return true;
    }

    @Override
    public boolean method_25404(int key, int scanCode, int modifiers) {
        // the hold key itself (and the inventory key) also close the list
        if (key == CompatHold.keyCode() && !holdKeyReleased) {
            return true;
        }
        if (key == CompatHold.keyCode() || field_22787.field_1690.field_1822.method_1417(key, scanCode)) {
            method_25419();
            return true;
        }
        return super.method_25404(key, scanCode, modifiers);
    }

    @Override
    public boolean method_16803(int key, int scanCode, int modifiers) {
        if (key == CompatHold.keyCode()) {
            holdKeyReleased = true;
        }
        return super.method_16803(key, scanCode, modifiers);
    }

    @Override
    public void method_25419() {
        CompatHold.closed();
        field_22787.method_1507(parent);
    }

    @Override
    public boolean method_25421() {
        return false;
    }
}
