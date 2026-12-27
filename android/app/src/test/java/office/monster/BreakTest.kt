package office.monster

import org.junit.Test
import org.junit.Assert.*
import java.io.File

class BreakTest {
    private val origin=Point(0f,0f)
    private val cabinet=Item(1,"shelf",origin,1f,1f,0f)
    private val seat=Seat(cabinet,origin,.9f,0f,false,"moss",false)
    private fun clips()=File("build/clay").listFiles().orEmpty().filter{it.extension=="bin"}
    @Test fun allRoutinesRecorded(){
        val files=clips()
        assertEquals((0 until 20).toSet(),files.map{it.nameWithoutExtension.substringAfterLast("-").toInt()}.toSet())
        assertEquals((0 until 5).toSet(),files.map{it.name.split("-")[1].toInt()}.toSet())
    }
    @Test fun readEveryFrameAndRejectNewObstructions(){
        for(file in clips()){
            val clip=Break(0,seat,0f,100f,file.readBytes())
            val first=Point(clip[0],clip[2])
            assertTrue(clip.clearOf(listOf(cabinet.copy(at=Point(200f,200f)))))
            assertFalse(clip.clearOf(listOf(cabinet.copy(at=first))))
            assertTrue(clip.clearOf(listOf(cabinet.copy(type="rug",at=first))))
            for(i in 0..2999){
                assertTrue(clip.advance(i/30f))
                assertTrue(clip[0].isFinite() && clip[1].isFinite() && clip[2].isFinite())
                assertTrue(clip.hands in 0..2)
                assertTrue(clip[11+clip.hands*3+clip.figures*20].isFinite())
            }
            assertTrue(file.name,Point(clip[0],clip[2]).distance(first)<.08f)
            assertFalse(clip.advance(100f))
        }
    }
}
