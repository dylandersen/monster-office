package office.monster

import java.nio.*
import kotlin.math.*

data class Group(val mesh:Int,val shadow:Boolean,val stairs:Boolean=false)

/** Load the shell on demand, then merge local-space props with its instance
 * groups. The expensive re-batch happens only on content edits. Dragging
 * updates the existing per-instance translation buffer. */
class Dressing(private val catalog:Rooms,private val read:(String)->ByteArray){
    private val props=mutableMapOf<String,FloatArray>()
    private fun floats(name:String):FloatArray{
        val b=ByteBuffer.wrap(read(name)).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer()
        return FloatArray(b.remaining()).also{b.get(it)}
    }
    private fun part(item:Item):FloatArray{
        val mod=(item.key%12).toInt()
        val variant=when{
            item.type!="desk"->1
            item.key==3L || item.key==6L->item.key.toInt()
            mod==3 || mod==6->mod+12
            mod==0->12
            else->mod
        }
        val file="part-${item.type}-${item.style}-$variant.bin3d"
        return props.getOrPut(file){floats(file)}
    }
    private class Stream(var data:FloatArray=FloatArray(200)){
        var used=0
        fun reserve(count:Int):Int{
            val offset=used
            used+=count
            if(used>data.size)data=data.copyOf(max(used,data.size*2))
            return offset
        }
    }
    fun build(level:Int,room:Floor):Map<Group,FloatBuffer>{
        val groups=linkedMapOf<Group,Stream>()
        val shell=floats("floor$level.batch")
        var i=0
        while(i<shell.size){
            val key=Group(shell[i].toInt(),shell[i+1]==1f,shell[i+2]==1f)
            val count=shell[i+3].toInt()*20
            val stream=groups.getOrPut(key){Stream()}
            val offset=stream.reserve(count)
            shell.copyInto(stream.data,offset,i+4,i+4+count)
            i+=4+count
        }
        for((index,o) in room.items.withIndex()){
            val src=part(o)
            val c=cos(o.angle);val s=sin(o.angle)
            val finish=catalog.finishes.getValue(o.finish).linear
            val natural=o.finish==catalog.types.getValue(o.type).finish
            for(j in src.indices step 25){
                val group=Group(src[j].toInt(),src[j+1]==1f)
                val stream=groups.getOrPut(group){Stream()}
                val start=stream.reserve(20)
                val out=stream.data
                out[start]=index+1f
                for(k in 0..12 step 4){
                    val a=start+1+k
                    val b=j+2+k
                    out[a]=c*src[b]+s*src[b+2]
                    out[a+1]=src[b+1]
                    out[a+2]=c*src[b+2]-s*src[b]
                    out[a+3]=src[b+3]
                }
                out[start+13]+=o.origin.x
                out[start+15]+=o.origin.z
                for(k in 0..2)out[start+17+k]=if(natural)src[j+18+k] else src[j+21+k]+finish[k]*src[j+24]
            }
        }
        return groups.entries.sortedBy{it.key.shadow}.associate{(key,s)->key to FloatBuffer.wrap(s.data,0,s.used)}
    }
}
