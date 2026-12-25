package net.wtpacs.rustapp;

import android.net.ConnectivityManager;
import android.net.Network;

/** The system's word that the default network is another one, passed to the Rust (src/android.rs). */
public final class NetworkWord extends ConnectivityManager.NetworkCallback {
    private Network last;

    @Override
    public void onAvailable(Network network) {
        boolean another = last != null && !last.equals(network);
        last = network;
        if (another) changed();
    }

    private static native void changed();
}
