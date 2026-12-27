package office.monster

import kotlin.math.*

data class Selection(val item:Item?=null,val count:Int=0,val canUndo:Boolean=false,val canRedo:Boolean=false,val people:Boolean=false)

class Decorator(private val catalog:Rooms,private val floors:MutableList<Floor>){
    private class History{
        val old=ArrayDeque<Floor>()
        val next=ArrayDeque<Floor>()
    }
    private val history=List(floors.size){History()}
    private var index=0
    private val log get()=history[index]
    private val floor get()=floors[index]
    private var id=0
    val piece get()=floor.items.firstOrNull{it.id==id}
    var people=false
    var message=""
        private set
    private var before:Floor?=null
    fun state()=Selection(piece?.copy(),floor.items.size,log.old.isNotEmpty(),log.next.isNotEmpty(),people)
    fun open(i:Int){
        index=i;id=0;before=null;message="";people=false
    }
    fun pick(item:Item?){
        id=item?.id?:0
        message=""
    }
    fun invalidate(vararg indices:Int){
        for(i in indices)if(i in history.indices){
            history[i].old.clear();history[i].next.clear()
        }
    }
    private fun saveUndo(value:Floor){
        log.old.addLast(value);log.next.clear()
        while(log.old.size>50)log.old.removeFirst()
    }
    fun beginDrag(){before=floor.snapshot()}
    fun cancelDrag():Boolean{
        val undo=before?:return false
        before=null
        floors[index]=undo
        return true
    }
    fun finishDrag():Boolean{
        val start=before?:return false
        before=null
        if(start.items==floor.items && start.seats==floor.seats)return false
        saveUndo(start)
        return true
    }
    private fun reject(reason:String):Boolean{message=reason;return false}
    private fun install(room:Floor,label:String):Boolean{
        saveUndo(floor.snapshot());floors[index]=room
        message=label
        return true
    }
    fun undo(forward:Boolean):Boolean{
        val a=if(forward)log.next else log.old
        val b=if(forward)log.old else log.next
        if(a.isEmpty())return false
        b.addLast(floor.snapshot())
        floors[index]=a.removeLast()
        message=if(forward)"Change restored" else "Change undone"
        return true
    }
    fun layout(mode:Int):Boolean{
        id=0
        if(mode==3)return install(catalog.reset(index,floor),"Restored the original furniture")
        if(mode !in 0..2)return false
        return install(floor.staged(mode),listOf("Focus time","Stand-up meeting","Wrap-up")[mode])
    }
    fun add(type:String,point:Point,copy:Boolean=false):Boolean{
        if(floor.items.size>=MAX_PIECES)return reject("This room is full")
        val spec=catalog.types[type]?:return false
        val ids=floor.items.map{it.id}.toSet()
        val next=if((ids.maxOrNull()?:0)<1_000_000)(ids.maxOrNull()?:0)+1 else generateSequence(1){it+1}.first{it !in ids}
        val original=piece?.takeIf{copy}
        val model=if(original==null)spec.create(next,point)
            else spec.create(next,point,original.turn,original.finish,original.style)
        // Give compact pieces clearance for a quarter twist as part of placement.
        val diagonal=hypot(model.w,model.d)
        val open=if(diagonal<=4.5f)floor.placeNear(model.copy(w=diagonal,d=diagonal,angle=0f),point) else null
        val location=open?.let{model.copy(at=it.at)}?:floor.placeNear(model,point)?:return reject("Make a little more room first")
        val item=location.copy(origin=location.at)
        pick(item)
        return install(catalog.rearrange(floor,floor.items+item),spec.label+" added")
    }
    fun remove():Boolean{
        val item=piece?:return false
        val result=catalog.rearrange(floor,floor.items.filter{it.id!=id})
        pick(null)
        return install(result,catalog.types.getValue(item.type).label+" removed")
    }
    fun change(turn:Int?=null,finish:String?=null,style:Int?=null,nudge:Point?=null):Boolean{
        val item=piece?:return false
        val spec=catalog.types.getValue(item.type)
        if(finish!=null && finish !in catalog.finishes || style!=null && style !in spec.styles.indices)return false
        val at=if(nudge==null)item.at else Point(item.at.x+nudge.x,item.at.z+nudge.z)
        val changed=spec.create(item.id,at,Math.floorMod(item.turn+(turn?:0),8),
            finish?:item.finish,style?:item.style,item.key)
        val fit=if(fits(changed,floor.items))changed else if(turn!=null){
            floor.placeNear(changed)?.takeIf{it.at.distance(item.at)<=2.1f}?:return reject("Move the piece into an open space to rotate it")
        }else return reject("That spot is occupied")
        if(floor.seats.any{it.standing && it.who!="" && fit.blocks(it.at,.64f)})return reject("A friend is standing there")
        if(fit.at==item.at && fit.angle==item.angle && fit.finish==item.finish && fit.style==item.style)return false
        return install(catalog.rearrange(floor,floor.items.map{if(it.id==id)fit else it}),"")
    }
    fun swap(from:Seat,to:Seat):Boolean{
        if(from===to || from !in floor.seats || to !in floor.seats)return false
        val person=from.who;val activity=from.state
        from.who=to.who;from.state=to.state;to.who=person;to.state=activity
        if(from.standing && from.who=="")floors[index]=Floor(floor.name,floor.items,floor.seats.filter{it!==from},floor.events)
        return true
    }
    fun drop(from:Seat,landing:Point){
        val s=standing(floor.seats.size,landing,from.who,from.state)
        from.who="";from.state="idle"
        val seats=floor.seats.filter{!it.standing || it.who!=""}+s
        floors[index]=Floor(floor.name,floor.items,seats,floor.events)
    }
}
