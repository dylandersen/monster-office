package office.monster

import kotlin.math.*

enum class JobKind { STORY, FAVOR, DAILY, WORKSHOP }
data class Job(val kind:JobKind,val index:Int,val day:Long=0,val serial:Int=0){
    private val file get()=when(kind){
        JobKind.STORY->Letters.story[index]
        JobKind.FAVOR->Letters.errands[index]
        else->null
    }
    val seed:Int get()=572381*(index+1)+serial*731+kind.ordinal*47339+(day*372085L).toInt()
    val difficulty:Int get()=when(kind){
        JobKind.STORY->index/6
        JobKind.FAVOR->3+index%4
        JobKind.DAILY->2+3*index
        JobKind.WORKSHOP->min(9,serial/2)
    }
    val trade:Trade get()=file?.trade?:Trade.entries[if(kind==JobKind.DAILY)Math.floorMod(day.toInt()*3+index*5,8) else index]
    val letter:Letter get()=file?:run{
        val contacts=Letters.all.filter{it.trade==trade}
        val sender=contacts[Math.floorMod(seed,contacts.size)].sender
        Letter(sender,trade,if(kind==JobKind.DAILY)listOf("Morning round","Afternoon round","Last collection")[index] else trade.title+" · "+(serial+1),
            if(kind==JobKind.DAILY)"The daily mail is in. Can you help with the "+trade.title.lowercase()+" today?"
            else "Will you help at the "+trade.title.lowercase()+"? I’m hoping to earn another stamp.",
            if(kind==JobKind.DAILY)"Delivered on time! Look for a new round tomorrow." else "Another shift in the books. See you at the next bell!")
    }
    val key:String get()=when(kind){
        JobKind.STORY,JobKind.FAVOR->letter.sender
        JobKind.DAILY->"day-$day-$index"
        JobKind.WORKSHOP->"work-$index-$serial"
    }
    fun puzzle()=Orders(seed,difficulty).make(trade)
    fun valid():Boolean=when(kind){
        JobKind.STORY->index in Letters.story.indices
        JobKind.FAVOR->index in Letters.errands.indices
        JobKind.DAILY->index in 0..2 && day>=0
        JobKind.WORKSHOP->index in Trade.entries.indices && serial>=0
    }
}

data class Round(val job:Job,val crew:List<String>,val actions:List<Int> = emptyList(),
                 val hints:Int=0,val resets:Int=0,val id:Long=0) {
    fun replay(puzzle:Puzzle):Board? {
        var b=puzzle.start
        for(input in actions)b=puzzle.play(b,input)?:return null
        return b
    }
}

/** Saved jobs have monotonically increasing receipts. Only an active, solved round
 * can pay out, even if two composition callbacks arrive in the same frame. */
data class Book(
    val xp:Int=0,val buttons:Int=30,val wins:Int=0,
    val scores:Map<String,Int> = emptyMap(),
    val bonds:Map<String,Int> = emptyMap(),
    val supplies:Map<String,Int> = emptyMap(),
    val shifts:Map<String,Int> = emptyMap(),
    val studios:Map<String,Int> = emptyMap(),
    val looks:Map<String,Look> = emptyMap(),
    val crafted:Set<String> = emptySet(),
    val stamps:Set<String> = emptySet(),
    val moments:Set<String> = emptySet(),
    val roster:List<String> = emptyList(),
    val daily:Long=-1,val dailyCleared:Int=0,val days:Int=0,
    val record:Long=0,val round:Round?=null,
    val welcomed:Boolean=false,val seenTips:Set<String> = emptySet(),
    val unlockedTracks:Set<String> = emptySet()
){
    val letters get()=Letters.story.takeWhile{it.sender in scores}.size
    val chapters get()=letters/6
    val stars get()=scores.values.sum()
    val rank get()=(1..30).last{xp>=threshold(it)}
    val maxRank get()=rank==30
    val title get()=when(rank){
        1->"New hire"
        in 2..3->"Runner"
        in 4..6->"Courier"
        in 7..10->"Station lead"
        in 11..15->"Postmaster"
        in 16..20->"Harbor keeper"
        in 21..25->"Lantern keeper"
        else->"Keeper of the line"
    }
    val next get()=if(letters<Letters.story.size)Job(JobKind.STORY,letters) else null
    fun bond(id:String)=(bonds[id]?:0).coerceAtMost(20)
    fun hearts(id:String)=(bond(id)/4).coerceAtMost(5)
    fun level(t:Trade)=studios[t.name]?:0
    fun stock(t:Trade)=supplies[t.name]?:0
    fun playCount(t:Trade)=shifts[t.name]?:0
    fun workshop(t:Trade)=Job(JobKind.WORKSHOP,t.ordinal,serial=playCount(t))
    fun dailyCleared(i:Int,today:Long)=daily==today && (dailyCleared and (1 shl i))!=0
    fun available(j:Job,today:Long):Boolean {
        if(!j.valid())return false
        return when(j.kind){
            JobKind.STORY->j.index<=letters
            JobKind.FAVOR->letters>=1+j.index*3
            JobKind.DAILY->j.day==today && today>=daily && !dailyCleared(j.index,today)
            JobKind.WORKSHOP->j.serial==playCount(j.trade)
        }
    }
    fun crewFor(j:Job):List<String>{
        val list=roster.filter{it in Letters.byId}
        return (list+listOf(j.letter.sender,"moss","pip")).distinct().take(2)
    }
    fun allowance(run:Round)=run.crew.sumOf{id->
        (if(Letters.specialty(id)==run.job.trade)1 else 0)+hearts(id)/3
    }
    fun start(j:Job,team:List<String>,today:Long):Book {
        if(!available(j,today)||round!=null)return this
        val selected=team.distinct().filter{it in Letters.byId}.take(2)
        if(selected.isEmpty())return this
        return copy(round=Round(j,selected,id=record+1),record=record+1,welcomed=true)
    }
    fun finish(run:Round):Receipt? {
        if(run!=round || run.id!=record)return null
        val j=run.job
        if(!available(j,j.day))return null
        val p=j.puzzle()
        val board=run.replay(p)?:return null
        val rating=p.stars(board,run.hints,allowance(run))
        if(rating==0)return null
        val letter=j.kind==JobKind.STORY || j.kind==JobKind.FAVOR
        val old=scores[j.key]?:0
        val first=old==0
        val best=max(old,rating)
        val upgraded=level(j.trade)
        val score=if(letter)scores+(j.key to best) else scores
        val bit=if(j.kind==JobKind.DAILY)1 shl j.index else 0
        val mask=if(bit==0)dailyCleared else (if(daily==j.day)dailyCleared else 0) or bit
        val full=bit!=0 && mask==7
        val master=run.crew.count{Letters.specialty(it)==j.trade}
        val affinity=(run.crew+j.letter.sender).distinct()
        val friends=bonds+affinity.associateWith{id->min(20,bond(id)+if(id==j.letter.sender)2 else 1)}
        val pay=(if(first)22+4*j.difficulty else 8)+rating*4+(best-old)*3+upgraded*4+master*3+if(full)80 else 0
        val points=(if(first)25 else 8)+rating*5+2*j.difficulty+if(full)50 else 0
        val material=1+(if(rating==3)1 else 0)+(if(upgraded>=2)1 else 0)+(if(full)3 else 0)
        val progress=copy(
            xp=xp+points,buttons=buttons+pay,wins=wins+1,bonds=friends,scores=score,
            shifts=shifts+(j.trade.name to playCount(j.trade)+1),
            supplies=supplies+(j.trade.name to stock(j.trade)+material),
            days=days+if(full)1 else 0,daily=if(bit!=0)j.day else daily,dailyCleared=mask,
            seenTips=seenTips+j.trade.name,round=null,
        )
        val promotion=(progress.rank-rank)*20
        val restored=progress.chapters>chapters
        val after=progress.copy(buttons=progress.buttons+promotion+if(restored)65 else 0)
        return Receipt(after,run,rating,old,after.buttons-buttons,points,material,
            restored,full,affinity.filter{after.hearts(it)>hearts(it)},rank)
    }
    fun craft(key:String):Book{
        val h=Wardrobe.hatByKey[key]?:return this
        if(h.cost==0 || key in crafted || buttons<h.cost || stock(h.trade)<Wardrobe.need(h))return this
        return copy(buttons=buttons-h.cost,crafted=crafted+key,
            supplies=supplies+(h.trade.name to stock(h.trade)-Wardrobe.need(h)))
    }
    fun wear(id:String,look:Look,paid:Set<String>):Book{
        if(id !in Letters.byId || !Wardrobe.available(this,look.dye,paid) || !Wardrobe.available(this,look.hat,paid))return this
        return copy(looks=looks+(id to look))
    }
    fun gift(id:String):Book{
        if(id !in Letters.byId || buttons<35 || bond(id)==20)return this
        return copy(buttons=buttons-35,bonds=bonds+(id to min(20,bond(id)+2)))
    }
    fun renovation(t:Trade)=when(level(t)){
        0->75 to 2
        1->160 to 5
        2->250 to 8
        else->0 to 0
    }
    fun renovate(t:Trade):Book{
        val (cost,units)=renovation(t)
        if(cost==0 || buttons<cost || stock(t)<units)return this
        return copy(buttons=buttons-cost,supplies=supplies+(t.name to stock(t)-units),
            studios=studios+(t.name to level(t)+1))
    }
    fun mark(event:String)=if(event in moments)this else copy(moments=moments+event)
    fun collect(badge:Badge):Book {
        if(badge.id in stamps || badge.count(this)<badge.goal)return this
        return copy(stamps=stamps+badge.id,buttons=buttons+badge.reward)
    }
    companion object {
        fun threshold(rank:Int)=(rank-1)*36+(rank-1)*(rank-2)*7
    }
}

data class Receipt(val after:Book,val run:Round,val stars:Int,val previous:Int,val buttons:Int,val xp:Int,val units:Int,
                   val keepsake:Boolean,val dailyBonus:Boolean,val closer:List<String>,val oldRank:Int)
data class Badge(val id:String,val title:String,val description:String,val goal:Int,val reward:Int,val count:(Book)->Int)
val badges=buildList {
    add(Badge("first","First-class","Deliver a story letter",1,20){it.letters})
    add(Badge("line","Back on track","Finish the first chapter",1,45){it.chapters})
    add(Badge("up","Going up","Move a teammate by elevator",1,15){if("elevator" in it.moments)1 else 0})
    add(Badge("across","Bay windows","Take the tram to Lantern House",1,25){if("tram" in it.moments)1 else 0})
    add(Badge("decor","Interior designer","Place a new piece of furniture",1,20){if("decor" in it.moments)1 else 0})
    add(Badge("photo","Postcard","Save a photo of the office",1,15){if("photo" in it.moments)1 else 0})
    add(Badge("show","House lights","Stage shows on four different floors",4,40){b->b.moments.count{it.startsWith("show-")}})
    add(Badge("gift","Care package","Earn a heart with five friends",5,45){b->b.bonds.count{it.value>=4}})
    add(Badge("best","Best friends","Reach five hearts with a monster",1,75){b->b.bonds.count{it.value>=20}})
    add(Badge("design","Tailor","Craft three accessories",3,40){it.crafted.size})
    add(Badge("dress","Dress rehearsal","Style ten monsters",10,85){b->b.looks.count{it.value!=Look()}})
    add(Badge("daily","A full round","Finish all three daily jobs in a day",1,30){it.days})
    add(Badge("week","Regular route","Finish seven daily rounds",7,180){it.days})
    add(Badge("map","Here and there","Collect all eight destination postcards",8,100){Passport.read(it).size})
    add(Badge("path","Pathfinder","Travel along ten different routes",10,85){Passport.count(it)})
    add(Badge("network","Line conductor","Connect all 28 pairs of floors",28,220){Passport.count(it)})
    add(Badge("guild","Renovator","Complete eight station upgrades",8,120){it.studios.values.sum()})
    add(Badge("lantern","Light keeper","Finish the story",8,240){it.chapters})
    add(Badge("every","Special delivery","Help every sender",60,320){it.scores.size})
    add(Badge("gold","Gold seal","Earn three stars on every letter",180,600){it.stars})
    add(Badge("town","Harbor master","Finish every station upgrade",24,300){it.studios.values.sum()})
    for(t in Trade.entries)add(Badge("trade-"+t.name,t.title,"Finish ten shifts here",10,85){it.playCount(t)})
}
