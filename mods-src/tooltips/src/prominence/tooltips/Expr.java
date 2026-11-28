package prominence.tooltips;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Tiny template engine for this mod's lang texts. A text may hold several lines separated by "\n"; a line that starts
 * with "?expr?" is shown only when expr is not 0. Inside a line "{expr}" becomes a number and "{expr%}" a percentage
 * (value x 100). Expressions: numbers, variables, + - * / ^, comparisons (== != < <= > >=, giving 1 or 0), && ||,
 * parentheses and min max floor ceil round abs ln exp. Variables: L level, M max level, A item kind (0 other, 1 armor, 2 book)
 * for enchantments; the flattened Better Trims config for trims. Numbers use a decimal comma for Russian.
 */
final class Expr {
    private final String s;
    private final Map<String, Double> vars;
    private int p;

    private Expr(String s, Map<String, Double> vars) {
        this.s = s;
        this.vars = vars;
    }

    static double eval(String s, Map<String, Double> vars) {
        Expr e = new Expr(s, vars);
        double v = e.or();
        e.ws();
        if (e.p != s.length()) {
            throw new IllegalArgumentException("junk at " + e.p + " in " + s);
        }
        return v;
    }

    /** the visible lines of a template */
    static List<String> fill(String template, Map<String, Double> vars, boolean ru) {
        List<String> out = new ArrayList<>();
        for (String line : template.split("\n")) {
            if (line.startsWith("?")) {
                int q = line.indexOf('?', 1);
                if (q < 0 || eval(line.substring(1, q), vars) == 0) {
                    continue;
                }
                line = line.substring(q + 1);
            }
            StringBuilder b = new StringBuilder();
            int i = 0;
            while (i < line.length()) {
                char c = line.charAt(i);
                int close = c == '{' ? line.indexOf('}', i) : -1;
                if (close < 0) {
                    b.append(c);
                    i++;
                    continue;
                }
                String inner = line.substring(i + 1, close).trim();
                boolean pct = inner.endsWith("%");
                double v = eval(pct ? inner.substring(0, inner.length() - 1) : inner, vars);
                b.append(pct ? num(v * 100, ru, 1) + "%" : num(v, ru, 2));
                i = close + 1;
            }
            out.add(b.toString());
        }
        return out;
    }

    static String num(double v, boolean ru, int decimals) {
        double f = Math.pow(10, decimals);
        double r = Math.round(v * f) / f;
        String t;
        if (r == Math.rint(r)) {
            t = Long.toString((long) r);
        } else {
            t = String.format(Locale.ROOT, "%." + decimals + "f", r).replaceAll("0+$", "");
        }
        return ru ? t.replace('.', ',') : t;
    }

    private void ws() {
        while (p < s.length() && s.charAt(p) == ' ') {
            p++;
        }
    }

    private boolean eat(String t) {
        ws();
        if (s.startsWith(t, p)) {
            p += t.length();
            return true;
        }
        return false;
    }

    private double or() {
        double a = and();
        while (eat("||")) {
            double b = and();
            a = a != 0 || b != 0 ? 1 : 0;
        }
        return a;
    }

    private double and() {
        double a = cmp();
        while (eat("&&")) {
            double b = cmp();
            a = a != 0 && b != 0 ? 1 : 0;
        }
        return a;
    }

    private double cmp() {
        double a = add();
        for (;;) {
            if (eat("==")) {
                a = a == add() ? 1 : 0;
            } else if (eat("!=")) {
                a = a != add() ? 1 : 0;
            } else if (eat(">=")) {
                a = a >= add() ? 1 : 0;
            } else if (eat("<=")) {
                a = a <= add() ? 1 : 0;
            } else if (eat(">")) {
                a = a > add() ? 1 : 0;
            } else if (eat("<")) {
                a = a < add() ? 1 : 0;
            } else {
                return a;
            }
        }
    }

    private double add() {
        double a = mul();
        for (;;) {
            if (eat("+")) {
                a += mul();
            } else if (eat("-")) {
                a -= mul();
            } else {
                return a;
            }
        }
    }

    private double mul() {
        double a = pow();
        for (;;) {
            if (eat("*")) {
                a *= pow();
            } else if (eat("/")) {
                a /= pow();
            } else {
                return a;
            }
        }
    }

    private double pow() {
        double a = unary();
        return eat("^") ? Math.pow(a, pow()) : a;
    }

    private double unary() {
        return eat("-") ? -unary() : atom();
    }

    private double atom() {
        ws();
        if (eat("(")) {
            double v = or();
            expect(")");
            return v;
        }
        int st = p;
        if (p < s.length() && (Character.isDigit(s.charAt(p)) || s.charAt(p) == '.')) {
            while (p < s.length() && (Character.isDigit(s.charAt(p)) || s.charAt(p) == '.')) {
                p++;
            }
            return Double.parseDouble(s.substring(st, p));
        }
        while (p < s.length() && (Character.isLetterOrDigit(s.charAt(p)) || s.charAt(p) == '_')) {
            p++;
        }
        String id = s.substring(st, p);
        if (id.isEmpty()) {
            throw new IllegalArgumentException("bad expression at " + p + ": " + s);
        }
        if (eat("(")) {
            List<Double> a = new ArrayList<>();
            if (!eat(")")) {
                do {
                    a.add(or());
                } while (eat(","));
                expect(")");
            }
            return call(id, a);
        }
        Double v = vars.get(id);
        if (v == null) {
            throw new IllegalArgumentException("unknown variable " + id + " in " + s);
        }
        return v;
    }

    private void expect(String t) {
        if (!eat(t)) {
            throw new IllegalArgumentException("expected " + t + " at " + p + " in " + s);
        }
    }

    private static double call(String f, List<Double> a) {
        switch (f) {
            case "min":
                return Math.min(a.get(0), a.get(1));
            case "max":
                return Math.max(a.get(0), a.get(1));
            case "floor":
                return Math.floor(a.get(0));
            case "ceil":
                return Math.ceil(a.get(0));
            case "round":
                return Math.round(a.get(0));
            case "abs":
                return Math.abs(a.get(0));
            case "ln":
                return Math.log(a.get(0));
            case "exp":
                return Math.exp(a.get(0));
            default:
                throw new IllegalArgumentException("unknown function " + f);
        }
    }
}
