package net.wtpacs.composeapp

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.IntOffset
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** The Rust core's calls, as each platform's UniFFI bindings give them; none carries a frame. */
interface Core {
    @Throws(Exception::class) fun open(url: String, cert: String, metadata: String, files: String)
    @Throws(Exception::class) fun show(index: Int, reach: Int)
    @Throws(Exception::class) fun state(): String
    @Throws(Exception::class) fun events(waitMs: Int): String
    @Throws(Exception::class) fun paint(index: Int, keep: String): String
    fun sinceOpen(): Double
}

/** What a platform gives the visit: the core, its files, and the view the core paints into. */
interface Host {
    val core: Core
    val kind: String
    val files: String
    fun read(name: String): String?
    fun write(name: String, text: String)

    /** True once the core has a surface to paint into. */
    fun attached(): Boolean

    /** The view's top-left and size in the screenshot's pixels, as `{"x":…,"y":…,"width":…,"height":…}`. */
    fun viewRect(): String

    @Composable
    fun FrameView(modifier: Modifier)
}

/** Device pixels painted, 1:1 with the frame's samples, so the paint compares with the reference to the code. */
const val SIDE = 960

/** Device pixels kept clear above the view, below the system's status bar, so the screenshot shows the view alone. */
const val CLEAR = 300

@Composable
fun App(host: Host) {
    LaunchedEffect(Unit) { withContext(Dispatchers.Default) { Visit(host).run() } }
    val side = with(LocalDensity.current) { SIDE.toDp() }
    Box(Modifier.fillMaxSize().background(Color.Black)) {
        host.FrameView(Modifier.offset { IntOffset(0, CLEAR) }.size(side))
    }
}
