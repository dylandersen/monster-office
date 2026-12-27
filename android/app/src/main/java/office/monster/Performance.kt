package office.monster

import android.content.res.AssetManager
import java.nio.ByteBuffer
import java.nio.ByteOrder

/** A character clip contains a spine and face pose followed by a variable number
 * of props. Offset lookup is constant time even when scrubbing or dropping frames. */
class Performance(assets:AssetManager,id:String) {
    private val values:FloatArray
    private val frames:IntArray
    init {
        val data=assets.open("$id.act").use{it.readBytes()}
        val buffer=ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer()
        values=FloatArray(buffer.remaining())
        buffer.get(values)
        var start=0
        frames=IntArray(169){
            val offset=start
            start+=13+14*values[offset+12].toInt()
            offset
        }
        check(start==values.size)
    }
    private var start=0
    fun frame(t:Float):Performance {
        start=frames[(t*30).toInt().coerceIn(frames.indices)]
        return this
    }
    operator fun get(i:Int)=values[start+i]
}
