package prominence.smooth;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;
import net.minecraft.class_1041;
import net.minecraft.class_276;
import net.minecraft.class_310;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * Upscalers (GGTU) shrink the main framebuffer while the world renders (e.g. 1409x793 on a 1920x1080 window).
 * Code that sets the viewport straight to the window size during that time draws its geometry 1/scale too big,
 * anchored at the bottom-left corner: entities, block entities and the held item come out huge and shifted.
 * Inside GameRenderer.renderWorld a full-window viewport is clamped to the size of the bound draw target when
 * that target is smaller; each distinct caller is written once to the freeze log, so the mod at fault is named.
 */
public final class ViewportGuard {
    private static int depth;
    private static final Set<String> seen = ConcurrentHashMap.newKeySet();
    public static int clamped;

    private ViewportGuard() {
    }

    public static void enter() {
        depth++;
    }

    public static void exit() {
        if (depth > 0) {
            depth--;
        }
    }

    private static final int[] saved = new int[4];
    private static boolean haveSaved;
    public static int clearRestores;

    /** true while the world renders and the main framebuffer is smaller than the window (an upscaler is at work) */
    private static boolean scaledWorld() {
        if (depth == 0 || !SmoothConfig.viewportGuard) {
            return false;
        }
        class_310 mc = class_310.method_1551();
        if (mc == null) {
            return false;
        }
        class_276 main = mc.method_1522();
        class_1041 win = mc.method_22683();
        return main != null && (main.field_1482 != win.method_4489() || main.field_1481 != win.method_4506());
    }

    /**
     * Framebuffer.clear() binds its target with setViewport=true and leaves the viewport at that target's size.
     * Mods then rebind the main framebuffer with beginWrite(false) (Estrogen after entities, Lavender overlays), so
     * with an upscaler everything Iris draws afterwards (entities, block entities, the hand) is stretched. A clear
     * during world rendering now puts the viewport back.
     */
    public static void beforeClear() {
        haveSaved = scaledWorld();
        if (haveSaved) {
            GL11.glGetIntegerv(GL11.GL_VIEWPORT, saved);
        }
    }

    public static void afterClear() {
        if (haveSaved) {
            haveSaved = false;
            clearRestores++;
            com.mojang.blaze3d.platform.GlStateManager._viewport(saved[0], saved[1], saved[2], saved[3]);
        }
    }

    /*
     * 1.4.6: Estrogen and others hit this path several times every frame. 1.4.5 built a full stack description with
     * line numbers on every call (even for callers already logged), walked the stack for GGTU on every call, and asked
     * GL for the bound target's size each time; the walks showed up as frames of 0.1-0.3 s. Now:
     *  - target sizes are cached per framebuffer id (cleared on world-renderer reload, on a window or render-scale
     *    change, and every 2 s, so a reused id is never trusted for long);
     *  - the short GGTU walk runs only when the call would actually be clamped, and it also names the call site;
     *  - the full description is built only for a new log line, at most MAX_NOTES per session.
     * 1.4.9: GGTU's own call is recognised by GgtuViewportMixin instead of the walk; the walk then only names new clamp
     * sites for the log, at most once a second.
     */
    private static final StackWalker WALKER = StackWalker.getInstance();
    private static final int[] NO_SIZE = new int[0];
    private static final java.util.Map<Integer, int[]> sizes = new java.util.HashMap<>();
    private static final Set<Integer> keptLogged = new java.util.HashSet<>();
    private static final int MAX_NOTES = 64;
    private static final long SIZE_TTL_NANOS = 2_000_000_000L;
    private static volatile boolean sizesStale = true;
    private static long sizesSince;
    private static int sizesMainW, sizesMainH, sizesWinW, sizesWinH;
    private static int notes;

    /** world renderer reload (shader pack change, dimension change, resize): framebuffers may be recreated */
    public static void invalidate() {
        sizesStale = true;
    }

    /** the {width, height} to use instead, or null to leave the call alone */
    public static int[] check(int x, int y, int w, int h) {
        if (depth == 0 || x != 0 || y != 0 || !SmoothConfig.viewportGuard) {
            return null;
        }
        class_310 mc = class_310.method_1551();
        if (mc == null) {
            return null;
        }
        class_1041 win = mc.method_22683();
        int ww = win.method_4489();
        int wh = win.method_4506();
        if (w != ww || h != wh) {
            return null;
        }
        class_276 main = mc.method_1522();
        if (main == null || (main.field_1482 == ww && main.field_1481 == wh)) {
            return null;  // no upscaler at work: the window-size viewport is right
        }
        long now = System.nanoTime();
        if (sizesStale || now - sizesSince > SIZE_TTL_NANOS || sizesMainW != main.field_1482 || sizesMainH != main.field_1481
                || sizesWinW != ww || sizesWinH != wh) {
            sizes.clear();
            sizesStale = false;
            sizesSince = now;
            sizesMainW = main.field_1482;
            sizesMainH = main.field_1481;
            sizesWinW = ww;
            sizesWinH = wh;
        }
        int fbo = GL11.glGetInteger(GL30.GL_DRAW_FRAMEBUFFER_BINDING);
        int[] size = null;
        if (fbo != 0) {
            int[] cached = sizes.get(fbo);
            if (cached == null) {
                cached = targetSize();
                sizes.put(fbo, cached == null ? NO_SIZE : cached);
            }
            size = cached == NO_SIZE ? null : cached;
        }
        boolean clamp = size != null && size[0] > 0 && size[1] > 0 && size[0] < w && size[1] < h;
        if (!clamp) {
            // a window-size (or unknown) target: the call is right as it is; each framebuffer is logged once
            if (notes < MAX_NOTES && keptLogged.add(fbo)) {
                note("left", w, h, size, fbo, main, caller());
            }
            return null;
        }
        if (ggtuDepth > 0) {
            return null;  // GGTU itself (e.g. full size for the entity outline buffer): it knows what it binds next
        }
        if (!ggtuHooked) {
            // GgtuViewportMixin not seen yet (or GGTU absent): fall back to the short walk on every clamped call
            String site = site();
            if (site == null) {
                return null;
            }
            if (notes < MAX_NOTES && seen.add(site)) {
                note("clamped", w, h, size, fbo, main, caller());
            }
        } else if (notes < MAX_NOTES && now - lastSiteWalk > 1_000_000_000L) {
            // GGTU is told apart by its mixin, so the walk is only for naming new clamp sites in the log: at most once a second
            lastSiteWalk = now;
            String site = site();
            if (site != null && seen.add(site)) {
                note("clamped", w, h, size, fbo, main, caller());
            }
        }
        clamped++;
        return size;
    }

    private static int ggtuDepth;
    private static volatile boolean ggtuHooked;
    private static long lastSiteWalk;

    /** GgtuViewportMixin: GGTU's resolutionScaler$viewportTo starts (render thread) */
    public static void ggtuEnter() {
        if (!ggtuHooked) {
            FreezeRecorder.note("GGTU viewport hook active: GGTU's own viewport calls are recognised without a stack walk");
        }
        ggtuHooked = true;
        ggtuDepth++;
    }

    public static void ggtuExit() {
        if (ggtuDepth > 0) {
            ggtuDepth--;
        }
    }

    public static boolean ggtuHooked() {
        return ggtuHooked;
    }

    private static void note(String what, int w, int h, int[] size, int fbo, class_276 main, String where) {
        notes++;
        String target = size == null ? (fbo == 0 ? "window" : "unknown") : size[0] + "x" + size[1];
        FreezeRecorder.note("VIEWPORT " + what + " " + w + "x" + h + " during world render (bound target "
                + target + ", fbo " + fbo + ", main framebuffer " + main.field_1482 + "x" + main.field_1481 + ") by " + where);
    }

    /**
     * One short walk without line numbers: null when GGTU's own code made the call (a resolutionScaler$ frame among the
     * nearest ones), otherwise the first two outside frames as a key for the log.
     */
    private static String site() {
        return WALKER.walk(s -> {
            StringBuilder sb = new StringBuilder();
            int i = 0;
            int named = 0;
            for (java.util.Iterator<StackWalker.StackFrame> it = s.limit(12).iterator(); it.hasNext(); i++) {
                StackWalker.StackFrame f = it.next();
                String m = f.getMethodName();
                if (i < 7 && m.startsWith("resolutionScaler$")) {
                    return null;
                }
                String c = f.getClassName();
                if (named < 2 && !c.startsWith("prominence.smooth") && !c.startsWith("com.mojang.blaze3d") && !c.startsWith("java.")) {
                    sb.append(c).append('.').append(m).append(' ');
                    named++;
                }
            }
            return sb.toString();
        });
    }

    /** size of the bound draw framebuffer's first color (else depth) attachment, or null */
    private static int[] targetSize() {
        int[] s = attachmentSize(GL30.GL_COLOR_ATTACHMENT0);
        return s != null ? s : attachmentSize(GL30.GL_DEPTH_ATTACHMENT);
    }

    private static int[] attachmentSize(int attachment) {
        int type = GL30.glGetFramebufferAttachmentParameteri(GL30.GL_DRAW_FRAMEBUFFER, attachment, GL30.GL_FRAMEBUFFER_ATTACHMENT_OBJECT_TYPE);
        int name = GL30.glGetFramebufferAttachmentParameteri(GL30.GL_DRAW_FRAMEBUFFER, attachment, GL30.GL_FRAMEBUFFER_ATTACHMENT_OBJECT_NAME);
        if (type == GL11.GL_TEXTURE) {
            int prev = GL11.glGetInteger(GL11.GL_TEXTURE_BINDING_2D);
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, name);
            int tw = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_WIDTH);
            int th = GL11.glGetTexLevelParameteri(GL11.GL_TEXTURE_2D, 0, GL11.GL_TEXTURE_HEIGHT);
            GL11.glBindTexture(GL11.GL_TEXTURE_2D, prev);
            return new int[] {tw, th};
        }
        if (type == GL30.GL_RENDERBUFFER) {
            int prev = GL11.glGetInteger(GL30.GL_RENDERBUFFER_BINDING);
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER, name);
            int rw = GL30.glGetRenderbufferParameteri(GL30.GL_RENDERBUFFER, GL30.GL_RENDERBUFFER_WIDTH);
            int rh = GL30.glGetRenderbufferParameteri(GL30.GL_RENDERBUFFER, GL30.GL_RENDERBUFFER_HEIGHT);
            GL30.glBindRenderbuffer(GL30.GL_RENDERBUFFER, prev);
            return new int[] {rw, rh};
        }
        return null;
    }

    private static String caller() {
        return WALKER.walk(s -> s
                .map(f -> f.getClassName() + "." + f.getMethodName() + ":" + f.getLineNumber())
                .filter(n -> !n.startsWith("prominence.smooth") && !n.startsWith("com.mojang.blaze3d") && !n.startsWith("java."))
                .limit(8)
                .collect(Collectors.joining(" <- ")));
    }
}
