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
data class Seat(val owner:Item,val home:Point,val y:Float,val yaw:Float,val meeting:Boolean,var who:String,val desk:Boolean,var state:String="idle") {
    val at get()=Point(home.x+owner.at.x-owner.origin.x,home.z+owner.at.z-owner.origin.z)
}
data class Event(val name:String,val lead:String,val count:Int)
class Floor(val name:String,val items:List<Item>,val seats:List<Seat>,val events:List<Event> = emptyList()) {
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
                return listOf(from)+generateSequence(p){ prev[it] }.toList()+
                    listOf(Point(32f,13.6f),Point(35.4f,13.6f),Point(35.4f,10f))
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

// Arc length matters here. The first hop and the cab entrance are both
// much longer than an ordinary half-tile step.
class Trip(val start:Int,val end:Int,val seat:Seat,val dest:Seat,val out:List<Point>,val into:List<Point>,
           val stairs:Boolean=false) {
    private class Leg(val points:List<Point>,val leaving:Boolean){
        val times=FloatArray(points.size)
        init {
            for(i in 1..points.lastIndex)times[i]=times[i-1]+when {
                i==if(leaving)1 else points.lastIndex->.86f
                else->points[i-1].distance(points[i])/4.1f
            }
        }
        fun at(t:Float):Point{
            if(t<=0)return points.first()
            if(t>=times.last())return points.last()
            val i=times.indexOfFirst{it>t}
            return points[i-1].mix(points[i],(t-times[i-1])/(times[i]-times[i-1]))
        }
    }
    private val ramp=List(22){i-> Point(if(i<11)34.24f else 36.56f,5.7f-min(i,21-i)*.97f)}
    private val flight=if(start<end)ramp else ramp.reversed()
    private val a=Leg(if(stairs)out.dropLast(3)+flight.first() else out,true)
    private val b=Leg(if(stairs)listOf(flight.last())+into.drop(3) else into,false)
    val up=a.times.last()
    val down=up+if(stairs)6.3f else 1.6f+abs(end-start)*1.25f
    val finish=down+b.times.last()
    fun point(time:Float):Point {
        if(time>=finish)return dest.at
        if(time<=up)return a.at(time)
        if(time>=down)return b.at(time-down)
        if(!stairs)return out.last()
        val u=((time-up)/.3f).coerceIn(0f,21f)
        val i=u.toInt().coerceAtMost(20)
        return flight[i].mix(flight[i+1],u-i)
    }
    fun level(t:Float):Float {
        if(stairs)return start+(end-start)*((t-up)/(down-up)).coerceIn(0f,1f)
        val f=((t-up-.8f)/(down-up-1.6f)).coerceIn(0f,1f)
        return start+(end-start)*(f*f*(3-2*f))
    }
    fun height(t:Float):Float {
        val u=(min(t,finish-t)/.86f).coerceIn(0f,1f)
        return (if(t<up)seat else dest).y*(1-u)+sin(u*PI.toFloat())*1.35f
    }
    fun door(level:Int,t:Float):Float {
        if(stairs)return 0f
        val dt=if(level==start)t-up else if(level==end)down-t else return 0f
        return (if(dt>0)1-dt/.78f else 1+(dt+.83f)/.44f).coerceIn(0f,1f)
    }
    fun arrive(){dest.who=seat.who;dest.state=seat.state;seat.who="";seat.state="idle"}
}
fun plan(floors:List<Floor>,start:Int,end:Int,who:String,stairs:Boolean=false):Trip? {
    val source=floors[start]
    val seat=source.seats.find { it.who==who && who.isNotEmpty() } ?:return null
    if(start==end) return null
    val out=source.walk(seat)
    if(out.isEmpty()) return null
    for(target in floors[end].seats.filter { it.who.isEmpty() }.sortedByDescending { it.at.x }){
        val into=floors[end].walk(target)
        if(into.isNotEmpty()) return Trip(start,end,seat,target,out,into.reversed(),stairs && abs(start-end)==1)
    }
    return null
}
