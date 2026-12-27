package office.monster

/** Store offers are durable dress-up packs. Every job, chapter and upgrade uses earned rewards only. */
object Boutique {
    data class Collection(val id:String,val title:String,val blurb:String,val hats:List<String>,val dyes:List<String>)
    val packs=listOf(
        Collection("lantern_midnight","Midnight parade","A velvet top hat, a crescent and a tiny glowing world.",
            listOf("tophat","crescent","orrery"),listOf("eclipse","meteor","midnight")),
        Collection("lantern_picnic","Sunday picnic","A berry bonnet, a gingham bow and a very small picnic basket.",
            listOf("berry","gingham","basket"),listOf("jam","shortcake","lime")),
        Collection("lantern_regatta","Harbor regatta","A captain’s cap, a model sailboat and a coral crown.",
            listOf("captain","sailboat","coral"),listOf("lagoon","nautical","sunset"))
    )
    val products=packs.map{it.id}.toSet()
    fun product(item:String)=packs.firstOrNull{item in it.hats || item in it.dyes}?.id
}

data class Hat(val key:String,val name:String,val trade:Trade,val color:Long,val chapter:Int=0,val cost:Int=0)
data class Dye(val key:String,val name:String,val low:Long,val high:Long,val motif:Int,val rank:Int=0)
data class Look(val hat:String="", val dye:String="")

object Wardrobe {
    val hats=listOf(
        Hat("cap","Letter carrier",Trade.ROUTE,0xff276b63,1),
        Hat("shell","Seashell beret",Trade.REEF,0xfffeaa86,2),
        Hat("chef","Pastry chef",Trade.BAKERY,0xfffff0d1,3),
        Hat("rainbow","Sky painter",Trade.BEAM,0xff8983d2,4),
        Hat("daisy","Daisy chain",Trade.GROW,0xffffb72c,5),
        Hat("cloud","Rain check",Trade.CHARGE,0xff97c4ee,6),
        Hat("party","Festival cone",Trade.STARS,0xffe96479,7),
        Hat("lantern","Beacon keeper",Trade.FREIGHT,0xfffd8e48,8),
        Hat("toast","Butter side up",Trade.BAKERY,0xfffbb56d,cost=80),
        Hat("pudding","Cherry custard",Trade.BAKERY,0xfffd847d,cost=140),
        Hat("envelope","Love letter",Trade.ROUTE,0xffeea6bc,cost=80),
        Hat("quill","Inkwell",Trade.ROUTE,0xff8979cc,cost=140),
        Hat("bolt","Power surge",Trade.CHARGE,0xfff4ca57,cost=80),
        Hat("antenna","Two-way radio",Trade.CHARGE,0xff5fa9a7,cost=140),
        Hat("clover","Good luck",Trade.GROW,0xff79b668,cost=80),
        Hat("mushroom","Toadstool",Trade.GROW,0xffe76d54,cost=140),
        Hat("star","Stardust",Trade.STARS,0xffecc469,cost=80),
        Hat("headphones","Vinyl club",Trade.STARS,0xffcf8ce6,cost=140),
        Hat("hardhat","Safety first",Trade.FREIGHT,0xfff4ac2c,cost=80),
        Hat("parcel","Special delivery",Trade.FREIGHT,0xffb7774f,cost=140),
        Hat("fish","Flying fish",Trade.REEF,0xff64c6c8,cost=80),
        Hat("jelly","Moon jelly",Trade.REEF,0xff958ceb,cost=140),
        Hat("gem","Candy quartz",Trade.BEAM,0xffc781cb,cost=80),
        Hat("crown","Sun monarch",Trade.BEAM,0xffffca43,cost=140),
        Hat("tophat","Velvet evening",Trade.STARS,0xff77519f),
        Hat("crescent","Waxing moon",Trade.STARS,0xfffcbc81),
        Hat("orrery","Little universe",Trade.STARS,0xff54a8c8),
        Hat("berry","Berry bonnet",Trade.BAKERY,0xffde4f6e),
        Hat("gingham","Gingham bow",Trade.BAKERY,0xfff59dbc),
        Hat("basket","Packed lunch",Trade.BAKERY,0xffce824c),
        Hat("captain","Captain’s cap",Trade.FREIGHT,0xff4884b6),
        Hat("sailboat","Paper sailor",Trade.FREIGHT,0xffff9b65),
        Hat("coral","Coral crown",Trade.FREIGHT,0xffee7f83)
    )
    // The two tones are interpolated in the clay shader, keeping the painted shading underneath.
    val dyes=listOf(
        Dye("mint","Mint tea",0xff228771,0xffbcf881,0,1),
        Dye("blush","Rosewater",0xffc55780,0xffffced6,1,2),
        Dye("citrus","Tangerine",0xffcf5422,0xffffdd72,2,3),
        Dye("denim","Bluebell",0xff355ab0,0xff8bddff,0,4),
        Dye("latte","Honeycomb",0xff884635,0xffffcf7f,3,5),
        Dye("lilac","Lilac dusk",0xff7856b0,0xfff2baf3,1,6),
        Dye("spruce","Forest floor",0xff14464a,0xff8ed883,2,7),
        Dye("peach","Apricot",0xffe6634b,0xffffe3ae,0,8),
        Dye("arctic","Snow day",0xff78afd3,0xfffafeff,3,9),
        Dye("velvet","Black cherry",0xff631f56,0xfff25a78,1,10),
        Dye("jade","Sea glass",0xff1c6086,0xff88f4df,2,11),
        Dye("lemon","Sunbeam",0xffe18317,0xfffffc78,3,12),
        Dye("iris","Iris",0xff483291,0xff88d7fe,0,13),
        Dye("melon","Watermelon",0xff3f9960,0xffff8992,1,14),
        Dye("ash","Moonstone",0xff505372,0xfff5f1d8,2,15),
        Dye("prism","Polar lights",0xff7855b6,0xff80fbc1,3,16),
        Dye("eclipse","Ink and gold",0xff2c3155,0xffffc15e,3),
        Dye("meteor","Comet trail",0xff893996,0xffff8a7e,2),
        Dye("midnight","Night sky",0xff281e52,0xff957cee,1),
        Dye("jam","Berry jam",0xffab2957,0xffffb4cf,3),
        Dye("shortcake","Shortcake",0xffdd8656,0xfffff8cf,1),
        Dye("lime","Key lime",0xff85a937,0xffebff87,2),
        Dye("lagoon","Blue lagoon",0xff004e71,0xff51f2d1,1),
        Dye("nautical","Deck stripes",0xff1e4e79,0xffd2f3fe,2),
        Dye("sunset","Distant shore",0xffb23561,0xffffbd51,0)
    )
    val hatByKey=hats.associateBy{it.key}
    val dyeByKey=dyes.associateBy{it.key}
    fun need(hat:Hat)=if(hat.cost<100)2 else 4
    fun available(book:Book,key:String,entitlements:Set<String>):Boolean {
        if(key.isEmpty())return true
        Boutique.product(key)?.let{return it in entitlements}
        hatByKey[key]?.let{return it.chapter in 1..book.chapters || it.cost>0 && key in book.crafted}
        return dyeByKey[key]?.rank?.let{it in 1..book.rank}==true
    }
    fun worn(book:Book,id:String,entitlements:Set<String>):Look{
        val outfit=book.looks[id]?:return Look()
        return Look(outfit.hat.takeIf{available(book,it,entitlements)}?:"",
            outfit.dye.takeIf{available(book,it,entitlements)}?:"")
    }
}
