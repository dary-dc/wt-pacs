package net.wtpacs.networkcallbacks

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.widget.TextView

/** Starts the logger, or with `--ez stop true` stops it; its own front state is a row either way. */
class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(TextView(this).apply { text = "Logging network callbacks to logcat, tag $TAG" })
        apply(intent)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        apply(intent)
    }

    override fun onResume() {
        super.onResume()
        row("front.resumed")
    }

    override fun onPause() {
        row("front.paused")
        super.onPause()
    }

    private fun apply(intent: Intent) {
        val logger = Intent(this, Logger::class.java)
        if (intent.getBooleanExtra("stop", false)) stopService(logger) else startForegroundService(logger)
    }
}
