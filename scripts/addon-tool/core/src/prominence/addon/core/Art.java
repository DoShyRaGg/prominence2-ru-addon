package prominence.addon.core;

import javax.imageio.ImageIO;
import java.awt.AlphaComposite;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * Pictures the addon cannot ship (they are made from other people's textures: TaCZ assets are CC BY-NC-ND 4.0,
 * Minecraft and Alloy Forgery textures are their authors'): built here from the player's own jars into the local
 * resource pack (resourcepacks/Prominence_RU_local). Same rules as mods-src/tacz_scaling/gun_trees.py (skill icons)
 * and resourcepack/tools/quest_images.py (the Alloy Forge picture). Rebuilt when the source jars change.
 */
final class Art {
    private final Ctx c;
    private final Path root;

    Art(Ctx c) {
        this.c = c;
        this.root = c.mc.resolve("resourcepacks/Prominence_RU_local");
    }

    @SuppressWarnings("unchecked")
    void run(Map<String, Object> art) throws IOException {
        Map<String, Object> ti = (Map<String, Object>) art.get("tacz_icons");
        Path tacz = jar(ti.get("modid").toString(), "assets/tacz/");
        Path mcJar = minecraftJar(), af = jar("alloy_forgery", "assets/alloy_forgery/");
        String sig = (tacz == null ? "-" : tacz.getFileName() + ":" + Files.size(tacz)) + "|" + (mcJar == null ? "-" : mcJar.getFileName())
                + "|" + (af == null ? "-" : af.getFileName()) + "|" + Ctx.sha1(Json.write(art).getBytes(java.nio.charset.StandardCharsets.UTF_8));
        if (sig.equals(c.state.get("artInputs")) && Files.exists(root.resolve("assets/prominence/textures/skill"))) {
            c.log("pictures: up to date");
            return;
        }
        int icons = 0, missing = 0;
        if (tacz == null) {
            c.log("pictures: TaCZ jar not found, gun skill icons not made");
        } else {
            try (ZipFile z = new ZipFile(tacz.toFile())) {
                for (Object o : (List<Object>) ti.get("icons")) {
                    Map<String, Object> ic = (Map<String, Object>) o;
                    BufferedImage im = loadIcon(z, ic);
                    if (im == null) {
                        missing++;
                        continue;
                    }
                    write(fit(im, 64), ic.get("out").toString());
                    icons++;
                }
                Map<String, Object> eff = (Map<String, Object>) ti.get("effect");
                BufferedImage e = loadIcon(z, eff);
                if (e != null) {
                    BufferedImage canvas = new BufferedImage(18, 18, BufferedImage.TYPE_INT_ARGB);
                    BufferedImage s = box(e, 16, 16);
                    for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) canvas.setRGB(x + 1, y + 1, s.getRGB(x, y));
                    write(canvas, eff.get("out").toString());
                }
            }
        }
        int pics = 0;
        if (mcJar != null && af != null) {
            write(alloyForge(mcJar, af), "assets/prominence_quests/textures/quests/alloy_forge.png");
            pics++;
        } else {
            c.log("pictures: Minecraft or Alloy Forgery jar not found yet, the Alloy Forge quest picture is made on a later launch");
        }
        if (tacz != null && mcJar != null && af != null) c.state.put("artInputs", sig);
        c.log("pictures: " + icons + " gun skill icons" + (missing > 0 ? " (" + missing + " textures missing in this TaCZ version)" : "")
                + ", " + pics + " quest picture into resourcepacks/Prominence_RU_local");
    }

    private void write(BufferedImage im, String rel) throws IOException {
        Path p = root.resolve(rel);
        Files.createDirectories(p.getParent());
        ImageIO.write(im, "png", p.toFile());
    }

    private Path jar(String modid, String hasPrefix) throws IOException {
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

    /** the game jar: Fabric's remapped copy (after the first launch) or Prism's library copy */
    private Path minecraftJar() throws IOException {
        Path rm = c.mc.resolve(".fabric/remappedJars");
        if (Files.isDirectory(rm)) {
            try (DirectoryStream<Path> ds = Files.newDirectoryStream(rm, "minecraft-1.20.1-*")) {
                for (Path d : ds) {
                    Path j = d.resolve("client-intermediary.jar");
                    if (Files.exists(j)) return j;
                }
            }
        }
        for (Path p = c.mc; p != null; p = p.getParent()) {
            Path j = p.resolve("libraries/com/mojang/minecraft/1.20.1/minecraft-1.20.1-client.jar");
            if (Files.exists(j)) return j;
        }
        return null;
    }

    private static BufferedImage read(ZipFile z, String path) throws IOException {
        ZipEntry e = z.getEntry(path);
        if (e == null) return null;
        BufferedImage im = ImageIO.read(new ByteArrayInputStream(z.getInputStream(e).readAllBytes()));
        int w = im.getWidth(), h = im.getHeight();
        // copy the pixels as they are (drawImage would blend: rounding on half-transparent pixels, colour of clear ones lost)
        BufferedImage out = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
        out.setRGB(0, 0, w, h, im.getRGB(0, 0, w, h, null, 0, w), 0, w);
        return out;
    }

    // ------------------------------------------------------------------ skill icons (gun_trees.py load_icon / fit)
    private static BufferedImage loadIcon(ZipFile z, Map<String, Object> ic) throws IOException {
        BufferedImage im = read(z, ic.get("src").toString());
        if (im == null) return null;
        int w = im.getWidth(), h = im.getHeight();
        if (Boolean.TRUE.equals(ic.get("framed"))) { // card-style attachment icons: keep the light symbol only
            int[] b = bbox(im);
            int inset = Math.max(3, (int) Math.rint(0.09 * Math.max(b[2] - b[0], b[3] - b[1])));
            for (int y = 0; y < h; y++) {
                for (int x = 0; x < w; x++) {
                    int p = im.getRGB(x, y), r = p >> 16 & 255, g = p >> 8 & 255, bl = p & 255;
                    int mx = Math.max(r, Math.max(g, bl)), mn = Math.min(r, Math.min(g, bl));
                    if (x < b[0] + inset || x >= b[2] - inset || y < b[1] + inset || y >= b[3] - inset || mx < 150 || mx - mn > 70) {
                        im.setRGB(x, y, p & 0x00ffffff);
                    }
                }
            }
        } else if (Boolean.TRUE.equals(ic.get("ammo"))) { // drop the calibre banner under the cartridges
            int cut = h;
            for (int y = h / 2; y < h; y++) {
                int n = 0;
                for (int x = 0; x < w; x++) if ((im.getRGB(x, y) >>> 24) > 200) n++;
                if (n >= w * 0.85) {
                    cut = y;
                    break;
                }
            }
            for (int y = cut; y < h; y++) for (int x = 0; x < w; x++) im.setRGB(x, y, 0);
        }
        return cropSquare(im);
    }

    private static int[] bbox(BufferedImage im) {
        int x0 = Integer.MAX_VALUE, y0 = Integer.MAX_VALUE, x1 = -1, y1 = -1;
        for (int y = 0; y < im.getHeight(); y++) {
            for (int x = 0; x < im.getWidth(); x++) {
                if ((im.getRGB(x, y) >>> 24) >= 8) {
                    x0 = Math.min(x0, x);
                    y0 = Math.min(y0, y);
                    x1 = Math.max(x1, x);
                    y1 = Math.max(y1, y);
                }
            }
        }
        return x1 < 0 ? new int[]{0, 0, im.getWidth(), im.getHeight()} : new int[]{x0, y0, x1 + 1, y1 + 1};
    }

    private static BufferedImage cropSquare(BufferedImage im) {
        int[] b = bbox(im);
        int cw = b[2] - b[0], ch = b[3] - b[1], s = Math.max(cw, ch);
        BufferedImage out = new BufferedImage(s, s, BufferedImage.TYPE_INT_ARGB);
        int ox = (s - cw) / 2, oy = (s - ch) / 2;
        for (int y = 0; y < ch; y++) for (int x = 0; x < cw; x++) out.setRGB(ox + x, oy + y, im.getRGB(b[0] + x, b[1] + y));
        return out;
    }

    private static BufferedImage fit(BufferedImage im, int size) {
        int w = im.getWidth();
        if (w > size) return box(im, size, size);
        int k = Math.max(1, size / w);
        BufferedImage n = nearest(im, w * k, im.getHeight() * k);
        BufferedImage out = new BufferedImage(size, size, BufferedImage.TYPE_INT_ARGB);
        int ox = (size - n.getWidth()) / 2, oy = (size - n.getHeight()) / 2;
        for (int y = 0; y < n.getHeight(); y++) for (int x = 0; x < n.getWidth(); x++) out.setRGB(ox + x, oy + y, n.getRGB(x, y));
        return out;
    }

    private static BufferedImage nearest(BufferedImage im, int nw, int nh) {
        int w = im.getWidth(), h = im.getHeight();
        BufferedImage out = new BufferedImage(nw, nh, BufferedImage.TYPE_INT_ARGB);
        for (int y = 0; y < nh; y++) {
            int sy = Math.min(h - 1, y * h / nh);
            for (int x = 0; x < nw; x++) out.setRGB(x, y, im.getRGB(Math.min(w - 1, x * w / nw), sy));
        }
        return out;
    }

    /** area-average downscale, alpha-weighted colour (pngio.resize_box) */
    private static BufferedImage box(BufferedImage im, int nw, int nh) {
        int w = im.getWidth(), h = im.getHeight();
        BufferedImage out = new BufferedImage(nw, nh, BufferedImage.TYPE_INT_ARGB);
        for (int y = 0; y < nh; y++) {
            int sy0 = y * h / nh, sy1 = Math.max(sy0 + 1, (y + 1) * h / nh);
            for (int x = 0; x < nw; x++) {
                int sx0 = x * w / nw, sx1 = Math.max(sx0 + 1, (x + 1) * w / nw);
                long r = 0, g = 0, b = 0, a = 0, n = 0;
                for (int yy = sy0; yy < sy1; yy++) {
                    for (int xx = sx0; xx < sx1; xx++) {
                        int p = im.getRGB(xx, yy);
                        int al = p >>> 24;
                        r += (long) (p >> 16 & 255) * al;
                        g += (long) (p >> 8 & 255) * al;
                        b += (long) (p & 255) * al;
                        a += al;
                        n++;
                    }
                }
                if (a > 0) out.setRGB(x, y, (int) (a / n) << 24 | (int) (r / a) << 16 | (int) (g / a) << 8 | (int) (b / a));
            }
        }
        return out;
    }

    // ------------------------------------------------------------------ Alloy Forge quest picture (quest_images.py)
    private record Block(double x, double y, double z, BufferedImage top, BufferedImage front, BufferedImage side) {
    }

    private static BufferedImage tex(ZipFile z, String path) throws IOException {
        BufferedImage im = read(z, path);
        if (im == null) throw new IOException("missing texture " + path);
        return im.getSubimage(0, 0, im.getWidth(), im.getWidth()); // first frame of an animated strip
    }

    private static BufferedImage shade(BufferedImage im, double k) {
        BufferedImage out = new BufferedImage(im.getWidth(), im.getHeight(), BufferedImage.TYPE_INT_ARGB);
        for (int y = 0; y < im.getHeight(); y++) {
            for (int x = 0; x < im.getWidth(); x++) {
                int p = im.getRGB(x, y);
                out.setRGB(x, y, (p & 0xff000000) | (int) ((p >> 16 & 255) * k) << 16 | (int) ((p >> 8 & 255) * k) << 8 | (int) ((p & 255) * k));
            }
        }
        return out;
    }

    private static BufferedImage iso(List<Block> blocks) {
        final double edge = 48, margin = 12;
        double minx = Double.MAX_VALUE, miny = Double.MAX_VALUE, maxx = -Double.MAX_VALUE, maxy = -Double.MAX_VALUE;
        for (Block b : blocks) {
            for (int dx = 0; dx < 2; dx++) for (int dy = 0; dy < 2; dy++) for (int dz = 0; dz < 2; dz++) {
                double[] p = proj(b.x + dx, b.y + dy, b.z + dz, edge);
                minx = Math.min(minx, p[0]);
                miny = Math.min(miny, p[1]);
                maxx = Math.max(maxx, p[0]);
                maxy = Math.max(maxy, p[1]);
            }
        }
        int w = (int) (maxx - minx) + (int) (2 * margin), h = (int) (maxy - miny) + (int) (2 * margin);
        BufferedImage canvas = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = canvas.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
        g.setComposite(AlphaComposite.SrcOver);
        List<Block> order = new ArrayList<>(blocks);
        order.sort((a, b) -> a.y != b.y ? Double.compare(a.y, b.y) : Double.compare(a.x + a.z, b.x + b.z));
        double ox = -minx + margin, oy = -miny + margin;
        for (Block b : order) {
            face(g, shade(b.top, 1.0), s(b.x, b.y + 1, b.z, edge, ox, oy), s(b.x + 1, b.y + 1, b.z, edge, ox, oy), s(b.x, b.y + 1, b.z + 1, edge, ox, oy));
            face(g, shade(b.front, 0.8), s(b.x, b.y + 1, b.z + 1, edge, ox, oy), s(b.x + 1, b.y + 1, b.z + 1, edge, ox, oy), s(b.x, b.y, b.z + 1, edge, ox, oy));
            face(g, shade(b.side, 0.62), s(b.x + 1, b.y + 1, b.z + 1, edge, ox, oy), s(b.x + 1, b.y + 1, b.z, edge, ox, oy), s(b.x + 1, b.y, b.z + 1, edge, ox, oy));
        }
        g.dispose();
        return canvas;
    }

    private static double[] proj(double x, double y, double z, double edge) {
        return new double[]{(x - z) * 0.866 * edge, (x + z) * 0.5 * edge - y * edge};
    }

    private static double[] s(double x, double y, double z, double edge, double ox, double oy) {
        double[] p = proj(x, y, z, edge);
        return new double[]{p[0] + ox, p[1] + oy};
    }

    /** texture square -> parallelogram o, o+U, o+V (texture s,t in [0,1] maps to o + s*U + t*V) */
    private static void face(Graphics2D g, BufferedImage img, double[] o, double[] u, double[] v) {
        double n = img.getWidth();
        AffineTransform at = new AffineTransform((u[0] - o[0]) / n, (u[1] - o[1]) / n, (v[0] - o[0]) / n, (v[1] - o[1]) / n, o[0], o[1]);
        g.drawImage(img, at, null);
    }

    private static BufferedImage alloyForge(Path mcJar, Path afJar) throws IOException {
        BufferedImage brick;
        try (ZipFile z = new ZipFile(mcJar.toFile())) {
            brick = tex(z, "assets/minecraft/textures/block/stone_bricks.png");
        }
        BufferedImage cTop, cFront, cSide;
        try (ZipFile z = new ZipFile(afJar.toFile())) {
            String d = "assets/alloy_forgery/textures/block/stone_bricks_forge_controller_";
            cTop = tex(z, d + "top.png");
            cFront = tex(z, d + "front.png");
            cSide = tex(z, d + "side.png");
        }
        int[][] floor = new int[9][], cross = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
        int k = 0;
        for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) floor[k++] = new int[]{x, z};
        List<Block> blocks = new ArrayList<>();
        for (int[] f : floor) blocks.add(new Block(f[0], 0, f[1], brick, brick, brick));
        for (int y = 1; y <= 2; y++) {
            for (int[] cr : cross) {
                boolean ctrl = y == 1 && cr[0] == 0 && cr[1] == 1;
                blocks.add(ctrl ? new Block(cr[0], y, cr[1], cTop, cFront, cSide) : new Block(cr[0], y, cr[1], brick, brick, brick));
            }
        }
        BufferedImage view = iso(blocks);
        int cell = 26, gapy = 16, gw = 3 * cell, colH = 3 * gw + 2 * gapy;
        int w = view.getWidth() + 18 + gw + 12, h = Math.max(view.getHeight(), colH + 24);
        BufferedImage im = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = im.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
        g.drawImage(view, 0, (h - view.getHeight()) / 2, null);
        int x0 = view.getWidth() + 18, y0 = (h - colH) / 2;
        for (int n = 0; n < 3; n++) { // the three layers from above, the controller side at the bottom of each grid
            int gy = y0 + n * (gw + gapy);
            for (int gx = 0; gx < 3; gx++) {
                for (int gz = 0; gz < 3; gz++) {
                    int px = x0 + gx * cell, py = gy + gz * cell, cx = gx - 1, cz = gz - 1;
                    boolean isCross = Math.abs(cx) + Math.abs(cz) == 1;
                    BufferedImage t = n == 2 ? brick : n == 1 && cx == 0 && cz == 1 ? cFront : isCross ? brick : null;
                    if (t != null) {
                        g.drawImage(t, px, py, cell, cell, null);
                    } else { // empty cell: a faint frame keeps the 3x3 grid readable
                        g.setColor(new java.awt.Color(150, 150, 150, 140));
                        g.drawRect(px, py, cell - 1, cell - 1);
                    }
                }
            }
        }
        g.dispose();
        return im;
    }
}
