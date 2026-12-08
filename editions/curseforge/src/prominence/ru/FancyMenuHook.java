package prominence.ru;

import de.keksuccino.fancymenu.customization.placeholder.PlaceholderParser;

/** FancyMenu's own hook: every text it parses (labels, titles, tooltips) goes through EditionText.menu first. */
final class FancyMenuHook {
    private FancyMenuHook() {
    }

    static void register() {
        PlaceholderParser.addParsingProcessor(PlaceholderParser.ParsingProcessorTiming.BEFORE_REPLACING_PLACEHOLDERS, EditionText::menu);
    }
}
