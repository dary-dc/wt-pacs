package net.wtpacs.transportchange

import android.app.Activity
import android.net.ConnectivityManager
import android.net.Network
import android.net.http.ConnectionMigrationOptions.MIGRATION_OPTION_DISABLED
import android.net.http.ConnectionMigrationOptions.MIGRATION_OPTION_ENABLED
import android.net.http.ConnectionMigrationOptions.MIGRATION_OPTION_UNSPECIFIED
import android.net.http.HttpEngine
import android.os.Bundle
import okhttp3.OkHttp
import okhttp3.OkHttpClient

/**
 * One visit: the fill of frames 0..last by `arm`, re-asking what is still owed at once after an ask that got bytes and
 * 500 ms after one that got none, until whole or the limit. docs/transport/evidence/native-transport-arms.md §12.3
 */
class Visit : Activity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val arm = intent.getStringExtra("arm") ?: error("no arm")
        val host = intent.getStringExtra("host") ?: "10.0.2.2"
        val end = intent.getStringExtra("end")?.toLong() ?: error("no end")
        val last = intent.getIntExtra("last", 15)
        val limitMs = intent.getIntExtra("limit_ms", 120_000)
        val mutate = intent.getStringExtra("mutate") ?: ""
        Thread { visit(arm, host, end, last, limitMs, mutate); finish() }.start()
    }

    private fun visit(arm: String, host: String, end: Long, last: Int, limitMs: Int, mutate: String) {
        val rows = Rows()
        val on = if (mutate == "migration-off") MIGRATION_OPTION_DISABLED else MIGRATION_OPTION_ENABLED
        val okhttp by lazy { OkHttpClient() }
        val fill: Fill = when (arm) {
            "HE3" -> EngineFill(this, "https://$host:4434/series.bin", end, host to 4434, on)
            "HE3-off" -> EngineFill(this, "https://$host:4434/series.bin", end, host to 4434, MIGRATION_OPTION_DISABLED)
            "HE2" -> EngineFill(this, "https://$host:8443/series.bin", end, null, MIGRATION_OPTION_UNSPECIFIED)
            "OK2" -> OkHttpFill(okhttp, "https://$host:8443/series.bin", end)
            "OKWS" -> WebSocketFill(okhttp, "wss://$host:4433/", last)
            else -> error("unknown arm $arm")
        }
        rows.row("start", note = "arm=$arm mutate=$mutate httpengine=${HttpEngine.getVersionString()} okhttp=${OkHttp.VERSION}")
        watchDefaultNetwork(rows)
        val env = Envelopes(rows, last + 1)
        val deadline = System.currentTimeMillis() + limitMs
        var asks = 0
        var errors = 0
        while (!env.done && System.currentTimeMillis() < deadline) {
            val before = env.fed
            try {
                fill.attempt(env, rows, deadline)
            } catch (e: Exception) {
                errors++
                rows.row("error", note = e.toString().replace(Regex("\\s+"), " "))
            }
            asks++
            if (!env.done && env.fed == before) Thread.sleep(500)
        }
        rows.row("end", note = "whole=${env.whole} asks=$asks errors=$errors")
    }

    private fun watchDefaultNetwork(rows: Rows) {
        getSystemService(ConnectivityManager::class.java).registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) = rows.row("network", note = "default=$network")
            override fun onLost(network: Network) = rows.row("network", note = "lost=$network")
        })
    }
}
