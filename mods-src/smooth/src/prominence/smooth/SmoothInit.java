package prominence.smooth;

import net.fabricmc.api.ClientModInitializer;

/** client entrypoint: start the watchdog (freeze recorder + thread priorities) */
public final class SmoothInit implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FreezeRecorder.start();
    }
}
