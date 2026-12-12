package ai.sarvam.videogallery

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class MainActivity : AppCompatActivity() {

    private lateinit var adapter: VideoAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val videos = VideoRepository(this).load()
        val list = findViewById<RecyclerView>(R.id.videoList)
        val empty = findViewById<TextView>(R.id.emptyView)
        val count = findViewById<TextView>(R.id.countLabel)

        count.text = resources.getQuantityString(
            R.plurals.video_count,
            videos.size,
            videos.size,
        )

        adapter = VideoAdapter(videos) { video ->
            startActivity(
                Intent(this, PlayerActivity::class.java)
                    .putExtra(PlayerActivity.EXTRA_PATH, video.file.absolutePath)
                    .putExtra(PlayerActivity.EXTRA_TITLE, video.title)
                    .putExtra(PlayerActivity.EXTRA_DESCRIPTION, video.description),
            )
        }

        list.layoutManager = LinearLayoutManager(this)
        list.adapter = adapter
        list.visibility = if (videos.isEmpty()) View.GONE else View.VISIBLE
        empty.visibility = if (videos.isEmpty()) View.VISIBLE else View.GONE
    }

    override fun onDestroy() {
        if (::adapter.isInitialized) {
            adapter.shutdown()
        }
        super.onDestroy()
    }
}
