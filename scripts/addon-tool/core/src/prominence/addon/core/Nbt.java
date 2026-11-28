package prominence.addon.core;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;

/**
 * Binary NBT (structure files). A tag is Tag(type, value): compound value = List of Entry(name, Tag), list value =
 * TagList(elementType, List of values), arrays = long[]/int[]/byte[], strings = String, numbers = boxed.
 * Same shape as scripts/lib/nbtio.py; data_i18n.json encodes tags as [type, payload] the same way.
 */
public final class Nbt {
    public static final int END = 0, BYTE = 1, SHORT = 2, INT = 3, LONG = 4, FLOAT = 5, DOUBLE = 6, BYTEARR = 7, STRING = 8,
            LIST = 9, COMPOUND = 10, INTARR = 11, LONGARR = 12;

    public record Tag(int type, Object value) {
    }

    public record Entry(String name, Tag tag) {
    }

    public record TagList(int elementType, List<Object> items) {
    }

    public record Root(String name, Tag tag, boolean gzip) {
    }

    private Nbt() {
    }

    public static Root read(byte[] raw) throws IOException {
        boolean gz = raw.length > 1 && (raw[0] & 0xff) == 0x1f && (raw[1] & 0xff) == 0x8b;
        DataInputStream in = new DataInputStream(gz ? new GZIPInputStream(new ByteArrayInputStream(raw)) : new ByteArrayInputStream(raw));
        int t = in.readByte();
        String name = in.readUTF();
        return new Root(name, new Tag(t, payload(in, t)), gz);
    }

    private static Object payload(DataInputStream in, int t) throws IOException {
        switch (t) {
            case BYTE:
                return in.readByte();
            case SHORT:
                return in.readShort();
            case INT:
                return in.readInt();
            case LONG:
                return in.readLong();
            case FLOAT:
                return in.readFloat();
            case DOUBLE:
                return in.readDouble();
            case BYTEARR: {
                byte[] b = new byte[in.readInt()];
                in.readFully(b);
                return b;
            }
            case STRING:
                return in.readUTF();
            case LIST: {
                int et = in.readByte();
                int n = in.readInt();
                List<Object> items = new ArrayList<>(Math.max(0, n));
                for (int k = 0; k < n; k++) items.add(payload(in, et));
                return new TagList(et, items);
            }
            case COMPOUND: {
                List<Entry> c = new ArrayList<>();
                while (true) {
                    int ct = in.readByte();
                    if (ct == END) return c;
                    String n = in.readUTF();
                    c.add(new Entry(n, new Tag(ct, payload(in, ct))));
                }
            }
            case INTARR: {
                int[] a = new int[in.readInt()];
                for (int k = 0; k < a.length; k++) a[k] = in.readInt();
                return a;
            }
            case LONGARR: {
                long[] a = new long[in.readInt()];
                for (int k = 0; k < a.length; k++) a[k] = in.readLong();
                return a;
            }
            default:
                throw new IOException("bad tag type " + t);
        }
    }

    public static byte[] write(Root r) throws IOException {
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        DataOutputStream out = new DataOutputStream(r.gzip() ? new GZIPOutputStream(bo) : bo);
        out.writeByte(r.tag().type());
        out.writeUTF(r.name());
        write(out, r.tag().type(), r.tag().value());
        out.close();
        return bo.toByteArray();
    }

    @SuppressWarnings("unchecked")
    private static void write(DataOutputStream out, int t, Object v) throws IOException {
        switch (t) {
            case BYTE -> out.writeByte(((Number) v).byteValue());
            case SHORT -> out.writeShort(((Number) v).shortValue());
            case INT -> out.writeInt(((Number) v).intValue());
            case LONG -> out.writeLong(((Number) v).longValue());
            case FLOAT -> out.writeFloat(((Number) v).floatValue());
            case DOUBLE -> out.writeDouble(((Number) v).doubleValue());
            case BYTEARR -> {
                byte[] b = (byte[]) v;
                out.writeInt(b.length);
                out.write(b);
            }
            case STRING -> out.writeUTF((String) v);
            case LIST -> {
                TagList l = (TagList) v;
                out.writeByte(l.items().isEmpty() ? (l.elementType() == 0 ? END : l.elementType()) : l.elementType());
                out.writeInt(l.items().size());
                for (Object o : l.items()) write(out, l.elementType(), o);
            }
            case COMPOUND -> {
                for (Entry e : (List<Entry>) v) {
                    out.writeByte(e.tag().type());
                    out.writeUTF(e.name());
                    write(out, e.tag().type(), e.tag().value());
                }
                out.writeByte(END);
            }
            case INTARR -> {
                int[] a = (int[]) v;
                out.writeInt(a.length);
                for (int x : a) out.writeInt(x);
            }
            case LONGARR -> {
                long[] a = (long[]) v;
                out.writeInt(a.length);
                for (long x : a) out.writeLong(x);
            }
            default -> throw new IOException("bad tag type " + t);
        }
    }

    @SuppressWarnings("unchecked")
    public static Tag get(Tag compound, String name) {
        if (compound == null || compound.type() != COMPOUND) return null;
        for (Entry e : (List<Entry>) compound.value()) {
            if (e.name().equals(name)) return e.tag();
        }
        return null;
    }

    /** decode data_i18n.json's [type, payload] (scripts/gen_addon_data.py enc()) */
    @SuppressWarnings("unchecked")
    public static Tag fromJson(Object o) {
        List<Object> l = (List<Object>) o;
        int t = ((Json.Num) l.get(0)).text().isEmpty() ? 0 : Integer.parseInt(((Json.Num) l.get(0)).text());
        return new Tag(t, payloadFromJson(t, l.get(1)));
    }

    @SuppressWarnings("unchecked")
    private static Object payloadFromJson(int t, Object p) {
        switch (t) {
            case BYTE:
                return Byte.parseByte(num(p));
            case SHORT:
                return Short.parseShort(num(p));
            case INT:
                return Integer.parseInt(num(p));
            case LONG:
                return Long.parseLong(num(p));
            case FLOAT:
                return Float.parseFloat(num(p));
            case DOUBLE:
                return Double.parseDouble(num(p));
            case STRING:
                return (String) p;
            case BYTEARR: {
                List<Object> a = (List<Object>) p;
                byte[] b = new byte[a.size()];
                for (int k = 0; k < b.length; k++) b[k] = Byte.parseByte(num(a.get(k)));
                return b;
            }
            case INTARR: {
                List<Object> a = (List<Object>) p;
                int[] b = new int[a.size()];
                for (int k = 0; k < b.length; k++) b[k] = Integer.parseInt(num(a.get(k)));
                return b;
            }
            case LONGARR: {
                List<Object> a = (List<Object>) p;
                long[] b = new long[a.size()];
                for (int k = 0; k < b.length; k++) b[k] = Long.parseLong(num(a.get(k)));
                return b;
            }
            case LIST: {
                List<Object> l = (List<Object>) p;
                int et = Integer.parseInt(num(l.get(0)));
                List<Object> items = new ArrayList<>();
                for (Object x : (List<Object>) l.get(1)) items.add(payloadFromJson(et, x));
                return new TagList(et, items);
            }
            case COMPOUND: {
                List<Entry> c = new ArrayList<>();
                for (Object x : (List<Object>) p) {
                    List<Object> pair = (List<Object>) x;
                    c.add(new Entry((String) pair.get(0), fromJson(pair.get(1))));
                }
                return c;
            }
            default:
                throw new IllegalArgumentException("bad tag type " + t);
        }
    }

    private static String num(Object o) {
        String s = o.toString();
        return s.endsWith(".0") && !s.contains("e") ? s.substring(0, s.length() - 2) : s;
    }
}
