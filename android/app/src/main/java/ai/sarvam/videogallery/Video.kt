package ai.sarvam.videogallery

import java.io.File

/** One video in the offline library. */
data class Video(
    val title: String,
    val description: String,
    val assetPath: String,
    val file: File,
)
