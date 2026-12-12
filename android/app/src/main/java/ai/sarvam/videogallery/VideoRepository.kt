package ai.sarvam.videogallery

import android.content.Context
import org.json.JSONObject
import java.io.File

/**
 * Reads the bundled video list from assets/videos.json and copies each clip into
 * internal storage once, so playback and thumbnails work without a network.
 */
class VideoRepository(private val context: Context) {

    private val videoDir: File
        get() = File(context.filesDir, "videos").apply { mkdirs() }

    fun load(): List<Video> {
        val raw = context.assets.open(LIST_ASSET).bufferedReader().use { it.readText() }
        val root = JSONObject(raw)
        val array = root.optJSONArray("videos") ?: return emptyList()

        val videos = mutableListOf<Video>()
        for (index in 0 until array.length()) {
            val item = array.optJSONObject(index) ?: continue
            val assetPath = item.optString("file").trim()
            if (assetPath.isEmpty()) continue

            val file = install(assetPath) ?: continue
            videos += Video(
                title = item.optString("title", file.nameWithoutExtension),
                description = item.optString("description", ""),
                assetPath = assetPath,
                file = file,
            )
        }
        return videos
    }

    /** Copy an asset to internal storage unless it is already there. */
    private fun install(assetPath: String): File? {
        val target = File(videoDir, assetPath.replace('/', '_'))
        if (target.exists() && target.length() > 0L) return target
        return try {
            context.assets.open(assetPath).use { input ->
                target.outputStream().use { output -> input.copyTo(output) }
            }
            target
        } catch (error: Exception) {
            null
        }
    }

    companion object {
        private const val LIST_ASSET = "videos.json"
    }
}
