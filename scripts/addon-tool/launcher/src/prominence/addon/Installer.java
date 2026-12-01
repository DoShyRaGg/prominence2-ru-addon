package prominence.addon;

import java.awt.BorderLayout;
import java.awt.Desktop;
import java.awt.FlowLayout;
import java.awt.GraphicsEnvironment;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.TimeUnit;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextArea;
import javax.swing.ListSelectionModel;
import javax.swing.SwingUtilities;
import javax.swing.SwingWorker;
import javax.swing.UIManager;
import javax.swing.table.AbstractTableModel;

/**
 * The installer: what prominence-addon.jar does when it is opened by a double click (not from Prism). It finds Prism and
 * its Prominence II instances, copies itself into the chosen one and sets the pre-launch command in instance.cfg; it
 * also removes the addon again. Without a window (tests, terminals):
 *   --list [--prism=<folder>]          Prism folders and instances found
 *   --install=<instance folder> [--yes]   install (--yes: accept the warnings: other pack version, other command)
 *   --remove=<instance folder>         uninstall
 * Prism must be closed for --install / --remove (it writes instance.cfg back from memory); --ignore-running skips that.
 */
final class Installer {
    static final String GR_URL = "https://www.curseforge.com/minecraft/customization/tacz-gunpowder-revolution-great-war-gunpack/files/9078257";
    static final String STATE = "prominence-addon-installer.properties";
    static final boolean RU = Locale.getDefault().getLanguage().equals("ru");

    private Installer() {
    }

    static String t(String ru, String en) {
        return RU ? ru : en;
    }

    /** true when this run is the installer: a flag of its own, or a double click (not Prism, no arguments, a screen) */
    static boolean handles(String[] args) {
        for (String a : args) {
            if (a.equals("--list") || a.equals("--install-gui") || a.startsWith("--install=") || a.startsWith("--remove=")) return true;
        }
        if (args.length > 0 || System.getenv("INST_MC_DIR") != null || System.getenv("INST_ID") != null) return false;
        try {
            return !GraphicsEnvironment.isHeadless();
        } catch (Throwable t) {
            return false;
        }
    }

    static int main(String[] args) {
        List<Path> extra = new ArrayList<>();
        String install = null, remove = null;
        boolean list = false, yes = false, ignoreRunning = false, cli = false;
        for (String a : args) {
            if (a.startsWith("--prism=")) extra.add(Path.of(a.substring(8)));
            else if (a.startsWith("--install=")) install = a.substring(10);
            else if (a.startsWith("--remove=")) remove = a.substring(9);
            else if (a.equals("--list")) list = true;
            else if (a.equals("--yes")) yes = true;
            else if (a.equals("--ignore-running")) ignoreRunning = true;
        }
        cli = list || install != null || remove != null;
        if (!cli) {
            SwingUtilities.invokeLater(() -> new Window(extra).show());
            return -1; // the window keeps the program running
        }
        System.setOut(new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out), true, StandardCharsets.UTF_8));
        try {
            if (list) {
                for (Path p : Prism.find(extra, self())) {
                    System.out.println("prism " + p + "  (instances: " + Prism.instancesDir(p) + ")");
                    for (Prism.Instance i : Prism.instances(p)) {
                        System.out.println("  " + (i.prominence() ? "* " : "  ") + i.name() + " | " + i.version() + " | " + i.source()
                                + " | " + status(i) + " | " + i.dir());
                    }
                }
                return 0;
            }
            Path dir = Path.of(install != null ? install : remove).toAbsolutePath().normalize();
            if (!Files.isRegularFile(dir.resolve("instance.cfg"))) throw new IOException("no instance.cfg in " + dir);
            Prism.Instance in = Prism.instance(Prism.dataDir(dir), dir);
            if (!ignoreRunning && Prism.running()) throw new IOException("Prism is running: close it first");
            if (install != null) {
                if (!yes && !in.baseVersion()) throw new IOException("pack version '" + in.version() + "' is not " + Prism.BASE_VERSION + " (--yes to install anyway)");
                if (!yes && in.foreign()) throw new IOException("the instance has its own pre-launch command: " + in.preLaunch() + " (--yes to replace it)");
                install(in);
                System.out.println("installed into " + in.mc());
            } else {
                System.out.println(uninstall(in, System.out::println));
            }
            return 0;
        } catch (Exception e) {
            System.out.println("ERROR " + e.getMessage());
            return 1;
        }
    }

    static String status(Prism.Instance i) {
        if (i.ours()) return t("установлен", "installed");
        if (i.foreign()) return t("своя команда запуска", "own pre-launch command");
        return t("нет", "not installed");
    }

    /** the running jar, or null when run from classes */
    static Path self() {
        try {
            Path p = Path.of(Installer.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            return Files.isRegularFile(p) ? p : null;
        } catch (Exception e) {
            return null;
        }
    }

    static void install(Prism.Instance in) throws IOException {
        Path me = self();
        if (me == null) throw new IOException(t("не найден сам jar установщика", "the installer jar itself is not found"));
        Path cfg = in.dir().resolve("instance.cfg");
        Files.copy(cfg, in.dir().resolve("instance.cfg.prominence-backup"), StandardCopyOption.REPLACE_EXISTING);
        if (!in.ours()) { // what to put back on uninstall
            Properties p = new Properties();
            for (String k : new String[] {"OverrideCommands", "PreLaunchCommand"}) {
                String raw = Prism.raw(cfg, k);
                if (raw != null) p.setProperty(k, raw);
            }
            try (OutputStream o = Files.newOutputStream(in.dir().resolve(STATE))) {
                p.store(o, "Prominence II addon installer: the instance settings before the addon (restored on uninstall)");
            }
        }
        Files.createDirectories(in.mc());
        Path target = in.mc().resolve("prominence-addon.jar");
        if (!Files.exists(target) || !Files.isSameFile(me, target)) Files.copy(me, target, StandardCopyOption.REPLACE_EXISTING);
        if (!in.ours()) {
            Map<String, String> v = new LinkedHashMap<>();
            v.put("OverrideCommands", "true");
            v.put("PreLaunchCommand", Prism.quote(Prism.COMMAND));
            Prism.setRaw(cfg, v);
        }
        log(in.mc(), "installed launcher " + Launcher.VERSION + " into " + in.dir() + (in.ours() ? " (update)" : ""));
    }

    /** rolls the addon back (core --uninstall), restores instance.cfg, deletes the launcher; returns what to tell */
    static String uninstall(Prism.Instance in, java.util.function.Consumer<String> progress) throws IOException {
        Path core = in.mc().resolve("prominence-addon").resolve("addon-core.jar");
        if (Files.exists(core)) {
            progress.accept(t("Откатываю изменения аддона…", "Rolling the addon's changes back…"));
            Files.createDirectories(in.mc().resolve("logs"));
            try {
                Process p = new ProcessBuilder(Launcher.javaExe(), "-jar", core.toString(), in.mc().toString(), "--uninstall")
                        .directory(in.mc().toFile()).redirectErrorStream(true)
                        .redirectOutput(ProcessBuilder.Redirect.appendTo(in.mc().resolve("logs").resolve("prominence-addon-core.log").toFile()))
                        .start();
                if (!p.waitFor(10, TimeUnit.MINUTES)) {
                    p.destroyForcibly();
                    throw new IOException(t("откат не закончился за 10 минут", "the rollback did not finish in 10 minutes"));
                }
                if (p.exitValue() != 0) throw new IOException(t("откат завершился с ошибкой, см. ", "the rollback failed, see ")
                        + in.mc().resolve("logs").resolve("prominence-addon-core.log"));
            } catch (InterruptedException e) {
                throw new IOException(e);
            }
        }
        Path cfg = in.dir().resolve("instance.cfg");
        Path state = in.dir().resolve(STATE);
        if (in.ours()) {
            Map<String, String> v = new LinkedHashMap<>();
            if (Files.exists(state)) {
                Properties p = new Properties();
                try (InputStream i = Files.newInputStream(state)) {
                    p.load(i);
                }
                v.put("OverrideCommands", p.getProperty("OverrideCommands"));
                v.put("PreLaunchCommand", p.getProperty("PreLaunchCommand"));
            } else {
                v.put("OverrideCommands", "false");
                v.put("PreLaunchCommand", "");
            }
            Prism.setRaw(cfg, v);
        }
        Files.deleteIfExists(state);
        Path jar = in.mc().resolve("prominence-addon.jar");
        String note = "";
        Path me = self();
        if (Files.exists(jar)) {
            if (me != null && Files.isSameFile(me, jar)) note = "\n" + t("Файл " + jar + " сейчас открыт — удалите его вручную.", "The file " + jar + " is in use: delete it by hand.");
            else Files.delete(jar);
        }
        log(in.mc(), "uninstalled from " + in.dir());
        return t("Аддон удалён из «" + in.name() + "». Бэкапы и снятые файлы остались в " + in.mc().resolve("prominence-addon") + ".",
                "The addon is removed from \"" + in.name() + "\". Backups and the removed files stay in " + in.mc().resolve("prominence-addon") + ".") + note;
    }

    static void log(Path mc, String msg) {
        try {
            Path log = mc.resolve("logs").resolve("prominence-addon.log");
            Files.createDirectories(log.getParent());
            Files.writeString(log, "[" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + "] [installer] " + msg + "\n",
                    StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException ignored) {
        }
    }

    /** the window */
    static final class Window {
        final List<Path> extra;
        final List<Prism.Instance> shown = new ArrayList<>();
        List<Prism.Instance> all = new ArrayList<>();
        List<Path> prisms = new ArrayList<>();
        final JFrame frame = new JFrame(t("Аддон Prominence II — установка", "Prominence II addon — installer") + " " + Launcher.VERSION);
        final JCheckBox showAll = new JCheckBox(t("Показать все инстансы", "Show all instances"));
        final JTextArea info = new JTextArea(4, 60);
        final JButton install = new JButton(t("Установить", "Install"));
        final JButton remove = new JButton(t("Удалить аддон", "Remove the addon"));
        final JButton tacz = new JButton(t("Открыть папку tacz", "Open the tacz folder"));
        final JButton gr = new JButton(t("Страница Gunpowder Revolution", "Gunpowder Revolution page"));
        final JButton pick = new JButton(t("Указать папку Prism…", "Choose the Prism folder…"));
        final Model model = new Model();
        final JTable table = new JTable(model);

        Window(List<Path> extra) {
            this.extra = new ArrayList<>(extra);
        }

        void show() {
            try {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
                SwingUtilities.updateComponentTreeUI(frame);
            } catch (Exception ignored) {
            }
            table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
            table.getSelectionModel().addListSelectionListener(e -> buttons());
            table.getColumnModel().getColumn(0).setPreferredWidth(260);
            table.getColumnModel().getColumn(4).setPreferredWidth(260);
            info.setEditable(false);
            info.setLineWrap(true);
            info.setWrapStyleWord(true);
            info.setOpaque(false);
            showAll.addActionListener(e -> fill());
            install.addActionListener(e -> doInstall());
            remove.addActionListener(e -> doRemove());
            tacz.addActionListener(e -> openTacz());
            gr.addActionListener(e -> browse(GR_URL));
            pick.addActionListener(e -> pickPrism());

            JPanel top = new JPanel(new BorderLayout());
            top.add(new JLabel(t("<html>Выберите инстанс Prominence II " + Prism.BASE_VERSION + " и нажмите «Установить». Prism должен быть закрыт.</html>",
                    "<html>Pick your Prominence II " + Prism.BASE_VERSION + " instance and press Install. Prism must be closed.</html>")), BorderLayout.CENTER);
            top.add(showAll, BorderLayout.EAST);
            JPanel buttons = new JPanel(new FlowLayout(FlowLayout.LEFT));
            for (JButton b : new JButton[] {install, remove, tacz, gr, pick}) buttons.add(b);
            JPanel bottom = new JPanel(new BorderLayout());
            bottom.add(buttons, BorderLayout.NORTH);
            bottom.add(info, BorderLayout.CENTER);
            JPanel root = new JPanel(new BorderLayout(8, 8));
            root.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));
            root.add(top, BorderLayout.NORTH);
            root.add(new JScrollPane(table), BorderLayout.CENTER);
            root.add(bottom, BorderLayout.SOUTH);
            frame.setContentPane(root);
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setSize(980, 460);
            frame.setLocationRelativeTo(null);
            reload();
            frame.setVisible(true);
        }

        void reload() {
            prisms = Prism.find(extra, self());
            all = new ArrayList<>();
            for (Path p : prisms) all.addAll(Prism.instances(p));
            fill();
        }

        void fill() {
            shown.clear();
            for (Prism.Instance i : all) if (showAll.isSelected() || i.prominence()) shown.add(i);
            model.fireTableDataChanged();
            if (shown.size() == 1) table.setRowSelectionInterval(0, 0);
            if (prisms.isEmpty()) {
                say(t("Prism не найден. Нажмите «Указать папку Prism…» и выберите папку, где лежат prismlauncher.cfg и instances.",
                        "Prism was not found. Press \"Choose the Prism folder…\" and pick the folder with prismlauncher.cfg and instances."));
            } else if (shown.isEmpty()) {
                say(t("В Prism (" + prisms + ") нет инстанса Prominence II. Установите его: Добавить инстанс → Modrinth или CurseForge → Prominence II " + Prism.BASE_VERSION + ", запустите один раз и закройте Prism.",
                        "Prism (" + prisms + ") has no Prominence II instance. Add it: Add Instance → Modrinth or CurseForge → Prominence II " + Prism.BASE_VERSION + ", start it once, close Prism."));
            } else {
                say(t("Prism: " + prisms, "Prism: " + prisms));
            }
            buttons();
        }

        Prism.Instance selected() {
            int r = table.getSelectedRow();
            return r < 0 || r >= shown.size() ? null : shown.get(r);
        }

        void buttons() {
            Prism.Instance i = selected();
            install.setEnabled(i != null);
            install.setText(i != null && i.ours() ? t("Обновить", "Update") : t("Установить", "Install"));
            remove.setEnabled(i != null && (i.ours() || Files.exists(i.mc().resolve("prominence-addon").resolve("addon-core.jar"))));
            tacz.setEnabled(i != null);
        }

        void say(String s) {
            info.setText(s);
        }

        boolean prismClosed() {
            if (!Prism.running()) return true;
            JOptionPane.showMessageDialog(frame, t("Prism запущен. Закройте Prism (и игру), затем нажмите ещё раз.",
                    "Prism is running. Close Prism (and the game), then press again."), frame.getTitle(), JOptionPane.WARNING_MESSAGE);
            return false;
        }

        boolean ask(String q) {
            return JOptionPane.showConfirmDialog(frame, q, frame.getTitle(), JOptionPane.YES_NO_OPTION, JOptionPane.WARNING_MESSAGE) == JOptionPane.YES_OPTION;
        }

        void doInstall() {
            Prism.Instance i = selected();
            if (i == null || !prismClosed()) return;
            if (!i.baseVersion() && !ask(t("Версия пака: «" + (i.version().isBlank() ? "не определена" : i.version()) + "». Аддон сделан для Prominence II " + Prism.BASE_VERSION
                            + ": на другой версии часть правок не применится, а что-то может работать неправильно. Установить всё равно?",
                    "Pack version: \"" + (i.version().isBlank() ? "unknown" : i.version()) + "\". The addon is made for Prominence II " + Prism.BASE_VERSION
                            + ": on another version some changes will not apply and something may not work right. Install anyway?"))) return;
            if (i.foreign() && !ask(t("У инстанса уже есть своя команда перед запуском:\n" + i.preLaunch() + "\nЗаменить её командой аддона? Старая вернётся при удалении аддона.",
                    "The instance already has a pre-launch command:\n" + i.preLaunch() + "\nReplace it with the addon's? The old one comes back when the addon is removed."))) return;
            try {
                boolean update = i.ours();
                install(i);
                reload();
                JOptionPane.showMessageDialog(frame, update
                        ? t("Лаунчер аддона в «" + i.name() + "» обновлён.", "The addon launcher in \"" + i.name() + "\" is updated.")
                        : t("Готово: аддон установлен в «" + i.name() + "».\n\nЗапустите Prism и игру. Первый запуск дольше обычного: скачивается около 100 модов (1–2 ГБ).\n"
                                + "Русский язык: Настройки → Язык, затем перезапустите игру.\n\nНеобязательно: ганпак Gunpowder Revolution скачивается вручную в папку tacz (кнопки внизу окна).",
                        "Done: the addon is installed into \"" + i.name() + "\".\n\nStart Prism and the game. The first start takes longer: about 100 mods (1–2 GB) are downloaded.\n"
                                + "For Russian: Options → Language, then restart the game.\n\nOptional: the Gunpowder Revolution gun pack is downloaded by hand into the tacz folder (buttons at the bottom)."),
                        frame.getTitle(), JOptionPane.INFORMATION_MESSAGE);
            } catch (Exception e) {
                error(e);
            }
        }

        void doRemove() {
            Prism.Instance i = selected();
            if (i == null || !prismClosed()) return;
            if (!ask(t("Удалить аддон из «" + i.name() + "»?\n\n• изменённые аддоном файлы вернутся из бэкапа, снятые моды — из mods-disabled;\n"
                            + "• файлы, которые ставил аддон, переедут в prominence-addon/uninstalled;\n• команда перед запуском вернётся прежней, prominence-addon.jar удалится.",
                    "Remove the addon from \"" + i.name() + "\"?\n\n• files the addon changed come back from the backup, removed mods from mods-disabled;\n"
                            + "• files the addon installed move to prominence-addon/uninstalled;\n• the pre-launch command goes back to what it was, prominence-addon.jar is deleted."))) return;
            for (JButton b : new JButton[] {install, remove, tacz, pick}) b.setEnabled(false);
            new SwingWorker<String, String>() {
                @Override
                protected String doInBackground() throws Exception {
                    return uninstall(i, this::publish);
                }

                @Override
                protected void process(List<String> chunks) {
                    say(chunks.get(chunks.size() - 1));
                }

                @Override
                protected void done() {
                    pick.setEnabled(true);
                    reload();
                    try {
                        JOptionPane.showMessageDialog(frame, get(), frame.getTitle(), JOptionPane.INFORMATION_MESSAGE);
                    } catch (Exception e) {
                        error(e.getCause() != null ? e.getCause() : e);
                    }
                }
            }.execute();
        }

        void openTacz() {
            Prism.Instance i = selected();
            if (i == null) return;
            try {
                Path d = i.mc().resolve("tacz");
                Files.createDirectories(d);
                Desktop.getDesktop().open(d.toFile());
            } catch (Exception e) {
                error(e);
            }
        }

        void browse(String url) {
            try {
                Desktop.getDesktop().browse(new URI(url));
            } catch (Exception e) {
                JOptionPane.showMessageDialog(frame, url, frame.getTitle(), JOptionPane.INFORMATION_MESSAGE);
            }
        }

        void pickPrism() {
            JFileChooser c = new JFileChooser();
            c.setFileSelectionMode(JFileChooser.DIRECTORIES_ONLY);
            c.setDialogTitle(t("Папка Prism (где prismlauncher.cfg и instances)", "The Prism folder (with prismlauncher.cfg and instances)"));
            if (c.showOpenDialog(frame) != JFileChooser.APPROVE_OPTION) return;
            Path p = c.getSelectedFile().toPath();
            if (Prism.dataDir(p) == null) {
                JOptionPane.showMessageDialog(frame, t("В этой папке нет prismlauncher.cfg: это не папка Prism.", "This folder has no prismlauncher.cfg: it is not the Prism folder."),
                        frame.getTitle(), JOptionPane.WARNING_MESSAGE);
                return;
            }
            extra.add(p);
            reload();
        }

        void error(Throwable e) {
            JOptionPane.showMessageDialog(frame, t("Не получилось: ", "Failed: ") + e.getMessage(), frame.getTitle(), JOptionPane.ERROR_MESSAGE);
        }

        final class Model extends AbstractTableModel {
            final String[] cols = {t("Инстанс", "Instance"), t("Версия пака", "Pack version"), t("Источник", "Source"), t("Аддон", "Addon"), "Prism"};

            @Override
            public int getRowCount() {
                return shown.size();
            }

            @Override
            public int getColumnCount() {
                return cols.length;
            }

            @Override
            public String getColumnName(int c) {
                return cols[c];
            }

            @Override
            public Object getValueAt(int r, int c) {
                Prism.Instance i = shown.get(r);
                return switch (c) {
                    case 0 -> i.name();
                    case 1 -> i.version().isBlank() ? "?" : i.version() + (i.baseVersion() ? "" : "  ⚠");
                    case 2 -> i.source();
                    case 3 -> status(i);
                    default -> i.prism().toString();
                };
            }
        }
    }
}
