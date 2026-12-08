package prominence.addon;

import static prominence.addon.Installer.t;

import com.formdev.flatlaf.FlatDarkLaf;
import com.formdev.flatlaf.FlatLaf;
import java.awt.BasicStroke;
import java.awt.BorderLayout;
import java.awt.CardLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Cursor;
import java.awt.Desktop;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Image;
import java.awt.Insets;
import java.awt.RenderingHints;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.image.BufferedImage;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.swing.BorderFactory;
import javax.swing.Box;
import javax.swing.BoxLayout;
import javax.swing.ButtonGroup;
import javax.swing.DefaultListModel;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JComponent;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JToggleButton;
import javax.swing.ListCellRenderer;
import javax.swing.ListSelectionModel;
import javax.swing.SwingConstants;
import javax.swing.SwingWorker;
import javax.swing.Timer;
import javax.swing.UIManager;
import javax.swing.border.EmptyBorder;

/** The installer window: FlatLaf dark theme, instances as cards, language by the system with a RU / EN switch. */
final class InstallerWindow {
    static final Color GOLD = new Color(0xe6b04f), GREEN = new Color(0x4fae6a), RED = new Color(0xe0605a),
            AMBER = new Color(0xe3a43c);

    final List<Path> extra;
    List<Path> prisms = new ArrayList<>();
    List<Prism.Instance> all = new ArrayList<>();
    final DefaultListModel<Prism.Instance> model = new DefaultListModel<>();
    final JList<Prism.Instance> list = new JList<>(model);
    final JFrame frame = new JFrame();
    final JLabel title = new JLabel("Prominence II");
    final JLabel subtitle = new JLabel();
    final JToggleButton ruBtn = new JToggleButton("RU"), enBtn = new JToggleButton("EN");
    final JLabel steps = new JLabel();
    final JLabel prismState = new JLabel();
    final JCheckBox showAll = new JCheckBox();
    final JLabel prismPath = new JLabel();
    final JButton pick = new JButton(), tacz = new JButton(), gr = new JButton();
    final JButton remove = new JButton(), install = new JButton();
    final JLabel status = new JLabel();
    final JLabel emptyText = new JLabel();
    final JLabel profileLabel = new JLabel(), profileHint = new JLabel();
    final javax.swing.JRadioButton fullBtn = new javax.swing.JRadioButton(), liteBtn = new javax.swing.JRadioButton();
    /** the instance whose profile the radio buttons show (they follow the selection, not every refresh) */
    Path profileFor;
    final JButton emptyPick = new JButton();
    final CardLayout centerCards = new CardLayout();
    final JPanel center = new JPanel(centerCards);
    int hoverRow = -1;
    boolean prismRunning;
    boolean busy;

    InstallerWindow(List<Path> extra) {
        this.extra = new ArrayList<>(extra);
    }

    static void setupLaf() {
        FlatLaf.setGlobalExtraDefaults(Map.of("@accentColor", "#4fae6a"));
        FlatDarkLaf.setup();
        UIManager.put("Button.arc", 10);
        UIManager.put("Component.arc", 10);
        UIManager.put("ScrollBar.thumbArc", 999);
        UIManager.put("ScrollBar.thumbInsets", new Insets(2, 2, 2, 2));
        UIManager.put("ScrollBar.width", 10);
        UIManager.put("TitlePane.unifiedBackground", true);
    }

    static Color c(String key) {
        return UIManager.getColor(key);
    }

    // ------------------------------------------------------------------ layout

    void show(String snapshot) {
        // the look is set up by Installer.main before the components are made
        frame.setIconImage(icon());
        JPanel root = new JPanel(new BorderLayout(0, 14));
        root.setBorder(new EmptyBorder(16, 22, 12, 22));

        title.putClientProperty("FlatLaf.styleClass", "h1");
        title.setForeground(GOLD);
        subtitle.setForeground(c("Label.disabledForeground"));
        JPanel titles = new JPanel();
        titles.setOpaque(false);
        titles.setLayout(new BoxLayout(titles, BoxLayout.Y_AXIS));
        titles.add(title);
        titles.add(Box.createVerticalStrut(2));
        titles.add(subtitle);
        JPanel head = new JPanel(new BorderLayout());
        head.setOpaque(false);
        head.add(titles, BorderLayout.WEST);
        ButtonGroup g = new ButtonGroup();
        JPanel lang = new JPanel(new FlowLayout(FlowLayout.RIGHT, 2, 0));
        lang.setOpaque(false);
        for (JToggleButton b : new JToggleButton[] {ruBtn, enBtn}) {
            b.putClientProperty("JButton.buttonType", "toolBarButton");
            b.setFocusable(false);
            g.add(b);
            lang.add(b);
        }
        ruBtn.addActionListener(e -> language(true));
        enBtn.addActionListener(e -> language(false));
        head.add(lang, BorderLayout.EAST);
        JPanel stepBar = new JPanel(new BorderLayout());
        stepBar.setOpaque(false);
        stepBar.setBorder(new EmptyBorder(12, 0, 0, 0));
        steps.setForeground(c("Label.disabledForeground"));
        prismState.putClientProperty("FlatLaf.styleClass", "semibold");
        stepBar.add(steps, BorderLayout.WEST);
        stepBar.add(prismState, BorderLayout.EAST);
        head.add(stepBar, BorderLayout.SOUTH);
        root.add(head, BorderLayout.NORTH);

        list.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        list.setCellRenderer(new Cell());
        list.setFixedCellHeight(76);
        list.addListSelectionListener(e -> buttons());
        list.addMouseMotionListener(new MouseAdapter() {
            @Override
            public void mouseMoved(MouseEvent e) {
                int r = list.locationToIndex(e.getPoint());
                r = r >= 0 && list.getCellBounds(r, r).contains(e.getPoint()) ? r : -1;
                if (r != hoverRow) {
                    hoverRow = r;
                    list.repaint();
                }
            }
        });
        list.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseExited(MouseEvent e) {
                hoverRow = -1;
                list.repaint();
            }

            @Override
            public void mouseClicked(MouseEvent e) {
                if (e.getClickCount() == 2 && install.isEnabled()) doInstall();
            }
        });
        JScrollPane scroll = new JScrollPane(list);
        scroll.setBorder(BorderFactory.createLineBorder(c("Component.borderColor"))); // no focus ring around the whole list
        JPanel empty = new JPanel(new GridBagLayout());
        empty.setBorder(BorderFactory.createLineBorder(c("Component.borderColor")));
        GridBagConstraints gc = new GridBagConstraints();
        gc.gridx = 0;
        gc.insets = new Insets(6, 30, 6, 30);
        emptyText.setHorizontalAlignment(SwingConstants.CENTER);
        empty.add(emptyText, gc);
        empty.add(emptyPick, gc);
        emptyPick.addActionListener(e -> pickPrism());
        center.setOpaque(false);
        center.add(scroll, "list");
        center.add(empty, "empty");

        JPanel under = new JPanel(new BorderLayout());
        under.setOpaque(false);
        under.setBorder(new EmptyBorder(6, 0, 0, 0));
        showAll.addActionListener(e -> fill());
        under.add(showAll, BorderLayout.WEST);
        JPanel where = new JPanel(new FlowLayout(FlowLayout.RIGHT, 6, 0));
        where.setOpaque(false);
        prismPath.setForeground(c("Label.disabledForeground"));
        where.add(prismPath);
        where.add(pick);
        link(pick);
        pick.addActionListener(e -> pickPrism());
        under.add(where, BorderLayout.EAST);
        JPanel middle = new JPanel(new BorderLayout());
        middle.setOpaque(false);
        middle.add(center, BorderLayout.CENTER);
        middle.add(under, BorderLayout.SOUTH);
        root.add(middle, BorderLayout.CENTER);

        JPanel links = new JPanel(new FlowLayout(FlowLayout.LEFT, 0, 0));
        links.setOpaque(false);
        link(tacz);
        link(gr);
        links.add(tacz);
        links.add(gr);
        tacz.addActionListener(e -> openTacz());
        gr.addActionListener(e -> browse(Installer.GR_URL));
        install.putClientProperty("FlatLaf.style", "font: bold +1; minimumWidth: 150; margin: 6,20,6,20");
        remove.putClientProperty("FlatLaf.style", "foreground: #e0605a; borderColor: #e0605a; focusedBorderColor: #e0605a; margin: 6,16,6,16");
        frame.getRootPane().setDefaultButton(install);
        JPanel mainButtons = new JPanel(new FlowLayout(FlowLayout.RIGHT, 10, 0));
        mainButtons.setOpaque(false);
        mainButtons.add(remove);
        mainButtons.add(install);
        remove.addActionListener(e -> doRemove());
        install.addActionListener(e -> doInstall());
        ButtonGroup pg = new ButtonGroup();
        pg.add(fullBtn);
        pg.add(liteBtn);
        fullBtn.setSelected(true);
        fullBtn.addActionListener(e -> buttons());
        liteBtn.addActionListener(e -> buttons());
        profileHint.setForeground(c("Label.disabledForeground"));
        JPanel profileRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 0));
        profileRow.setOpaque(false);
        profileRow.add(profileLabel);
        profileRow.add(fullBtn);
        profileRow.add(liteBtn);
        profileRow.add(profileHint);
        JPanel actions = new JPanel(new BorderLayout());
        actions.setOpaque(false);
        actions.add(links, BorderLayout.WEST);
        actions.add(mainButtons, BorderLayout.EAST);
        JPanel statusLine = new JPanel(new BorderLayout());
        statusLine.setOpaque(false);
        statusLine.setBorder(BorderFactory.createCompoundBorder(BorderFactory.createMatteBorder(1, 0, 0, 0, c("Component.borderColor")),
                new EmptyBorder(8, 0, 0, 0)));
        status.setForeground(c("Label.disabledForeground"));
        statusLine.add(status, BorderLayout.CENTER);
        JPanel bottom = new JPanel(new BorderLayout(0, 10));
        bottom.setOpaque(false);
        bottom.add(profileRow, BorderLayout.NORTH);
        bottom.add(actions, BorderLayout.CENTER);
        bottom.add(statusLine, BorderLayout.SOUTH);
        root.add(bottom, BorderLayout.SOUTH);

        frame.setContentPane(root);
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setMinimumSize(new Dimension(780, 480));
        frame.setSize(940, 600);
        frame.setLocationRelativeTo(null);
        (Installer.ru ? ruBtn : enBtn).setSelected(true);
        texts();
        reload();
        frame.setVisible(true);
        new Timer(2500, e -> watchPrism()).start();
        watchPrism();
        if (snapshot != null && list.getSelectedIndex() < 0 && !model.isEmpty()) list.setSelectedIndex(model.size() - 1);
        if (snapshot != null) new Timer(1500, e -> {
            try {
                java.awt.Container cp = frame.getRootPane();
                BufferedImage img = new BufferedImage(cp.getWidth(), cp.getHeight(), BufferedImage.TYPE_INT_RGB);
                Graphics2D sg = img.createGraphics();
                cp.printAll(sg);
                sg.dispose();
                javax.imageio.ImageIO.write(img, "png", new java.io.File(snapshot));
            } catch (Exception ex) {
                ex.printStackTrace();
            }
            System.exit(0);
        }).start();
    }

    static void link(JButton b) {
        b.putClientProperty("JButton.buttonType", "borderless");
        b.setForeground(GOLD);
        b.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
    }

    void language(boolean ru) {
        Installer.ru = ru;
        texts();
        fill();
    }

    void texts() {
        frame.setTitle(t("Аддон Prominence II — установка", "Prominence II addon — installer") + " " + Launcher.VERSION);
        subtitle.setText(t("Русский перевод и исправления для Prominence II " + Prism.BASE_VERSION + "  ·  установщик " + Launcher.VERSION,
                "Russian translation and fixes for Prominence II " + Prism.BASE_VERSION + "  ·  installer " + Launcher.VERSION));
        steps.setText("<html>" + step(1, t("Закройте Prism", "Close Prism")) + step(2, t("Выберите инстанс", "Pick the instance"))
                + step(3, t("Нажмите «Установить»", "Press Install")) + "</html>");
        showAll.setText(t("Показать все инстансы", "Show all instances"));
        pick.setText(t("Указать папку Prism…", "Choose the Prism folder…"));
        emptyPick.setText(pick.getText());
        tacz.setText(t("Открыть папку tacz", "Open the tacz folder"));
        gr.setText(t("Страница Gunpowder Revolution ↗", "Gunpowder Revolution page ↗"));
        remove.setText(t("Удалить аддон", "Remove the addon"));
        profileLabel.setText(t("Профиль:", "Profile:"));
        fullBtn.setText(t("Полный", "Full"));
        liteBtn.setText(t("Lite — для обычных серверов", "Lite — for ordinary servers"));
        fullBtn.setToolTipText(t("Весь аддон: перевод, исправления, ~100 модов, свой контент и баланс. Только для одиночной игры и серверов с этим же аддоном.",
                "The whole addon: translation, fixes, ~100 mods, own content and balance. Single player and servers with the same addon only."));
        liteBtn.setToolTipText(t("Перевод и клиентские моды: с ним можно заходить на обычные серверы Prominence II без аддона.",
                "Translation and client mods: joins ordinary Prominence II servers that have no addon."));
        prismLabel();
        buttons();
    }

    // ------------------------------------------------------------------ data

    void reload() {
        prisms = Prism.find(extra, Installer.self());
        all = new ArrayList<>();
        for (Path p : prisms) all.addAll(Prism.instances(p));
        fill();
    }

    void fill() {
        Prism.Instance keep = list.getSelectedValue();
        model.clear();
        for (Prism.Instance i : all) if (showAll.isSelected() || i.prominence()) model.addElement(i);
        int sel = -1;
        for (int r = 0; r < model.size(); r++) if (keep != null && model.get(r).dir().equals(keep.dir())) sel = r;
        if (sel < 0 && model.size() == 1) sel = 0;
        if (sel >= 0) list.setSelectedIndex(sel);
        prismPath.setText(prisms.isEmpty() ? t("Prism не найден", "Prism not found")
                : "Prism: " + String.join(", ", prisms.stream().map(Path::toString).toList()));
        if (prisms.isEmpty()) {
            emptyText.setText(html(t("Prism не найден.<br>Укажите папку, где лежат <b>prismlauncher.cfg</b> и <b>instances</b>.",
                    "Prism was not found.<br>Choose the folder with <b>prismlauncher.cfg</b> and <b>instances</b>.")));
            emptyPick.setVisible(true);
            centerCards.show(center, "empty");
        } else if (model.isEmpty()) {
            emptyText.setText(html(t("В Prism нет инстанса Prominence II.<br>Добавьте его: Add Instance → Modrinth или CurseForge → Prominence II "
                            + Prism.BASE_VERSION + ",<br>запустите один раз, закройте Prism и вернитесь сюда.",
                    "Prism has no Prominence II instance.<br>Add it: Add Instance → Modrinth or CurseForge → Prominence II "
                            + Prism.BASE_VERSION + ",<br>start it once, close Prism and come back here.")));
            emptyPick.setVisible(false);
            centerCards.show(center, "empty");
        } else {
            centerCards.show(center, "list");
        }
        if (!busy) say(model.isEmpty() ? "" : t("Найдено инстансов: " + model.size() + ". Двойной щелчок по карточке — установить.",
                "Instances found: " + model.size() + ". Double-click a card to install."));
        list.repaint();
        buttons();
    }

    void buttons() {
        Prism.Instance i = list.getSelectedValue();
        if (i != null && !i.dir().equals(profileFor)) { // show the selected instance's profile
            profileFor = i.dir();
            (Installer.profile(i.mc()).equals("lite") ? liteBtn : fullBtn).setSelected(true);
        }
        boolean lite = liteBtn.isSelected();
        profileHint.setText(lite ? t("перевод и клиентские моды, ~30 модов", "translation and client mods, ~30 mods")
                : t("весь аддон, ~100 модов", "the whole addon, ~100 mods"));
        fullBtn.setEnabled(!busy);
        liteBtn.setEnabled(!busy);
        install.setText(i != null && i.ours() ? t("Обновить", "Update") : t("Установить", "Install"));
        install.setEnabled(i != null && !busy);
        remove.setEnabled(i != null && !busy && (i.ours() || Files.exists(i.mc().resolve("prominence-addon").resolve("addon-core.jar"))));
        tacz.setEnabled(i != null && !lite); // the gun packs belong to the full profile
        gr.setEnabled(!lite);
        pick.setEnabled(!busy);
    }

    void watchPrism() {
        new SwingWorker<Boolean, Void>() {
            @Override
            protected Boolean doInBackground() {
                return Prism.running();
            }

            @Override
            protected void done() {
                try {
                    prismRunning = get();
                } catch (Exception ignored) {
                }
                prismLabel();
            }
        }.execute();
    }

    void prismLabel() {
        prismState.setForeground(prismRunning ? RED : GREEN);
        prismState.setText(prismRunning ? t("●  Prism запущен — закройте его", "●  Prism is running — close it") : t("●  Prism закрыт", "●  Prism is closed"));
    }

    void say(String s) {
        status.setText(s);
    }

    static String version(String v) {
        Matcher m = Pattern.compile("\\d+(?:\\.\\d+)+").matcher(v);
        String last = null;
        while (m.find()) last = m.group();
        return last == null ? "?" : last;
    }

    static String step(int n, String text) {
        return "<b style='color:#e6b04f'>" + n + "</b>&nbsp;&nbsp;" + text + "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;";
    }

    static String html(String s) {
        return "<html><div style='text-align:center'>" + s + "</div></html>";
    }

    // ------------------------------------------------------------------ actions

    boolean prismClosed() {
        if (!Prism.running()) return true;
        prismRunning = true;
        prismLabel();
        message(t("Prism запущен. Закройте Prism (и игру), затем нажмите ещё раз.", "Prism is running. Close Prism (and the game), then press again."),
                JOptionPane.WARNING_MESSAGE);
        return false;
    }

    boolean ask(String q) {
        Object[] opts = {t("Да", "Yes"), t("Отмена", "Cancel")};
        return JOptionPane.showOptionDialog(frame, q, frame.getTitle(), JOptionPane.YES_NO_OPTION, JOptionPane.WARNING_MESSAGE, null, opts, opts[1]) == 0;
    }

    void message(String s, int type) {
        JOptionPane.showMessageDialog(frame, s, frame.getTitle(), type);
    }

    void doInstall() {
        Prism.Instance i = list.getSelectedValue();
        if (i == null || !prismClosed()) return;
        String v = version(i.version());
        if (!i.baseVersion() && !ask(t("Версия пака: " + (v.equals("?") ? "не определена" : v) + ". Аддон сделан для Prominence II " + Prism.BASE_VERSION
                        + ":\nна другой версии часть правок не применится, а что-то может работать неправильно.\n\nУстановить всё равно?",
                "Pack version: " + (v.equals("?") ? "unknown" : v) + ". The addon is made for Prominence II " + Prism.BASE_VERSION
                        + ":\non another version some changes will not apply and something may not work right.\n\nInstall anyway?"))) return;
        if (i.foreign() && !ask(t("У инстанса уже есть своя команда перед запуском:\n" + i.preLaunch() + "\n\nЗаменить её командой аддона? Старая вернётся при удалении аддона.",
                "The instance already has a pre-launch command:\n" + i.preLaunch() + "\n\nReplace it with the addon's? The old one comes back when the addon is removed."))) return;
        String profile = liteBtn.isSelected() ? "lite" : "full";
        try {
            boolean update = i.ours();
            String was = Installer.profile(i.mc());
            Installer.install(i, profile);
            reload();
            say((update ? t("Лаунчер обновлён: ", "Launcher updated: ") : t("Установлено: ", "Installed: ")) + i.name() + " (" + profile + ")");
            String switched = profile.equals(was) || !update ? "" : profile.equals("lite")
                    ? t("\n\nПрофиль переключён на Lite. При следующем запуске аддон уберёт свой контент и моды, которых нет на обычных\n"
                            + "серверах, и вернёт файлы квестов и навыков к оригиналу. Миры, где использовался контент полного профиля,\nв Lite не открывайте.",
                    "\n\nThe profile is now Lite. On the next start the addon removes its content and the mods ordinary servers do not have,\n"
                            + "and puts the quest and skill files back to the original. Do not open worlds that used the full profile's content in Lite.")
                    : t("\n\nПрофиль переключён на полный: всё нужное скачается при следующем запуске.",
                    "\n\nThe profile is now Full: everything it needs is downloaded on the next start.");
            if (!update && profile.equals("lite")) {
                message(t("Готово: аддон (Lite) установлен в «" + i.name() + "».\n\nЗапустите Prism и игру. Первый запуск чуть дольше: скачивается около 30 модов.\n\n"
                                + "С Lite можно заходить на обычные серверы Prominence II " + Prism.BASE_VERSION + ".\n\nРусский язык: Настройки → Язык, затем перезапустите игру.",
                        "Done: the addon (Lite) is installed into \"" + i.name() + "\".\n\nStart Prism and the game. The first start takes a bit longer: about 30 mods are downloaded.\n\n"
                                + "With Lite you can join ordinary Prominence II " + Prism.BASE_VERSION + " servers.\n\nFor Russian: Options → Language, then restart the game."),
                        JOptionPane.INFORMATION_MESSAGE);
                return;
            }
            message(update
                    ? t("Лаунчер аддона в «" + i.name() + "» обновлён.", "The addon launcher in \"" + i.name() + "\" is updated.") + switched
                    : t("Готово: аддон установлен в «" + i.name() + "».\n\nЗапустите Prism и игру. Первый запуск дольше обычного:\nскачивается около 100 модов (1–2 ГБ).\n\n"
                            + "Русский язык: Настройки → Язык, затем перезапустите игру.\n\nНеобязательно: ганпак Gunpowder Revolution скачивается вручную\nв папку tacz (ссылки внизу окна).",
                    "Done: the addon is installed into \"" + i.name() + "\".\n\nStart Prism and the game. The first start takes longer:\nabout 100 mods (1–2 GB) are downloaded.\n\n"
                            + "For Russian: Options → Language, then restart the game.\n\nOptional: the Gunpowder Revolution gun pack is downloaded by hand\ninto the tacz folder (links at the bottom)."),
                    JOptionPane.INFORMATION_MESSAGE);
        } catch (Exception e) {
            error(e);
        }
    }

    void doRemove() {
        Prism.Instance i = list.getSelectedValue();
        if (i == null || !prismClosed()) return;
        if (!ask(t("Удалить аддон из «" + i.name() + "»?\n\n• изменённые аддоном файлы вернутся из бэкапа, снятые моды — из mods-disabled;\n"
                        + "• файлы, которые ставил аддон, переедут в prominence-addon/uninstalled;\n• команда перед запуском вернётся прежней, prominence-addon.jar удалится.",
                "Remove the addon from \"" + i.name() + "\"?\n\n• files the addon changed come back from the backup, removed mods from mods-disabled;\n"
                        + "• files the addon installed move to prominence-addon/uninstalled;\n• the pre-launch command goes back to what it was, prominence-addon.jar is deleted."))) return;
        busy = true;
        buttons();
        new SwingWorker<String, String>() {
            @Override
            protected String doInBackground() throws Exception {
                return Installer.uninstall(i, this::publish);
            }

            @Override
            protected void process(List<String> chunks) {
                say(chunks.get(chunks.size() - 1));
            }

            @Override
            protected void done() {
                busy = false;
                reload();
                try {
                    String r = get();
                    say(t("Удалено: ", "Removed: ") + i.name());
                    message(r, JOptionPane.INFORMATION_MESSAGE);
                } catch (Exception e) {
                    error(e.getCause() != null ? e.getCause() : e);
                }
            }
        }.execute();
    }

    void openTacz() {
        Prism.Instance i = list.getSelectedValue();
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
            message(url, JOptionPane.INFORMATION_MESSAGE);
        }
    }

    void pickPrism() {
        JFileChooser fc = new JFileChooser();
        fc.setFileSelectionMode(JFileChooser.DIRECTORIES_ONLY);
        fc.setDialogTitle(t("Папка Prism (где prismlauncher.cfg и instances)", "The Prism folder (with prismlauncher.cfg and instances)"));
        if (fc.showOpenDialog(frame) != JFileChooser.APPROVE_OPTION) return;
        Path p = fc.getSelectedFile().toPath();
        if (Prism.dataDir(p) == null) {
            message(t("В этой папке нет prismlauncher.cfg: это не папка Prism.", "This folder has no prismlauncher.cfg: it is not the Prism folder."), JOptionPane.WARNING_MESSAGE);
            return;
        }
        extra.add(p);
        reload();
    }

    void error(Throwable e) {
        say(t("Ошибка: ", "Error: ") + e.getMessage());
        message(t("Не получилось: ", "Failed: ") + e.getMessage(), JOptionPane.ERROR_MESSAGE);
    }

    static Image icon() {
        BufferedImage img = new BufferedImage(64, 64, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = img.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
        g.setColor(new Color(0x2c3036));
        g.fillRoundRect(0, 0, 64, 64, 16, 16);
        g.setColor(GOLD);
        g.setStroke(new BasicStroke(3));
        g.drawRoundRect(3, 3, 57, 57, 13, 13);
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 40));
        FontMetrics m = g.getFontMetrics();
        g.drawString("P", (64 - m.stringWidth("P")) / 2, (64 + m.getAscent() - m.getDescent()) / 2);
        g.dispose();
        return img;
    }

    /** one instance as a card: name, version · source · folder, a status pill */
    final class Cell extends JComponent implements ListCellRenderer<Prism.Instance> {
        Prism.Instance i;
        boolean sel, hov;

        @Override
        public Component getListCellRendererComponent(JList<? extends Prism.Instance> l, Prism.Instance v, int index, boolean isSelected, boolean focus) {
            i = v;
            sel = isSelected;
            hov = index == hoverRow;
            return this;
        }

        @Override
        protected void paintComponent(Graphics g0) {
            Graphics2D g = (Graphics2D) g0.create();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_LCD_HRGB);
            int w = getWidth(), h = getHeight();
            Color bg = c("List.background"), card = c("Button.background"), text = c("Label.foreground"), muted = c("Label.disabledForeground");
            g.setColor(bg);
            g.fillRect(0, 0, w, h);
            Color fill = sel ? mix(card, GREEN, 0.18) : hov ? card.brighter() : card;
            g.setColor(fill);
            g.fillRoundRect(8, 6, w - 16, h - 12, 12, 12);
            if (sel) {
                g.setColor(GREEN);
                g.setStroke(new BasicStroke(1.6f));
                g.drawRoundRect(8, 6, w - 17, h - 13, 12, 12);
            }
            String st;
            Color sc;
            if (i.ours()) {
                st = t("Установлен", "Installed");
                sc = GREEN;
            } else if (i.foreign()) {
                st = t("Своя команда", "Own command");
                sc = AMBER;
            } else {
                st = t("Не установлен", "Not installed");
                sc = muted;
            }
            Font base = list.getFont();
            g.setFont(base.deriveFont(Font.BOLD, base.getSize2D() - 1));
            FontMetrics pm = g.getFontMetrics();
            int pw = pm.stringWidth(st) + 22, ph = 24, px = w - 26 - pw, py = (h - ph) / 2;
            g.setColor(new Color(sc.getRed(), sc.getGreen(), sc.getBlue(), 48));
            g.fillRoundRect(px, py, pw, ph, ph, ph);
            g.setColor(sc);
            g.drawString(st, px + 11, py + (ph + pm.getAscent() - pm.getDescent()) / 2);
            int x = 24, maxW = px - x - 16;
            g.setFont(base.deriveFont(Font.BOLD, base.getSize2D() + 2));
            g.setColor(text);
            g.drawString(fit(g, i.name(), maxW), x, 33);
            String v = version(i.version());
            boolean warn = !i.baseVersion();
            String vt = (warn ? "⚠ " : "") + (v.equals("?") ? t("версия не определена", "version unknown") : t("версия ", "version ") + v);
            g.setFont(base.deriveFont(Font.PLAIN, base.getSize2D() - 1));
            FontMetrics m = g.getFontMetrics();
            g.setColor(warn ? AMBER : muted);
            g.drawString(vt, x, 54);
            int x2 = x + m.stringWidth(vt);
            g.setColor(muted);
            String rest = (i.source().isBlank() ? "" : "  ·  " + i.source()) + "  ·  " + i.dir();
            g.drawString(fit(g, rest, maxW - (x2 - x)), x2, 54);
            g.dispose();
        }

        Color mix(Color a, Color b, double k) {
            return new Color((int) (a.getRed() * (1 - k) + b.getRed() * k), (int) (a.getGreen() * (1 - k) + b.getGreen() * k), (int) (a.getBlue() * (1 - k) + b.getBlue() * k));
        }

        String fit(Graphics2D g, String s, int w) {
            FontMetrics m = g.getFontMetrics();
            if (m.stringWidth(s) <= w) return s;
            while (s.length() > 1 && m.stringWidth(s + "…") > w) s = s.substring(0, s.length() - 1);
            return s + "…";
        }

        @Override
        public Dimension getPreferredSize() {
            return new Dimension(400, 76);
        }
    }
}
