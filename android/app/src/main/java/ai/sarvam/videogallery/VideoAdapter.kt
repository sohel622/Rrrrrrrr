package ai.sarvam.videogallery

import android.media.MediaMetadataRetriever
import android.os.Handler
import android.os.Looper
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView
import java.util.concurrent.Executors

class VideoAdapter(
    private val videos: List<Video>,
    private val onClick: (Video) -> Unit,
) : RecyclerView.Adapter<VideoAdapter.VideoViewHolder>() {

    private val thumbnails = Executors.newFixedThreadPool(2)
    private val mainHandler = Handler(Looper.getMainLooper())
    private val cache = HashMap<String, android.graphics.Bitmap>()

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VideoViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_video, parent, false)
        return VideoViewHolder(view)
    }

    override fun getItemCount(): Int = videos.size

    override fun onBindViewHolder(holder: VideoViewHolder, position: Int) {
        val video = videos[position]
        holder.title.text = video.title
        holder.description.text = video.description
        holder.description.visibility =
            if (video.description.isEmpty()) View.GONE else View.VISIBLE
        holder.thumbnail.setImageResource(R.drawable.ic_play)
        holder.thumbnail.tag = video.file.absolutePath
        holder.itemView.setOnClickListener { onClick(video) }

        val cached = cache[video.file.absolutePath]
        if (cached != null) {
            holder.thumbnail.setImageBitmap(cached)
            return
        }

        thumbnails.execute {
            val bitmap = frameOf(video)
            if (bitmap != null) {
                cache[video.file.absolutePath] = bitmap
                mainHandler.post {
                    if (holder.thumbnail.tag == video.file.absolutePath) {
                        holder.thumbnail.setImageBitmap(bitmap)
                    }
                }
            }
        }
    }

    override fun onViewRecycled(holder: VideoViewHolder) {
        holder.thumbnail.tag = null
        super.onViewRecycled(holder)
    }

    fun shutdown() {
        thumbnails.shutdownNow()
        cache.clear()
    }

    private fun frameOf(video: Video): android.graphics.Bitmap? {
        val retriever = MediaMetadataRetriever()
        return try {
            retriever.setDataSource(video.file.absolutePath)
            retriever.getFrameAtTime(1_000_000L, MediaMetadataRetriever.OPTION_CLOSEST_SYNC)
        } catch (error: Exception) {
            null
        } finally {
            runCatching { retriever.release() }
        }
    }

    class VideoViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val thumbnail: ImageView = view.findViewById(R.id.thumbnail)
        val title: TextView = view.findViewById(R.id.title)
        val description: TextView = view.findViewById(R.id.description)
    }
}
