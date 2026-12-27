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
        assertTrue(t.out.none{floors[0].items.last().blocks(it,.7f)})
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
}
