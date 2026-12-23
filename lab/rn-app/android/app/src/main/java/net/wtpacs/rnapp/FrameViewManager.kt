package net.wtpacs.rnapp

import android.graphics.Color
import android.widget.ImageView
import com.facebook.react.uimanager.SimpleViewManager
import com.facebook.react.uimanager.ThemedReactContext

/** The view the painter's bitmap is shown in, unscaled (`CENTER`): one at a time. */
class FrameViewManager : SimpleViewManager<ImageView>() {
  override fun getName() = "FrameView"

  override fun createViewInstance(context: ThemedReactContext): ImageView =
      ImageView(context).apply {
        scaleType = ImageView.ScaleType.CENTER
        setBackgroundColor(Color.BLACK)
        shown = this
      }

  companion object {
    @Volatile var shown: ImageView? = null
  }
}
