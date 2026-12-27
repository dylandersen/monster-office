package office.monster

import org.junit.Assert.*
import org.junit.Test
import org.json.JSONObject

class CareerTest {
    private fun finish(book:Book,job:Job):Receipt{
        val team=book.crewFor(job)
        val start=book.start(job,team,job.day)
        val run=checkNotNull(start.round)
        val puzzle=job.puzzle()
        assertNull(start.finish(run))
        var b=puzzle.start
        var round=run
        for(i in puzzle.guide){
            if(puzzle.won(b))break
            b=puzzle.play(b,i)!!
            round=round.copy(actions=round.actions+i)
        }
        val recovered=Save.decode(Save.encode(start.copy(round=round)))
        assertEquals(round,recovered.round)
        val receipt=checkNotNull(recovered.finish(round)){job.toString()}
        assertNull(receipt.after.finish(round))
        assertEquals(3,receipt.stars)
        return receipt
    }
    @Test fun entireStoryOfflineWithNoPurchases(){
        var book=Book()
        assertEquals(60,Letters.byId.size)
        assertEquals(26,badges.size)
        for(i in Letters.story.indices){
            assertEquals(i,book.letters)
            assertEquals(i,book.next!!.index)
            assertFalse(book.available(Job(JobKind.STORY,i+1),0))
            val receipt=finish(book,book.next!!)
            book=receipt.after
            assertEquals(i%6==5,receipt.keepsake)
            if(receipt.keepsake){
                val award=Wardrobe.hats.single{it.chapter==book.chapters}
                assertTrue(Wardrobe.available(book,award.key,emptySet()))
            }
        }
        assertEquals(8,book.chapters)
        assertNull(book.next)
        for(i in Letters.errands.indices)book=finish(book,Job(JobKind.FAVOR,i)).after
        assertEquals(180,book.stars)
        assertEquals(60,book.scores.size)
        assertEquals(60,book.bonds.size)
        assertTrue(book.rank>=16)
        assertEquals(60,book.wins)
        assertEquals(book,Save.decode(Save.encode(book)))
    }
    @Test fun dailiesPayAtMostOnce(){
        var book=Book()
        for(i in 0..2){
            val job=Job(JobKind.DAILY,i,20700)
            val receipt=finish(book,job)
            assertEquals(i==2,receipt.dailyBonus)
            book=receipt.after
            assertFalse(book.available(job,20700))
            assertTrue(book.dailyCleared(i,20700))
            assertFalse(book.available(job.copy(day=20699),20699))
        }
        assertEquals(1,book.days)
        val tomorrow=finish(book,Job(JobKind.DAILY,0,20701)).after
        assertEquals(1,tomorrow.dailyCleared)
        assertFalse(tomorrow.dailyCleared(1,20701))
    }
    @Test fun craftEconomyUpgradesAndOwnership(){
        var book=Book()
        assertEquals(book,book.craft("toast"))
        for(trade in Trade.entries){
            repeat(17){book=finish(book,book.workshop(trade)).after}
            for(level in 1..3){
                book=book.renovate(trade)
                assertEquals(level,book.level(trade))
            }
            assertEquals(book,book.renovate(trade))
            for(h in Wardrobe.hats.filter{it.trade==trade && it.cost>0}){
                book=book.craft(h.key)
                assertTrue(h.key in book.crafted)
                assertEquals(book,book.craft(h.key))
            }
            assertTrue(book.buttons>=0 && book.stock(trade)>=0)
        }
        for(badge in badges){
            val next=book.collect(badge)
            assertEquals(next,next.collect(badge))
            book=next
        }
        assertTrue("town" in book.stamps)
        assertEquals(16,book.crafted.size)
        assertEquals(book,book.wear("moss",Look("tophat","jam"),emptySet()))
        assertEquals(book,book.craft("tophat"))
        val packs=Boutique.products
        book=book.wear("moss",Look("tophat","jam"),packs)
        assertEquals(Look("tophat","jam"),Wardrobe.worn(book,"moss",packs))
        assertEquals(Look(),Wardrobe.worn(Save.decode(Save.encode(book)),"moss",emptySet()))
    }
    @Test fun interruptionAndReplayKeepOnlyBestLetterStamp(){
        val job=Job(JobKind.STORY,0)
        val p=job.puzzle()
        val launched=Book().start(job,Book().crewFor(job),0)
        val run=launched.round!!
        val halfway=launched.copy(round=run.copy(actions=listOf(p.guide.first())))
        val recovered=Save.decode(Save.encode(halfway))
        val restored=recovered.round!!
        assertEquals(1,restored.replay(p)!!.moves)
        assertEquals(3,p.trace(restored.replay(p)!!).cells.size)
        val solved=restored.copy(actions=p.guide)
        val first=recovered.copy(round=solved).finish(solved)!!
        assertEquals(96,first.after.buttons)
        assertEquals(40,first.after.xp)
        val replay=first.after.start(job,first.after.crewFor(job),0)
        val next=replay.round!!.copy(actions=p.guide,hints=3)
        val repeat=replay.copy(round=next).finish(next)!!
        assertEquals(1,repeat.stars)
        assertEquals(3,repeat.after.scores["moss"])
        assertEquals(1,repeat.after.letters)
        assertTrue(repeat.buttons<first.buttons)
        assertNull(repeat.after.finish(solved))
    }

    @Test fun interruptedOrInvalidRunDoesNotLoseWallet(){
        val job=Job(JobKind.STORY,0)
        val current=Book(buttons=812).start(job,listOf("pip"),0)
        val broken=JSONObject(Save.encode(current))
        broken.getJSONObject("round").getJSONArray("actions").put(123456)
        val recovered=Save.decode(broken.toString())
        assertNull(recovered.round);assertEquals(812,recovered.buttons)
        assertEquals(current,current.start(job,listOf("pip"),0))
    }
}
