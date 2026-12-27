package office.monster

import kotlin.math.*

/** A half-unit clearance map for the current furniture. A wave from a
 * destination is reusable by all visitors bound for the same exit. */
class Aisles(private val room:Floor){
    private val x0=-22.5f
    private val z0=-14.5f
    private val width=111
    private val depth=61
    private val allowed=BooleanArray(width*depth)
    private val layout=room.items.map{it.at}
    private val standing=room.seats.filter{it.standing && it.who.isNotEmpty()}.map{it.at}
    private val waves=linkedMapOf<Int,Wave>()
    fun matches(floor:Floor)=floor===room && layout.indices.all{layout[it]==floor.items[it].at} &&
        floor.seats.count{it.standing && it.who.isNotEmpty()}==standing.size

    private fun point(i:Int)=Point(x0+i%width*.5f,z0+i/width*.5f)
    private fun index(p:Point):Int{
        val x=((p.x-x0)*2).roundToInt()
        val z=((p.z-z0)*2).roundToInt()
        return if(x in 0 until width && z in 0 until depth)z*width+x else -1
    }
    private fun clear(p:Point,radius:Float,ignore:Item?=null)=room.items.none{it!==ignore && it.blocks(p,radius)}
    private fun walkable(p:Point)=room.items.none{
        it.blocks(p,when(it.type){
            "desk","sofa"->.36f // the footprint already encloses pulled-back chairs
            "meeting","lamp","plant"->.46f
            else->.55f
        })
    }
    init{
        for(i in allowed.indices){
            val p=point(i)
            allowed[i]=!(p.x>22f && p.z< -8f) && walkable(p) && standing.none{it.distance(p)<1.49f}
        }
    }
    private inner class Wave(goal:Int){
        val cost=IntArray(allowed.size){Int.MAX_VALUE}
        val parent=IntArray(allowed.size){-1}
        init{
            val queue=IntArray(allowed.size)
            var read=0
            var next=1
            queue[0]=goal
            cost[goal]=0
            fun add(p:Int,q:Int){
                if(allowed[q] && cost[q]==Int.MAX_VALUE){
                    queue[next++]=q
                    cost[q]=cost[p]+1
                    parent[q]=p
                }
            }
            while(read<next){
                val i=queue[read++]
                if(i>=width)add(i,i-width)
                if(i%width!=0)add(i,i-1)
                if(i%width<width-1)add(i,i+1)
                if(i<allowed.size-width)add(i,i+width)
            }
        }
        fun trace(start:Int):List<Point>{
            val raw=ArrayList<Point>()
            var n=start
            while(n>=0){raw.add(point(n));n=parent[n]}
            if(raw.size<3)return raw
            // Tauten corners with a short visibility test instead of
            // walking a right angle at every change in grid direction.
            val out=ArrayList<Point>()
            out+=raw.first()
            var i=0
            while(i<raw.lastIndex){
                var j=min(i+14,raw.lastIndex)
                while(j>i+1 && !line(raw[i],raw[j]))j--
                out+=raw[j];i=j
            }
            return out
        }
    }
    private fun line(a:Point,b:Point):Boolean{
        val steps=ceil(a.distance(b)*5).toInt()
        for(k in 1 until steps){
            val p=a.mix(b,k.toFloat()/steps)
            if(p.x>22f && p.z< -8f || !walkable(p) || standing.any{it.distance(p)<1.46f})return false
        }
        return true
    }
    fun from(seat:Seat,goal:Point):List<Point>{
        val target=index(goal)
        if(target<0 || !allowed[target])return emptyList()
        val wave=waves.getOrPut(target){Wave(target)}
        if(waves.size>10)waves.remove(waves.keys.first())
        val first=seat.at
        val sx=((first.x-x0)*2).roundToInt()
        val sz=((first.z-z0)*2).roundToInt()
        var best=Float.MAX_VALUE;var found=-1
        for(z in max(0,sz-7)..min(depth-1,sz+7)){
            for(x in max(0,sx-7)..min(width-1,sx+7)){
                val i=z*width+x
                if(wave.cost[i]==Int.MAX_VALUE)continue
                val p=point(i)
                val d=p.distance(first)
                if(d>=3.6f)continue
                val dot=((p.x-first.x)*sin(seat.yaw)+(p.z-first.z)*cos(seat.yaw))/d.coerceAtLeast(.01f)
                val preference=when{
                    seat.standing->0f
                    seat.desk || seat.meeting->max(0f,.36f+dot)*3f
                    seat.owner.type=="sofa"->max(0f,.34f-dot)*2f
                    else->0f
                }
                val cost=wave.cost[i]*.5f+d*1.73f+preference
                if(cost>=best)continue
                if(room.seats.any{it!==seat && it.who!="" && it.at.distance(p)<1.45f})continue
                if((1..5).any{!clear(first.mix(p,it/6f),.36f,seat.owner)})continue
                if(room.seats.any{it!==seat && it.who!="" && it.at.distance(first.mix(p,.61f))<1.37f})continue
                found=i;best=cost
            }
        }
        return if(found<0)emptyList() else listOf(first)+wave.trace(found)
    }
}
