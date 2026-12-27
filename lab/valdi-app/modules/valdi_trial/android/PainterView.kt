package com.wtpacs.valditrial

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.pm.ActivityInfo
import android.view.MotionEvent
import android.view.SurfaceHolder
import android.view.SurfaceView
import com.snap.valdi.views.ValdiTouchEventResult
import com.snap.valdi.views.ValdiTouchTarget

/** Our painter's surface in a Valdi `<custom-view>`; ReflectionViewFactory needs the one-argument constructor. */
class PainterView(context: Context) : SurfaceView(context), SurfaceHolder.Callback, ValdiTouchTarget {
    private var attached = false

    init {
        Core.open(context.filesDir.resolve("trial").path)
        holder.addCallback(this)
        Core.note("view created", "view" to System.identityHashCode(this))
    }

    var slice: Int = 0
        set(value) {
            field = value
            Core.note("slice applied", "slice" to value)
            Core.show(value)
        }

    var landscape: Boolean = false
        set(value) {
            if (value == field) return
            field = value
            val activity = activity(context) ?: activity(rootView.context)
            Core.note("orientation asked", "landscape" to value, "context" to context.javaClass.name, "activity" to (activity != null))
            activity?.requestedOrientation =
                if (value) ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
        }

    private fun activity(start: Context): Activity? {
        var c = start
        while (c is ContextWrapper) {
            if (c is Activity) return c
            c = c.baseContext
        }
        return null
    }

    override fun surfaceCreated(holder: SurfaceHolder) = Core.note("surface created")

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
        val at = IntArray(2).also { getLocationOnScreen(it) }
        Core.note("surface changed", "width" to width, "height" to height, "screenX" to at[0], "screenY" to at[1])
        if (attached) Core.resize(width, height) else Core.attach(holder.surface, width, height)
        attached = true
        Core.show(slice)
    }

    override fun surfaceDestroyed(holder: SurfaceHolder) {
        Core.note("surface destroyed")
        Core.detach()
        attached = false
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        Core.note("view in window", "view" to System.identityHashCode(this))
    }

    override fun onDetachedFromWindow() {
        Core.note("view out of window", "view" to System.identityHashCode(this))
        super.onDetachedFromWindow()
    }

    override fun processTouchEvent(event: MotionEvent): ValdiTouchEventResult {
        val consumed = dispatchTouchEvent(event)
        return if (consumed) ValdiTouchEventResult.ConsumeEventAndCancelOtherGestures else ValdiTouchEventResult.IgnoreEvent
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (event.actionMasked != MotionEvent.ACTION_MOVE || event.historySize == 0) {
            Core.note("touch", "action" to event.actionMasked, "pointers" to event.pointerCount, "x" to event.x, "y" to event.y)
        }
        return true
    }
}
