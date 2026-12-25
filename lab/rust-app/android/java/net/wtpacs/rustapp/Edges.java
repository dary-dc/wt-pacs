package net.wtpacs.rustapp;

import android.app.Activity;
import android.graphics.Rect;
import android.os.Build;
import java.util.Collections;

/** The slider kept from the system's back gesture, as Android's SeekBar keeps its own (src/android.rs). */
public final class Edges {
    public static void keep(Activity activity, int left, int top, int right, int bottom) {
        if (Build.VERSION.SDK_INT < 29) return;
        Rect slider = new Rect(left, top, right, bottom);
        activity.runOnUiThread(() -> activity.getWindow().getDecorView().setSystemGestureExclusionRects(Collections.singletonList(slider)));
    }
}
