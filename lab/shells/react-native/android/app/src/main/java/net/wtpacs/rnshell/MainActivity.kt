package net.wtpacs.rnshell

import android.content.Intent
import com.facebook.react.ReactActivity
import com.facebook.react.ReactActivityDelegate
import com.facebook.react.defaults.DefaultNewArchitectureEntryPoint.fabricEnabled
import com.facebook.react.defaults.DefaultReactActivityDelegate
import net.wtpacs.pagewhole.Lab

class MainActivity : ReactActivity() {
  override fun getMainComponentName(): String = "Shell"

  override fun createReactActivityDelegate(): ReactActivityDelegate =
      DefaultReactActivityDelegate(this, mainComponentName, fabricEnabled)

  override fun onNewIntent(intent: Intent) {
    super.onNewIntent(intent)
    OurPage.shown?.let { Lab.step(it, intent) }
  }
}
