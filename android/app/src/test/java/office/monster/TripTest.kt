package office.monster

import kotlin.math.abs
import org.junit.Test
import org.junit.Assert.*

class TripTest {
    private fun room(who:String):Floor {
        val item=Item(1,"sofa",Point(6f,9f),5f,2.5f,0f)
        return Floor("test",listOf(item,Item(2,"divider",Point(14f,9f),1.5f,7f,0f)),
            listOf(Seat(item,item.at,.8f,0f,false,who,false)))
    }
    @Test fun journey(){
        val floors=listOf(room("moss"),room(""))
        val t=plan(floors,0,1,"moss")!!
        assertTrue(t.out.none{floors[0].items.last().blocks(it,.46f)})
        assertEquals(t.point(t.up),t.point(t.down))
        assertEquals(.5f,t.level((t.up+t.down)/2),.001f)
        assertEquals(t.dest.at,t.point(t.finish))
        t.arrive()
        assertEquals("",t.seat.who)
        assertEquals("moss",t.dest.who)
        assertNull(plan(listOf(room("moss"),room("orbit")),0,1,"moss"))
    }
    @Test fun furnitureCarriesSeat(){
        val f=room("ripple")
        val it=f.items.first()
        assertFalse(f.move(it,Point(14f,8f)))
        assertTrue(f.move(it,Point(-3f,2f)))
        assertEquals(it.at,f.seats.first().at)
    }
    @Test fun mossCanLeaveLoft(){
        val items=java.io.File("build/loft.tsv").readLines().map {
            val a=it.split("\t")
            Item(a[0].toInt(),a[1],Point(a[2].toFloat(),a[3].toFloat()),a[4].toFloat(),a[5].toFloat(),a[6].toFloat())
        }
        val desk=items.first()
        val seat=Seat(desk,Point(desk.at.x,desk.at.z-.28f),1.025f,0f,false,"moss",true)
        assertNotNull(plan(listOf(Floor("Loft",items,listOf(seat)),room("")),0,1,"moss"))
    }
    @Test fun everyStarterCanReachEveryFloor(){
        fun load(input:String):Floor{
            val items=mutableListOf<Item>();val seats=mutableListOf<Seat>()
            input.lines().forEach{
                val a=it.split("\t")
                fun n(i:Int)=a[i].toFloat()
                val id=a[1].toInt()
                if(a[0]=="item")items.add(Item(id,a[2],Point(n(3),n(4)),n(5),n(6),n(7)))
                else seats.add(Seat(items.first{it.id==id},Point(n(2),n(3)),n(4),n(5),a[6]=="1",if(a[7]=="-")"" else a[7],a[8]=="1"))
            }
            return Floor("sample",items,seats)
        }
        val floors=java.io.File("build/routes.tsv").readText().split("\n\n").map(::load)
        val failures=buildList{
            for((i,f) in floors.withIndex())for(s in f.seats.filter{it.who!=""})for(stairs in listOf(false,true)){
                if(f.walk(s,Campus.port(i),stairs).isEmpty())add("$i ${s.who} stairs=$stairs")
            }
        }
        assertTrue(failures.toString(),failures.isEmpty())
        var count=0
        for((i,f) in floors.withIndex())for(s in f.seats.filter{it.who!=""}){
            for(dest in floors.indices.filter{it!=i}){
                val trip=checkNotNull(plan(floors,i,dest,s.who)){"No path from "+s.who+" on "+i+" to "+dest}
                assertEquals(Campus.world(trip.dest.at,dest),trip.point(trip.finish))
                assertEquals(if(trip.tram && Campus.platform(i)==i)0f else 1f,trip.door(i,trip.up),.0001f)
                assertEquals(0f,trip.door(dest,trip.up),.0001f)
                val length=(trip.finish*30).toInt()
                var last=Campus.world(s.at,i)
                var floor=Campus.local(i).toFloat()
                if(trip.tram){
                    assertTrue(trip.gate(trip.sail-1.5f)>.9f)
                    assertEquals(0f,trip.gate((trip.land+trip.sail)*.5f),.001f)
                    assertEquals(58.5f,trip.point((trip.land+trip.sail)*.5f).x,.001f)
                    assertFalse(trip.walking(trip.sail+.002f))
                }
                for(j in 0..length){
                    val x=trip.point(j/30f)
                    val h=trip.level(j/30f)
                    assertTrue(abs(h-floor)<.058f)
                    floor=h
                    assertTrue(x.distance(last)<.28f)
                    last=x
                }
                count++
            }
        }
        assertEquals(420,count)
    }
    @Test fun stairsClimbAndDescend(){
        for(start in 0..1){
            val t=plan(List(2){room(if(it==start)"ripple" else "")},start,1-start,"ripple",true)!!
            assertTrue(t.stairs)
            assertEquals(0f,t.door(start,t.up),.0001f)
            assertEquals(.5f,t.level((t.up+t.down)/2),.0001f)
            assertEquals(t.dest.at,t.point(t.finish))
        }
    }
}
