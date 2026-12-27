package office.monster

import android.animation.ValueAnimator
import android.content.Context
import androidx.compose.runtime.*
import java.time.LocalDate

enum class Page { HOME, OFFICE, MAIL, LETTER, GAME, RESULT, CREW, FRIEND, ALBUM, STATION, SETTINGS }
enum class Inbox { STORY, REQUESTS, DAILY, STATIONS }

/** Main-thread coordinator between the Compose screens, durable book, and GL command queue.
 * The scene reads immutable snapshots of the player's progress. */
@Stable
class Desk(
    val art:Art,
    val command:(Stage.()->Unit)->Unit,
    val photograph:()->Unit,
    val fx:(String)->Unit
){
    val prefs=art.context.getSharedPreferences("settings",Context.MODE_PRIVATE)
    private val journal=Journal(art.context)
    var export:(Boolean)->Unit={}
    var importRooms:()->Unit={}
    var selection by mutableStateOf(Selection())
    var book by mutableStateOf(journal.load())
        private set
    var today by mutableLongStateOf(LocalDate.now().toEpochDay())
    var page by mutableStateOf(Page.HOME)
        private set
    private val stack=ArrayList<Page>()
    var tab by mutableStateOf(Inbox.STORY)
    var chapter by mutableIntStateOf(book.chapters.coerceAtMost(7))
    var trade by mutableStateOf(Trade.ROUTE)
    var feature by mutableStateOf("moss")
    var choosing by mutableStateOf(false)
    var job by mutableStateOf(book.round?.job?:book.next?:Job(JobKind.STORY,0))
        private set
    var receipt by mutableStateOf<Receipt?>(null)
        private set
    var replacement by mutableStateOf<Job?>(null)
    var toast by mutableStateOf(if(art.recovered)"Recovered a safe office layout." else if(art.adjusted>0)"Kept your rooms and adjusted ${art.adjusted} overlapping pieces." else if(journal.recovery)"Recovered your last safe save." else "")
    var level by mutableIntStateOf(1)
    var selected by mutableStateOf(art.floors[1].seats.firstOrNull{it.who.isNotEmpty()}?.who.orEmpty())
    var note by mutableStateOf("")
    var tracking by mutableStateOf(false)
    var journey by mutableStateOf<Journey?>(null)
    var expanded by mutableStateOf(false)
    var journalTab by mutableIntStateOf(0)
    var editing by mutableStateOf(false)
        private set
    var paused by mutableStateOf(false)
        private set
    var revision by mutableIntStateOf(0)
    var light by mutableIntStateOf(prefs.getInt("light",0))
    var weather by mutableIntStateOf(prefs.getInt("weather",0))
    var sound by mutableStateOf(prefs.getBoolean("sound",false))
    var gentle by mutableStateOf(prefs.getBoolean("gentle",false))
    var systemReduced by mutableStateOf(!ValueAnimator.areAnimatorsEnabled())
    val reduced get()=gentle || systemReduced
    var active by mutableStateOf(false)
    val scene get()=page==Page.HOME || page==Page.OFFICE
    val balance get()=book.buttons
    val team get()=book.round?.takeIf{it.job==job}?.crew?:book.crewFor(job)

    fun arrive(who:String,from:Int,to:Int){
        val before=book
        val b=Passport.arrival(before,who,from,to)
        if(before==b)return
        commit(b)
        val title=art.floors[to].name
        val material=Trade.entries[to]
        toast=if(b.buttons>before.buttons)"$title postcard · 10 buttons and 10 XP" else "New route · +1 ${material.unit}"
        fx("postmark")
    }
    fun report(who:String,index:Int,message:String,follow:Boolean){
        if(!follow)journey=null
        selected=who;level=index;note=message;tracking=follow;revision++
    }
    fun name(id:String)=art.cast[id]?.name?:id.replaceFirstChar{it.uppercase()}
    fun mark(event:String)=commit(book.mark(event))
    fun commit(next:Book){
        if(next==book)return
        journal.write(next)
        book=next
    }
    fun settings(){
        prefs.edit().putInt("weather",weather).putInt("light",light).putBoolean("sound",sound)
            .putBoolean("gentle",gentle).apply()
        val l=light;val w=weather;val reduce=reduced
        command{light=l;weather=w;reduced=reduce}
    }
    fun togglePause(){
        paused=!paused
        val value=paused
        command{paused=value}
    }
    fun action(f:Stage.()->Unit){
        paused=false
        command{paused=false;f()}
    }
    fun syncEdit(value:Boolean){editing=value}
    fun edit(value:Boolean){
        editing=value
        command{editing(value)}
        if(value && page!=Page.OFFICE)go(Page.OFFICE)
    }
    fun arrange(fn:Decorator.()->Boolean){command{decorate(fn)}}
    fun changeFloor(index:Int){
        if(editing)edit(false)
        command{floor(index)}
        fx("floor")
    }
    fun go(p:Page,root:Boolean=false){
        expanded=false
        if(page==p && !root)return
        if(editing && p!=Page.OFFICE)edit(false)
        if(root || p==Page.HOME)stack.clear()
        else if(page!=Page.GAME && page!=Page.RESULT)stack+=page
        page=p;toast=""
        fx("paper")
    }
    fun home(){go(Page.HOME,true)}
    fun back(){
        when {
            expanded->expanded=false
            editing->edit(false)
            page==Page.RESULT || page==Page.GAME->home()
            else->{
                page=stack.removeLastOrNull()?:Page.HOME
                toast="";fx("back")
            }
        }
    }
    fun mail(view:Inbox=Inbox.STORY){
        tab=view;chapter=book.chapters.coerceAtMost(7)
        go(Page.MAIL)
    }
    fun read(j:Job){
        today=LocalDate.now().toEpochDay()
        if(book.round?.job==j){job=j;go(Page.GAME);return}
        if(!book.available(j,today)){
            toast="This delivery is no longer available."
            return
        }
        job=j;go(Page.LETTER)
    }
    fun begin(replace:Boolean=false){
        today=LocalDate.now().toEpochDay()
        if(book.round!=null && !replace){replacement=job;return}
        val b=book.copy(round=null).start(job,book.crewFor(job),today)
        if(b.round==null){toast="A new daily round has arrived.";return}
        commit(b)
        replacement=null
        go(Page.GAME)
        fx("start")
    }
    fun update(run:Round){
        if(page!=Page.GAME || book.round?.id!=run.id)return
        if(run.actions.size>8192){toast="Too many moves. Restart this board to try again.";return}
        commit(book.copy(round=run))
    }
    fun deliver(run:Round){
        if(page!=Page.GAME || book.round!=run)return
        val payout=book.finish(run)?:return
        receipt=payout
        commit(payout.after)
        go(Page.RESULT,true)
        fx(if(payout.keepsake)"chapter" else "win")
    }
    fun teammate(id:String){
        feature=id;go(Page.FRIEND)
    }
    fun station(t:Trade){trade=t;go(Page.STATION)}
    fun setCrew(list:List<String>){
        val ids=list.filter{it in art.cast}.distinct().take(2)
        commit(book.copy(roster=ids))
        fx("tick")
    }
    fun chooseCrew(){
        choosing=true
        go(Page.CREW)
    }
    fun visit(id:String){
        go(Page.OFFICE,true)
        action{if(level<0)floor(1);invite(id)}
    }
}
