package office.monster

import kotlin.math.*

data class Point(val x: Float, val z: Float) {
    fun distance(p: Point) = hypot(x-p.x,z-p.z)
    fun mix(p: Point,f: Float) = Point(x+(p.x-x)*f,z+(p.z-z)*f)
}
data class Item(val id:Int,val type:String,val origin:Point,val w:Float,val d:Float,val angle:Float,var at:Point=origin) {
    fun blocks(p:Point,r:Float):Boolean {
        if(type=="rug") return false
        val x=p.x-at.x; val z=p.z-at.z
        return abs(x*cos(angle)-z*sin(angle))<w/2+r && abs(x*sin(angle)+z*cos(angle))<d/2+r
    }
}
data class Seat(val owner:Item,val home:Point,val y:Float,val yaw:Float,val meeting:Boolean,var who:String,val desk:Boolean) {
    val at get()=Point(home.x+owner.at.x-owner.origin.x,home.z+owner.at.z-owner.origin.z)
}
class Floor(val name:String,val items:List<Item>,val seats:List<Seat>) {
    fun move(it:Item,to:Point):Boolean {
        val w=(abs(cos(it.angle))*it.w+abs(sin(it.angle))*it.d)/2
        val d=(abs(sin(it.angle))*it.w+abs(cos(it.angle))*it.d)/2
        if(to.x-w < -22 || to.x+w>32 || abs(to.z)+d>14.8 || to.x+w>22 && to.z-d < -8.5) return false
        if(items.any { o -> o!=it && (it.type=="rug")== (o.type=="rug") &&
            abs(o.at.x-to.x)<w+(abs(cos(o.angle))*o.w+abs(sin(o.angle))*o.d)/2 &&
            abs(o.at.z-to.z)<d+(abs(sin(o.angle))*o.w+abs(cos(o.angle))*o.d)/2 }) return false
        it.at=to
        return true
    }
    // Breadth-first search on the current furnishings, starting at a clear edge of the seat.
    fun walk(seat:Seat):List<Point> {
        val from=seat.at
        val queue=ArrayDeque<Point>()
        val prev=HashMap<Point,Point?>()
        val entry=Point(32f,10f)
        prev[entry]=null
        queue.add(entry)
        val offsets=listOf(Point(.5f,0f),Point(-.5f,0f),Point(0f,.5f),Point(0f,-.5f))
        while(queue.isNotEmpty()){
            val p=queue.removeFirst()
            if(p.distance(from)<3.6f && items.none { it!=seat.owner && it.blocks(p.mix(from,.5f),.45f) })
                return listOf(from)+generateSequence(p){ prev[it] }.toList()+Point(35.4f,10f)
            for(v in offsets){
                val q=Point(p.x+v.x,p.z+v.z)
                if(q in prev || q.x !in -22f..32f || abs(q.z)>14 || q.x>22 && q.z< -8) continue
                if(items.any { it.blocks(q,if(it.type=="desk" || it.type=="sofa").34f else .46f) }) continue
                prev[q]=p
                queue.add(q)
            }
        }
        return emptyList()
    }
}

class Trip(val start:Int,val end:Int,val seat:Seat,val dest:Seat,val out:List<Point>,val into:List<Point>) {
    val up=(out.size-1)*.14f
    val down=up+1.6f+abs(end-start)*1.25f
    val finish=down+(into.size-1)*.14f
    fun point(time:Float):Point {
        if(time>=finish)return dest.at
        val path=if(time<up) out else into
        val u=(if(time<up) time else time-down).coerceAtLeast(0f)/.14f
        val i=floor(u).toInt().coerceIn(0,path.size-2)
        return path[i].mix(path[i+1],(u-i).coerceIn(0f,1f))
    }
    fun level(t:Float):Float {
        val f=((t-up-.8f)/(down-up-1.6f)).coerceIn(0f,1f)
        return start+(end-start)*(f*f*(3-2*f))
    }
    fun height(t:Float):Float {
        val u=(min(t,finish-t)/.14f).coerceIn(0f,1f)
        return (if(t<up)seat else dest).y*(1-u)+sin(u*PI.toFloat())*1.35f
    }
    fun door(t:Float)=(min(abs(t-up),abs(t-down))/.78f).coerceIn(0f,1f)
    fun arrive(){dest.who=seat.who;seat.who=""}
}
fun plan(floors:List<Floor>,start:Int,end:Int,who:String):Trip? {
    val source=floors[start]
    val seat=source.seats.find { it.who==who && who.isNotEmpty() } ?:return null
    if(start==end) return null
    val out=source.walk(seat)
    if(out.isEmpty()) return null
    for(target in floors[end].seats.filter { it.who.isEmpty() }.sortedByDescending { it.at.x }){
        val into=floors[end].walk(target)
        if(into.isNotEmpty()) return Trip(start,end,seat,target,out,into.reversed())
    }
    return null
}
