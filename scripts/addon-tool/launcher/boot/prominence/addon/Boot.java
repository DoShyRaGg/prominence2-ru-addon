package prominence.addon;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStreamReader;
import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

/**
 * Entry point, compiled for Java 8 (everything else needs 17). A double click often opens jars with an old Java 8 that
 * the system has registered for .jar files: then this finds a Java 17 or newer (Prism's, JAVA_HOME, PATH, the usual
 * install folders) and runs this jar again with it, or says what to do. With Java 17+ it goes straight to Launcher.
 * Only Java 8 API here; Launcher is reached by reflection so this class loads on any Java.
 */
public final class Boot {
    private Boot() {
    }

    public static void main(String[] args) throws Exception {
        if (major(System.getProperty("java.specification.version", "1.8")) >= 17) {
            try {
                Class.forName("prominence.addon.Launcher").getMethod("main", String[].class).invoke(null, (Object) args);
            } catch (java.lang.reflect.InvocationTargetException e) {
                throw e.getCause() instanceof Exception ? (Exception) e.getCause() : e;
            }
            return;
        }
        String self = new File(Boot.class.getProtectionDomain().getCodeSource().getLocation().toURI()).getPath();
        String exe = Boolean.getBoolean("prominence.noJava") ? null : findJava(); // the flag shows the no-Java window (tests)
        if (exe != null) {
            List<String> cmd = new ArrayList<String>();
            cmd.add(exe);
            cmd.add("-jar");
            cmd.add(self);
            for (String a : args) cmd.add(a);
            Process p = new ProcessBuilder(cmd).inheritIO().start();
            System.exit(p.waitFor());
        }
        noJava();
        System.exit(1);
    }

    static final String ADOPTIUM = "https://adoptium.net/temurin/releases/?version=21";
    static final String PRISM_JAVA = "https://prismlauncher.org/wiki/getting-started/installing-java/";

    /** no Java 17+ anywhere: say where to get it, with buttons that open the pages; the window stays until Close */
    static void noJava() {
        boolean ru = "ru".equals(java.util.Locale.getDefault().getLanguage());
        String v = System.getProperty("java.version");
        String msg = ru
                ? "Для установщика аддона Prominence II нужна Java 17 или новее.\n"
                + "Этот файл открыла Java " + v + " — она слишком старая, а новее на компьютере не нашлось.\n\n"
                + "Где взять Java (любой способ):\n"
                + "  1. В Prism: Настройки → Java → «Скачать Java» (Download Java), выберите 21.\n"
                + "  2. Скачать Java 21 (Eclipse Temurin) с adoptium.net и установить.\n\n"
                + "Потом откройте prominence-addon.jar снова или запустите install-prominence-addon.bat\n"
                + "из того же релиза — он сам найдёт Java от Prism."
                : "The Prominence II addon installer needs Java 17 or newer.\n"
                + "This file was opened by Java " + v + ", which is too old, and no newer one was found on this computer.\n\n"
                + "Where to get Java (either way):\n"
                + "  1. In Prism: Settings → Java → Download Java, pick 21.\n"
                + "  2. Download Java 21 (Eclipse Temurin) from adoptium.net and install it.\n\n"
                + "Then open prominence-addon.jar again, or run install-prominence-addon.bat\n"
                + "from the same release: it finds Prism's Java by itself.";
        String[] opts = ru
                ? new String[] {"Скачать Java 21 (adoptium.net)", "Инструкция Prism по Java", "Закрыть"}
                : new String[] {"Download Java 21 (adoptium.net)", "Prism's Java guide", "Close"};
        try {
            if (java.awt.GraphicsEnvironment.isHeadless()) throw new IllegalStateException();
            try {
                javax.swing.UIManager.setLookAndFeel(javax.swing.UIManager.getSystemLookAndFeelClassName());
            } catch (Exception ignored) {
            }
            while (true) {
                int r = javax.swing.JOptionPane.showOptionDialog(null, msg, ru ? "Аддон Prominence II — нужна Java 17+" : "Prominence II addon — Java 17+ needed",
                        javax.swing.JOptionPane.DEFAULT_OPTION, javax.swing.JOptionPane.WARNING_MESSAGE, null, opts, opts[0]);
                if (r != 0 && r != 1) break;
                try {
                    java.awt.Desktop.getDesktop().browse(new java.net.URI(r == 0 ? ADOPTIUM : PRISM_JAVA));
                } catch (Exception e) {
                    msg = msg + "\n\n" + (r == 0 ? ADOPTIUM : PRISM_JAVA);
                }
            }
        } catch (Throwable t) {
            System.err.println(msg + "\n" + ADOPTIUM + "\n" + PRISM_JAVA);
        }
    }

    static int major(String v) {
        try {
            String[] p = v.split("[._\\-+\"]");
            int a = Integer.parseInt(p[0].length() == 0 && p.length > 1 ? p[1] : p[0]);
            return a == 1 && p.length > 1 ? Integer.parseInt(p[1]) : a;
        } catch (Exception e) {
            return 0;
        }
    }

    /** a java(w) of version 17+, by the "release" file of its Java home (no process started), or null */
    static String findJava() {
        boolean win = System.getProperty("os.name", "").toLowerCase().contains("win");
        List<File> homes = new ArrayList<File>();
        List<File> prisms = new ArrayList<File>();
        String home = System.getProperty("user.home", "");
        if (win) {
            add(prisms, System.getenv("APPDATA"), "PrismLauncher");
            add(prisms, System.getenv("LOCALAPPDATA"), "Programs" + File.separator + "PrismLauncher");
            prisms.add(new File(home, "scoop" + File.separator + "persist" + File.separator + "prismlauncher"));
            for (File r : File.listRoots()) {
                String d = r.getPath().toUpperCase();
                if (d.startsWith("A:") || d.startsWith("B:")) continue;
                prisms.add(new File(r, "PrismLauncher"));
                prisms.add(new File(r, "Games" + File.separator + "PrismLauncher"));
            }
        } else {
            prisms.add(new File(home, ".local/share/PrismLauncher"));
            prisms.add(new File(home, ".var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher"));
            prisms.add(new File(home, "Library/Application Support/PrismLauncher"));
        }
        try { // the jar lies inside a Prism folder (an instance)
            for (File f = new File(Boot.class.getProtectionDomain().getCodeSource().getLocation().toURI()).getParentFile(); f != null; f = f.getParentFile()) prisms.add(f);
        } catch (Exception ignored) {
        }
        for (File p : prisms) {
            File cfg = new File(p, "prismlauncher.cfg");
            if (!cfg.isFile()) continue;
            String jp = cfgValue(cfg, "JavaPath");
            if (jp != null && !jp.isEmpty()) homes.add(new File(jp).getAbsoluteFile().getParentFile().getParentFile());
            for (String r : new String[] {"java-runtime-delta", "java-runtime-gamma", "java-runtime-beta"}) homes.add(new File(p, "java" + File.separator + r));
            File[] all = new File(p, "java").listFiles();
            if (all != null) for (File f : all) homes.add(f);
        }
        String jh = System.getenv("JAVA_HOME");
        if (jh != null && !jh.isEmpty()) homes.add(new File(jh));
        String path = System.getenv("PATH");
        if (path != null) for (String d : path.split(File.pathSeparator)) if (!d.isEmpty()) homes.add(new File(d).getParentFile());
        if (win) {
            for (String base : new String[] {System.getenv("ProgramFiles"), System.getenv("ProgramFiles(x86)")}) {
                if (base == null) continue;
                for (String vendor : new String[] {"Java", "Eclipse Adoptium", "Microsoft", "Zulu", "BellSoft", "Amazon Corretto"}) {
                    File[] fs = new File(base, vendor).listFiles();
                    if (fs != null) for (File f : fs) homes.add(f);
                }
            }
        } else {
            for (String base : new String[] {"/usr/lib/jvm", "/Library/Java/JavaVirtualMachines"}) {
                File[] fs = new File(base).listFiles();
                if (fs != null) for (File f : fs) {
                    homes.add(f);
                    homes.add(new File(f, "Contents/Home"));
                }
            }
        }
        for (File h : homes) {
            if (h == null) continue;
            File exe = new File(h, "bin" + File.separator + (win ? "javaw.exe" : "java"));
            if (exe.isFile() && major(releaseVersion(h)) >= 17) return exe.getPath();
        }
        return null;
    }

    private static void add(List<File> l, String base, String more) {
        if (base != null && !base.isEmpty()) l.add(new File(base, more));
    }

    private static String releaseVersion(File home) {
        Properties p = new Properties();
        try {
            FileInputStream in = new FileInputStream(new File(home, "release"));
            try {
                p.load(in);
            } finally {
                in.close();
            }
        } catch (Exception e) {
            return "0";
        }
        return p.getProperty("JAVA_VERSION", "0").replace("\"", "");
    }

    private static String cfgValue(File cfg, String key) {
        try {
            BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(cfg), Charset.forName("UTF-8")));
            try {
                for (String line; (line = r.readLine()) != null; ) {
                    if (line.startsWith(key + "=")) {
                        String v = line.substring(key.length() + 1).trim();
                        return v.startsWith("\"") && v.endsWith("\"") && v.length() > 1 ? v.substring(1, v.length() - 1) : v;
                    }
                }
            } finally {
                r.close();
            }
        } catch (Exception ignored) {
        }
        return null;
    }
}
