package net.wtpacs.appshellprobe

/** The page's text ask `<link> <frames> <frameBytes> <messageBytes> <busyMs>`: that many frames, each sent as messages of at most `messageBytes`. */
data class Ask(val link: String, val frames: Int, val frameBytes: Int, val messageBytes: Int, val busyMs: Int) {
    companion object {
        fun parse(text: String): Ask? {
            val words = text.split(' ')
            if (words.size != 5) return null
            val (frames, frameBytes, messageBytes, busyMs) = words.drop(1).map { it.toIntOrNull() ?: return null }
            if (frames < 1 || frameBytes < 1 || messageBytes < 1 || busyMs < 0) return null
            return Ask(words[0], frames, frameBytes, messageBytes, busyMs)
        }
    }
}

/** When each frame's first write began, per link, in microseconds of `System.nanoTime`. */
class Stamps {
    private val byLink = HashMap<String, MutableList<Double>>()

    @Synchronized
    fun mark(link: String) {
        byLink.getOrPut(link) { mutableListOf() }.add(System.nanoTime() / 1000.0)
    }

    @Synchronized
    fun take(link: String): List<Double> = byLink.remove(link) ?: emptyList()
}
