package office.monster

import org.junit.Assert.*
import org.junit.Test

class OrdersTest {
    private fun solve(p:Puzzle,seed:Int):Board {
        var b=p.start
        val tag="${p.mode} seed $seed"
        assertFalse(tag,p.won(b))
        for(i in p.guide){
            if(p.won(b))break
            b=p.play(b,i)?:error("Illegal guide move $i in $tag - $b - $p")
        }
        assertTrue("$tag $b $p",p.won(b))
        assertEquals(tag,3,p.stars(b,0,0))
        return b
    }
    @Test fun solvableAndReplayable(){
        for(m in Trade.entries)for(j in 0 until 125){
            val p=Orders(j, j%10).make(m)
            assertEquals(p,Orders(j,j%10).make(m))
            assertNotNull("$m $j",p.hint(p.start))
            solve(p,j)
        }
    }
    @Test fun wrongMoveCanBeCorrected(){
        for(m in Trade.entries){
            val p=Orders(2083,3).make(m)
            assertNull(p.play(p.start,-1))
            assertNull(p.play(p.start,5000))
            val b=solve(p,2083)
            assertNull(p.play(b,0))
        }
        val s=Orders(1,1).make(Trade.STARS)
        val retry=s.play(s.start,(s.guide.first()+1)%s.start.tiles.size)!!
        assertEquals(1,retry.slips);assertEquals(0,retry.token)
    }
    @Test fun hintsSolveNewSwitchConfigurations(){
        for(seed in 8..25){
            val p=Orders(seed,seed%10).make(Trade.CHARGE)
            var b=p.play(p.start,0)!!
            for(i in 0..30){
                if(p.won(b))break
                b=p.play(b,p.hint(b)!!)!!
            }
            assertTrue(p.won(b))
        }
    }
    @Test fun knownLightBeam(){
        val puzzle=Puzzle(Trade.BEAM,3,Board(listOf(0,2,-1,-1,0,0,0,2,0)),listOf(1),1,8,setOf(4))
        assertTrue(puzzle.won(puzzle.start))
        assertEquals(listOf(0,1,4,7,8),puzzle.trace(puzzle.start).cells)
    }
}
