package office.monster

import org.junit.Assert.*
import org.junit.Test

class PassportTest{
    @Test fun firstArrivalsArePermanentAndEitherDirectionSharesTheBonus(){
        var b=Book()
        for(i in 0..7)for(j in 0..7){
            b=Passport.arrival(b,"moss",i,j)
            assertEquals(b,Passport.arrival(b,"orbit",i,j))
        }
        assertEquals(28,Passport.count(b))
        assertEquals(28,b.supplies.values.sum())
        assertEquals(80,b.xp)
        assertEquals(110,b.buttons)
        assertEquals(8,b.bond("moss"))
        assertEquals((0..7).toSet(),Passport.read(b).keys)
        assertTrue(Passport.read(b).values.all{it.friend=="moss"})
        assertEquals(b,Save.decode(Save.encode(b)))
        assertTrue((0..7).all{Passport.progress(b,it)==7})
        assertEquals(b,Passport.arrival(b,"invalid",0,6))
    }
}
