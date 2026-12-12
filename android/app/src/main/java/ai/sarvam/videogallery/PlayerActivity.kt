package ai.sarvam.videogallery

import android.net.Uri
import android.os.Bundle
import android.view.View
import android.widget.MediaController
import android.widget.TextView
import android.widget.VideoView
import androidx.appcompat.app.AppCompatActivity
import java.io.File

class PlayerActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_player)

        val path = intent.getStringExtra(EXTRA_PATH)
        val title = intent.getStringExtra(EXTRA_TITLE).orEmpty()
        val description = intent.getStringExtra(EXTRA_DESCRIPTION).orEmpty()

        findViewById<TextView>(R.id.title).text = title
        findViewById<TextView>(R.id.description).apply {
            text = description
            visibility = if (description.isEmpty()) View.GONE else View.VISIBLE
        }

        val player = findViewById<VideoView>(R.id.player)
        val missing = findViewById<TextView>(R.id.missingView)

        if (path.isNullOrEmpty() || !File(path).exists()) {
            player.visibility = View.GONE
            missing.visibility = View.VISIBLE
            return
        }

        val controller = MediaController(this)
        controller.setAnchorView(player)
        player.setMediaController(controller)
        player.setVideoURI(Uri.fromFile(File(path)))
        player.setOnPreparedListener { it.start() }
    }

    companion object {
        const val EXTRA_PATH = "extra_path"
        const val EXTRA_TITLE = "extra_title"
        const val EXTRA_DESCRIPTION = "extra_description"
    }
}
