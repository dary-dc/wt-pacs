package net.wtpacs.chosenquic

import android.app.Activity
import android.os.Bundle
import android.widget.TextView
import java.io.File
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import org.json.JSONObject

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val arm = intent.getStringExtra("visit") ?: "fill"
        setContentView(TextView(this).apply { text = arm })
        CoroutineScope(Dispatchers.IO).launch {
            visit(arm, Plan(JSONObject(File(filesDir, "visit.json").readText())), filesDir)
        }
    }
}
