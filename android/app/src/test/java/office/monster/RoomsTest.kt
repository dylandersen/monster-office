package office.monster

import org.junit.Assert.*
import org.junit.Test
import org.json.*
import java.io.File
import kotlin.math.*

class RoomsTest {
    private val scene=JSONObject(File("build/clay/office.json").readText())
    private val rooms=Rooms(JSONObject(File("build/clay/catalog.json").readText()),scene)
    private fun people(f:Floor)=f.seats.filter{it.who!=""}.associate{it.who to it.state}
    @Test fun presetsMatchEveryOriginalSeatAndPose(){
        for((index,f) in rooms.defaults().withIndex()){
            val expected=scene.getJSONArray("floors").getJSONObject(index).getJSONArray("seats")
            assertEquals(expected.length(),f.seats.size)
            for((i,s) in f.seats.withIndex()){
                val e=expected.getJSONObject(i)
                assertEquals(e.getInt("owner"),s.owner.id)
                assertEquals(e.optString("id",""),s.who)
                assertEquals(e.n("x"),s.at.x,.00001f)
                assertEquals(e.n("z"),s.at.z,.00001f)
                assertEquals(e.n("y"),s.y,.00001f)
                assertEquals(e.n("yaw"),s.yaw,.00001f)
            }
        }
    }
    @Test fun loadBothWebFormatsAndRoundTrip(){
        val floors=rooms.defaults()
        val web=rooms.decode(File("build/rooms-v6.json").readText())
        assertEquals(floors.map(::people),web.map(::people))
        val loft=JSONObject(File("build/loft-v5.json").readText())
        val guest=people(floors[0]).keys.first()
        loft.getJSONArray("people").getJSONObject(0).put("id",guest).put("state","reading")
        val loaded=rooms.decode(loft.toString(),web)
        assertEquals("reading",people(loaded[1])[guest])
        assertFalse(guest in people(loaded[0]))
        assertEquals(floors[1].items,loaded[1].items)
        val save=rooms.encode(loaded)
        assertEquals(save,rooms.encode(rooms.decode(save)))
        val outgoing=rooms.encode(loaded,true)
        assertEquals(5,JSONObject(outgoing).getJSONArray("rooms").length())
        assertEquals(outgoing,rooms.encode(rooms.decode(outgoing),true))
    }
    @Test fun legacyAndroidRetainsPositionSeatAndState(){
        val loft=rooms.preset(1)
        val desk=loft.items.first()
        val result=rooms.legacy(mapOf(
            "Loft-1-x" to desk.at.x-.2f,"Loft-1-z" to desk.at.z,"Loft-seat-0" to "orbit",
            "Loft-seat-1" to "moss","Loft-state-1" to "waiting"
        ))
        assertEquals("orbit",result[1].seats[0].who)
        assertEquals("waiting",people(result[1])["moss"])
        assertEquals(desk.at.x-.2f,result[1].items.first().at.x,.001f)
        assertEquals(people(result[1]),people(rooms.decode(rooms.encode(result))[1]))
    }
    @Test fun rotationsAndRemovedSeatsKeepOccupants(){
        val start=rooms.preset(1)
        val single=rooms.types.getValue("sofa").create(1,Point(0f,0f),turn=2)
        val result=rooms.rearrange(start,listOf(single))
        assertEquals(people(start),people(result))
        assertEquals(people(start).size-2,result.seats.count{it.standing})
        assertEquals(1.16f,result.seats[0].at.z,.001f)
        assertEquals(people(result),people(rooms.read(1,rooms.write(result))))
        val restored=rooms.reset(1,result)
        assertTrue(restored.seats.none{it.standing})
        assertEquals(people(start),people(restored))
    }
    @Test fun fitsCrossingRugsNotWallsAndMalformedFilesCannotOverwrite(){
        val a=rooms.types.getValue("desk").create(4,Point(0f,0f),turn=1)
        val b=rooms.types.getValue("rug").create(5,Point(0f,0f))
        assertTrue(fits(b,listOf(a)))
        assertFalse(fits(a.copy(id=6),listOf(a)))
        assertFalse(fits(b.copy(at=Point(24f,-10f)),listOf(a)))
        val initial=rooms.defaults()
        val save=rooms.encode(initial)
        for(bad in listOf("invalid","{}",save.replaceFirst("working","made-up"),
            save.replaceFirst("patisserie","unknown"),save.replaceFirst("\"turn\":0","\"turn\":0.4"))){
            assertTrue(runCatching{rooms.decode(bad,initial)}.isFailure)
            assertEquals(save,rooms.encode(initial))
        }
    }
}
