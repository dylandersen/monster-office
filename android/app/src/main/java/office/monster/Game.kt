package office.monster

import kotlin.math.*

data class Point(val x: Float, val z: Float) {
    fun distance(p: Point) = hypot(x-p.x,z-p.z)
    fun mix(p: Point,f: Float) = Point(x+(p.x-x)*f,z+(p.z-z)*f)
}
data class Item(val id:Int,val type:String,val origin:Point,val w:Float,val d:Float,val angle:Float,var at:Point=origin,
                val finish:String="",val style:Int=0,val key:Long=id.toLong()) {
    val turn get()=Math.floorMod((angle*4/PI).roundToInt(),8)
    fun local(x:Float,z:Float)=Point(at.x+x*cos(angle)+z*sin(angle),at.z+z*cos(angle)-x*sin(angle))
    fun blocks(p:Point,r:Float):Boolean {
        if(type=="rug") return false
        val x=p.x-at.x; val z=p.z-at.z
        return abs(x*cos(angle)-z*sin(angle))<w/2+r && abs(x*sin(angle)+z*cos(angle))<d/2+r
    }
}
data class Seat(val owner:Item,val home:Point,val y:Float,val yaw:Float,val meeting:Boolean,var who:String,val desk:Boolean,var state:String="idle") {
    val standing get()=owner.type=="floor"
    val at get()=Point(home.x+owner.at.x-owner.origin.x,home.z+owner.at.z-owner.origin.z)
}
data class Event(val name:String,val lead:String,val count:Int)
class Floor(val name:String,val items:List<Item>,val seats:List<Seat>,val events:List<Event> = emptyList()) {
    fun move(it:Item,to:Point):Boolean {
        if(!fits(it.copy(at=to),items) || seats.any{s->s.standing && s.who!="" && it.copy(at=to).blocks(s.at,.64f)})return false
        it.at=to
        return true
    }
    private var paths:Aisles?=null
    fun paths():Aisles{
        val cached=paths
        if(cached!=null && cached.matches(this))return cached
        return Aisles(this).also{paths=it}
    }
    fun walk(seat:Seat,harbor:Boolean=false,stairs:Boolean=false):List<Point>{
        val x=if(harbor)-26.4f else 35.4f
        val z=if(stairs)6.5f else 13.5f
        val lane=Point(if(harbor)-22.5f else 32.5f,z)
        val route=paths().from(seat,lane)
        if(route.isEmpty())return route
        if(stairs)return route
        return route+listOf(Point(x,13.6f),Point(x,10f))
    }
}

object Campus{
    const val FIRST_PORT=5
    const val LAB=2
    const val TIDE=6
    const val QUAY=108f
    const val RISE=13.2f
    const val RAIL_Z=18.036f
    const val CROSSING=9.27f
    const val WEST_STATION=42f
    const val EAST_STATION=75f
    const val BOTH=-1
    const val HEADQUARTERS=-2
    const val LANTERN=-3
    fun port(level:Int)=level>=FIRST_PORT || level==LANTERN
    fun local(level:Int)=if(level>=FIRST_PORT)level-FIRST_PORT else level
    fun offset(level:Int)=if(port(level))QUAY else 0f
    fun world(point:Point,level:Int)=Point(point.x+offset(level),point.z)
    fun platform(level:Int)=if(port(level))TIDE else LAB
    fun cab(level:Int)=if(port(level))-26.4f else 35.4f
    fun floors(view:Int)=when(view){
        BOTH->0..7
        HEADQUARTERS->0..4
        LANTERN->5..7
        else->view..view
    }
    fun station(side:Int)=if(port(side))EAST_STATION else WEST_STATION
    fun car(f:Float)=Point(WEST_STATION+(EAST_STATION-WEST_STATION)*f,RAIL_Z)
    fun elevation(f:Float)=2f-f-.142f*sin(f*PI.toFloat())
    fun ease(t:Float)=t.coerceIn(0f,1f).let{it*it*(3-2*it)}
}

/** Door-to-door travel in campus coordinates. The same timeline is sampled
 * backwards for a round trip, including gates, footsteps and seat hops. */
class Trip(val start:Int,val end:Int,val seat:Seat,val dest:Seat,val out:List<Point>,val into:List<Point>,
           val stairs:Boolean=false) {
    private class Leg(private val points:List<Point>,leaving:Boolean?=null){
        private val times=FloatArray(points.size)
        val duration get()=times.last()
        init {
            for(i in 1..points.lastIndex)times[i]=times[i-1]+when {
                leaving==true && i==1 || leaving==false && i==points.lastIndex->.86f
                else->points[i-1].distance(points[i])/4.1f
            }
        }
        fun at(t:Float):Point{
            if(t<=0)return points.first()
            if(t>=times.last())return points.last()
            val i=times.binarySearch(t)
            if(i>=0)return points[i]
            val j=-i-1
            return points[j-1].mix(points[j],(t-times[j-1])/(times[j]-times[j-1]))
        }
    }
    val tram=Campus.port(start)!=Campus.port(end)
    private val first=if(tram)Campus.platform(start) else end
    private val second=if(tram)Campus.platform(end) else end
    private val ascending=start<end
    private val ramp=if(!stairs)emptyList() else List(22){j->
        val i=if(ascending)j else 21-j
        Point(Campus.cab(start)+if(i<11)-1.16f else 1.16f,5.7f-min(i,21-i)*.97f)
    }
    private val a=Leg((when{
        stairs->out+ramp.first()
        tram && first==start->out.dropLast(1)
        else->out
    }).map{Campus.world(it,start)},true)
    private val b=Leg((when{
        stairs->listOf(ramp.last())+into
        tram && end==second->into.drop(1)
        else->into
    }).map{Campus.world(it,end)},false)
    private fun dock(side:Int,leaving:Boolean):Leg{
        val x=Campus.cab(side)+Campus.offset(side)
        val station=Campus.station(side)
        val route=buildList{
            if(side!=Campus.platform(side))add(Point(x,10f))
            add(Point(x,13.6f))
            add(Point(station,13.6f))
            add(Point(station,Campus.RAIL_Z))
        }
        return Leg(if(leaving)route else route.reversed())
    }
    private val board=if(tram)dock(start,true) else null
    private val disembark=if(tram)dock(end,false) else null
    private fun liftTime(a:Int,b:Int)=if(a==b)0f else 1.64f+abs(b-a)*1.25f
    val up=a.duration
    val dockStart=up+if(stairs)6.3f else liftTime(start,first)
    val sail=dockStart+(board?.duration?:0f)+if(tram)1.21f else 0f
    val land=sail+if(tram)Campus.CROSSING else 0f
    val dockEnd=land+(disembark?.duration?:0f)+if(tram)1.21f else 0f
    val down=dockEnd+liftTime(second,end)
    val finish=down+b.duration
    fun fraction(t:Float):Float{
        val f=Campus.ease((t-sail)/Campus.CROSSING)
        return if(Campus.port(start))1f-f else f
    }
    fun gate(t:Float):Float{
        if(!tram)return 0f
        val edge=max(sail-t,t-land)
        return Campus.ease((edge-.23f)/.89f)*Campus.ease((3.08f-edge)/.74f)
    }
    fun aboard(t:Float)=tram && t in sail-1.21f..land+1.21f
    fun lift(t:Float)=!stairs && (first!=start && t in (up-1f)..(dockStart+1f) ||
        second!=end && t in (dockEnd-1f)..(down+1f))
    fun walking(t:Float)=t>0f && t<finish && !aboard(t) &&
        (stairs || t<up || t>down || tram && t>dockStart && t<dockEnd)
    fun atFloor(t:Float):Int=when{
        t<=up->start
        t>=down->end
        t<dockStart || t>dockEnd || t>sail && t<land->-1
        t<=sail->first
        else->second
    }
    fun point(time:Float):Point {
        if(time>=finish)return Campus.world(dest.at,end)
        if(time<=up)return a.at(time)
        if(time>=down)return b.at(time-down)
        if(stairs){
            val u=((time-up)/.3f).coerceIn(0f,21f)
            val i=u.toInt().coerceAtMost(20)
            return Campus.world(ramp[i].mix(ramp[i+1],u-i),start)
        }
        if(time<dockStart)return a.at(up)
        if(time>dockEnd)return b.at(0f)
        if(!tram)return a.at(up)
        if(time<sail)return board!!.at(time-dockStart)
        if(time>land)return disembark!!.at(time-land-1.21f)
        return Campus.car(fraction(time))
    }
    private fun elevation(t:Float,start:Int,end:Int,wait:Float,length:Float):Float {
        if(start==end)return Campus.local(start).toFloat()
        val f=Campus.ease((t-wait-.82f)/(length-1.64f))
        return Campus.local(start)+(end-start)*f
    }
    fun level(t:Float):Float {
        if(stairs)return Campus.local(start)+(end-start)*((t-up)/(down-up)).coerceIn(0f,1f)
        if(!tram || t<dockStart)return elevation(t,start,first,up,dockStart-up)
        if(t>dockEnd)return elevation(t,second,end,dockEnd,down-dockEnd)
        return Campus.elevation(fraction(t))
    }
    fun height(t:Float):Float {
        val u=(min(t,finish-t)/.86f).coerceIn(0f,1f)
        return (if(t<up)seat else dest).y*(1-u)+sin(u*PI.toFloat())*1.35f
    }
    fun door(level:Int,t:Float):Float {
        if(stairs)return 0f
        val dt=when{
            level==start && first!=start->t-up
            level==first && first!=start->dockStart-t
            level==second && second!=end->t-dockEnd
            level==end && second!=end->down-t
            else->return 0f
        }
        return (if(dt>0)1-dt/.79f else 1+(dt+.9f)/.58f).coerceIn(0f,1f)
    }
    fun arrive(){dest.who=seat.who;dest.state=seat.state;seat.who="";seat.state="idle"}
}
fun plan(floors:List<Floor>,start:Int,end:Int,who:String,stairs:Boolean=false):Trip? {
    if(start==end || start !in floors.indices || end !in floors.indices)return null
    val source=floors[start]
    val seat=source.seats.find { it.who==who && who.isNotEmpty() } ?:return null
    val climb=stairs && abs(start-end)==1 && Campus.port(start)==Campus.port(end)
    val out=source.walk(seat,Campus.port(start),climb)
    if(out.isEmpty())return null
    val room=floors[end]
    for(target in room.seats.filter { it.who.isEmpty() && !it.standing }.sortedBy { abs(it.at.x-Campus.cab(end)) }){
        val into=room.walk(target,Campus.port(end),climb)
        if(into.isNotEmpty())return Trip(start,end,seat,target,out,into.reversed(),climb)
    }
    return null
}
