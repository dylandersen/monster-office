package office.monster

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
}
