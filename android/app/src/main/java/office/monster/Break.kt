package office.monster

import java.nio.ByteBuffer
import java.nio.ByteOrder

class Break(val level:Int,val seat:Seat,val start:Float,val duration:Float,bytes:ByteArray){
    private val frames:FloatArray
    private var offset=0
    private var cursor=0
    init{
        val data=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer()
        frames=FloatArray(data.remaining());data.get(frames)
    }
    operator fun get(i:Int)=frames[offset+i]
    val hands get()=get(10).toInt()
    val figures get()=get(11).toInt()
    // All poses use room coordinates. Test the swept body against changed
    // obstacles before playing, including the return leg and high seat hops.
    fun clearOf(moved:List<Item>):Boolean {
        if(moved.isEmpty())return true
        var i=0
        while(i<frames.size){
            val point=Point(frames[i],frames[i+2])
            if(moved.any{it.blocks(point,.74f)})return false
            i+=12+3*frames[i+10].toInt()+20*frames[i+11].toInt()
        }
        return true
    }
    fun advance(time:Float):Boolean{
        val elapsed=time-start
        if(elapsed>=duration)return false
        while(cursor<(elapsed*30).toInt()){
            val next=offset+12+3*hands+20*figures
            if(next>=frames.size)break
            offset=next;cursor++
        }
        return true
    }
}

fun Art.breakFor(level:Int,time:Float,excluded:Set<String>):Break?{
    val f=floors[level]
    if(level>=5)return null
    val original=originals[level]
    if(original.items.size!=f.items.size || original.seats.size>f.seats.size)return null
    if(original.items.indices.any{i->f.items[i].type!=original.items[i].type || f.items[i].id!=original.items[i].id})return null
    val moved=f.items.filterIndexed{i,item->item.at!=original.items[i].at || item.turn!=original.items[i].turn}
    val entries=json("breaks-$level.json").getJSONArray("entries")
    if(entries.length()==0)return null
    val first=(0 until entries.length()).random()
    for(i in 0 until entries.length()){
        val clip=entries.getJSONObject((first+i)%entries.length())
        val seat=f.seats[clip.getInt("index")]
        val partner=f.seats.getOrNull(clip.getInt("partner"))
        val rest=f.seats.getOrNull(clip.getInt("rest"))
        if(seat.who=="" || seat.who in excluded || partner?.who=="" || !rest?.who.isNullOrEmpty())continue
        if(seat.owner in moved || partner?.owner in moved || moved.any{it.id==clip.getInt("target")})continue
        val route=Break(level,seat,time,clip.n("duration"),context.assets.open(clip.getString("name")).use{it.readBytes()})
        if(route.clearOf(moved))return route
    }
    return null
}
