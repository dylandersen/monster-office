package office.monster

import kotlin.math.*

data class Journey(
    val passenger:String,val start:Int,val end:Int,val through:Boolean,
    val chapter:Stop,val percent:Int,val speed:Int,val visiting:Boolean,
    val returning:Boolean,val location:Int,val rail:Int
){
    enum class Stop(val title:String){
        OUT("Heading out"),LIFT("In the elevator"),STEPS("Taking the stairs"),
        PLATFORM("At the platform"),CAR("Crossing the bay"),GATE("At the dock"),
        IN("Finding a seat"),ARRIVED("Visiting")
    }
}

fun Trip.status(elapsed:Float,visiting:Boolean,returning:Boolean,speed:Int):Journey{
    val done=elapsed>=finish-.005f
    val percent=if(done)100 else (elapsed/finish*100).roundToInt().coerceIn(0,99)
    val stage=when{
        done->Journey.Stop.ARRIVED
        elapsed<up->if(returning)Journey.Stop.IN else Journey.Stop.OUT
        elapsed>down->if(returning)Journey.Stop.OUT else Journey.Stop.IN
        stairs->Journey.Stop.STEPS
        lift(elapsed)->Journey.Stop.LIFT
        elapsed in sail..land->Journey.Stop.CAR
        (elapsed<sail)!=returning->Journey.Stop.PLATFORM
        else->Journey.Stop.GATE
    }
    return Journey(seat.who,start,end,tram,stage,if(returning && !done)100-percent else percent,
        speed,visiting,returning && !done,atFloor(elapsed),(fraction(elapsed)*100).roundToInt())
}

data class Postmark(val level:Int,val friend:String)

/** Routes are undirected. Crossing both ways earns one parcel and the
 * first visitor signs the postcard. Looking at the map never pays out. */
object Passport{
    val messages=listOf(
        "Steam curls into the shape of a small question mark above the cream pitcher.",
        "We found a penciled note in the bonsai pot. Someone has been measuring it every Monday.",
        "Every test print starts with a tiny yellow duck. The robot keeps them all.",
        "The pink petals float in circles. One fish follows the same petal all afternoon.",
        "The smallest constellation on the roof is just two stars. We called it The Button.",
        "The brass pigeon chooses one envelope to carry in its beak until the next bell.",
        "On the other side of the glass, a striped fish is counting the visitors.",
        "The mail boat sounded its horn. North Light answered with two slow flashes."
    )
    fun read(b:Book):Map<Int,Postmark> = buildMap{
        for(code in b.moments){
            if(!code.startsWith("visit/"))continue
            val parts=code.split('/')
            val i=parts.getOrNull(1)?.toIntOrNull()?:continue
            if(parts.size==3 && i in 0..7 && parts[2] in Letters.byId)put(i,Postmark(i,parts[2]))
        }
    }
    fun token(from:Int,to:Int)="leg/${min(from,to)}/${max(from,to)}"
    fun count(b:Book)=b.moments.count{it.startsWith("leg/")}
    fun progress(b:Book,level:Int)=(0..7).count{it!=level && token(level,it) in b.moments}
    fun arrival(b:Book,who:String,from:Int,to:Int):Book{
        if(who !in Letters.byId || from !in 0..7 || to !in 0..7 || from==to)return b
        val route=token(from,to)
        val first=to !in read(b)
        val send=route !in b.moments
        val collector=if(first)b.mark("visit/$to/$who") else b
        val trade=Trade.entries[to]
        val log=collector.mark(route)
        return log.copy(
            buttons=log.buttons+if(first)10 else 0,
            xp=log.xp+if(first)10 else 0,
            bonds=if(first)log.bonds+(who to min(20,b.bond(who)+1)) else log.bonds,
            supplies=if(send)log.supplies+(trade.name to b.stock(trade)+1) else log.supplies
        )
    }
}
