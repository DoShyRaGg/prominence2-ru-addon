package prominence.smooth;

import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;

/**
 * Video memory on NVIDIA (GL_NVX_gpu_memory_info): free VRAM and how often the driver had to evict textures/buffers to
 * system RAM. Evictions during play mean VRAM is overcommitted (shaders + LODs + texture packs), which shows up as long
 * stalls in glfwPollEvents/SwapBuffers. Polled on the render thread at most twice a second (driver counters, no GPU sync).
 */
final class GpuMemory {
    private static final int TOTAL = 0x9048, AVAILABLE = 0x9049, EVICTION_COUNT = 0x904A, EVICTED = 0x904B;
    private static int state; // 0 not checked yet, 1 available, -1 unavailable
    private static long next;
    static volatile int totalMb = -1, freeMb = -1, evictions = -1, evictedMb = -1;
    private static int reportedEvictions = -1; // watchdog thread only

    private GpuMemory() {
    }

    static void poll(long now) {
        if (state < 0 || now < next || !SmoothConfig.gpuMemory) {
            return;
        }
        next = now + 500_000_000L;
        try {
            if (state == 0) {
                state = GL.getCapabilities().GL_NVX_gpu_memory_info ? 1 : -1;
                if (state < 0) {
                    return;
                }
                totalMb = GL11.glGetInteger(TOTAL) / 1024;
            }
            freeMb = GL11.glGetInteger(AVAILABLE) / 1024;
            evictedMb = GL11.glGetInteger(EVICTED) / 1024;
            evictions = GL11.glGetInteger(EVICTION_COUNT);
        } catch (Throwable t) {
            state = -1;
        }
    }

    /** for the 5-minute mem line */
    static String summary() {
        return freeMb < 0 ? "" : " | VRAM free " + freeMb + " MB of " + totalMb + " MB, evicted " + evictions + "x (" + evictedMb + " MB) so far";
    }

    /** for a FRAME entry: only when the driver evicted something since the previous entry, or VRAM is nearly full */
    static String forFrame() {
        int ev = evictions, free = freeMb;
        if (free < 0) {
            return "";
        }
        String s = "";
        if (reportedEvictions >= 0 && ev > reportedEvictions) {
            s = " | VRAM evictions +" + (ev - reportedEvictions) + ", free " + free + " MB";
        } else if (free < 256) {
            s = " | VRAM free " + free + " MB";
        }
        reportedEvictions = ev;
        return s;
    }
}
