package net.wtpacs.composeapp

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.UIKitView
import androidx.compose.ui.window.ComposeUIViewController
import platform.UIKit.UIView
import platform.UIKit.UIViewController

/** The Swift side: its view with a `CAMetalLayer` the core paints into, and the app's files. */
interface AppleSide {
    fun makeView(): UIView
    fun attached(): Boolean
    fun viewRect(): String
    fun read(name: String): String?
    fun write(name: String, text: String)
}

fun MainViewController(core: Core, side: AppleSide, files: String, kind: String): UIViewController = ComposeUIViewController {
    App(object : Host {
        override val core = core
        override val kind = kind
        override val files = files
        override fun read(name: String) = side.read(name)
        override fun write(name: String, text: String) = side.write(name, text)
        override fun attached() = side.attached()
        override fun viewRect() = side.viewRect()

        @Composable
        override fun FrameView(modifier: Modifier) {
            UIKitView(factory = { side.makeView() }, modifier = modifier)
        }
    })
}
