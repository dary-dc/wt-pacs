package net.wtpacs.chosenquicraw

import android.app.Activity
import android.net.ConnectivityManager
import android.os.Bundle
import android.widget.TextView
import java.io.File
import org.json.JSONObject

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val arm = intent.getStringExtra("visit") ?: "fill"
        setContentView(TextView(this).apply { text = arm })
        val net = getSystemService(ConnectivityManager::class.java)
        Thread { visit(arm, Plan(JSONObject(File(filesDir, "visit.json").readText())), filesDir, net) }.start()
    }
}
