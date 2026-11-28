package prominence.perffixes;

/**
 * Suffix order for vanilla SuffixArray (class_1128) without its comparator quicksort.
 * Vanilla build() does prefix doubling: each round sorts all n suffixes by (rank, rank at +k) with fastutil's generic
 * quickSort over a lambda comparator and a 3-array swapper, n log n calls per round, and always runs every round up to
 * maxTextLength. EMI bakes its tooltip search into one of these (millions of characters) and vanilla builds two more
 * for the creative and recipe book search, so this cost tens of seconds at every world join.
 * Here each round is two counting sorts (O(n), Manber-Myers), rounds stop as soon as every rank is distinct, and the
 * same round limit as vanilla applies (k*2 < min(n, maxTextLength)), so suffixes end up ordered by exactly the same
 * prefix length; only the order inside groups vanilla also leaves tied can differ, and search results don't depend on
 * it (findAll collects the hit range into a sorted set of object indices).
 */
public final class FastSuffixSort {
    private FastSuffixSort() {
    }

    /** chars: text characters, -1 between texts. Returns suffix start positions in sorted order, or null when vanilla runs no round. */
    public static int[] sort(int[] chars, int maxTextLength, int[] roundsOut) {
        int n = chars.length;
        int limit = Math.min(n, maxTextLength);
        if (2 >= limit) {
            return null;
        }
        int[] rank = new int[n];
        int[] sa = new int[n];
        int[] tmp = new int[n];
        int[] key2 = new int[n];
        // round 1 keys come from the characters: -1 (separator) -> 1, char c -> c + 2; 0 means "past the end"
        int range = 65538;
        for (int i = 0; i < n; i++) {
            rank[i] = chars[i] + 2;
        }
        int[] cnt = new int[Math.max(range, n) + 2];
        for (int k = 1; k * 2 < limit; k *= 2) {
            roundsOut[0]++;
            // second key: rank at i + k (0 past the end)
            for (int i = 0; i < n; i++) {
                key2[i] = i + k < n ? rank[i + k] + 1 : 0;
            }
            if (k == 1) {
                countingSort(null, tmp, key2, cnt, range + 1, n);
            } else {
                // sa is already ordered by rank, so suffixes ordered by rank[i + k] are sa[p] - k (Manber-Myers);
                // the ones whose second half runs past the end (key 0) go first
                int w = 0;
                for (int i = n - k; i < n; i++) {
                    tmp[w++] = i;
                }
                for (int p = 0; p < n; p++) {
                    int j = sa[p] - k;
                    if (j >= 0) {
                        tmp[w++] = j;
                    }
                }
            }
            // stable by first key
            countingSort(tmp, sa, rank, cnt, range, n);
            // new ranks = position of the first suffix of each equal (rank, key2) group, like vanilla
            int groups = 0;
            int prev = -1;
            for (int p = 0; p < n; p++) {
                int i = sa[p];
                if (p > 0 && rank[i] == rank[prev] && key2[i] == key2[prev]) {
                    tmp[i] = tmp[prev];
                } else {
                    tmp[i] = p;
                    groups++;
                }
                prev = i;
            }
            int[] t = rank;
            rank = tmp;
            tmp = t;
            range = n;
            if (groups == n) {
                break;
            }
        }
        return sa;
    }

    /** out = in (or 0..n-1 when in is null) stably sorted by key[], keys in 0..range-1. */
    private static void countingSort(int[] in, int[] out, int[] key, int[] cnt, int range, int n) {
        java.util.Arrays.fill(cnt, 0, range + 1, 0);
        for (int i = 0; i < n; i++) {
            cnt[key[i] + 1]++;
        }
        for (int r = 0; r < range; r++) {
            cnt[r + 1] += cnt[r];
        }
        for (int p = 0; p < n; p++) {
            int i = in == null ? p : in[p];
            out[cnt[key[i]]++] = i;
        }
    }
}
