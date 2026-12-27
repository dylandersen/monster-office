package office.monster

import org.json.JSONArray
import org.json.JSONObject
import kotlin.math.*

const val west=22.776f
const val east=32.838f
const val north=14.898f
const val notch=-8.8296f
private val missing=Item(-1,"wall",Point((west+east)*.5f,(-north+notch)*.5f),east-west,notch+north,0f)
private const val epsilon=.00006f
const val MAX_PIECES=240
const val MAX_ROOM_BYTES=1_500_000

private fun overlap(a:Item,b:Item):Boolean{
    val dx=a.at.x-b.at.x;val dz=a.at.z-b.at.z
    val separation=a.angle-b.angle
    val c=abs(cos(separation));val s=abs(sin(separation))
    // Separating-axis test on both local bases. Tolerance mirrors the web
    // polygon dot products, which use each edge as the unnormalized axis.
    fun test(l:Item,r:Item):Boolean{
        val u=cos(l.angle);val v=sin(l.angle)
        val horizontal=abs(dx*u-dz*v)
        val vertical=abs(dx*v+dz*u)
        return horizontal<(l.w+c*r.w+s*r.d)*.5f-.001f/l.w &&
            vertical<(l.d+s*r.w+c*r.d)*.5f-.001f/l.d
    }
    return test(a,b) && test(b,a)
}
fun fits(item:Item,all:List<Item>):Boolean{
    val w=(abs(cos(item.angle))*item.w+abs(sin(item.angle))*item.d)*.5f
    val d=(abs(sin(item.angle))*item.w+abs(cos(item.angle))*item.d)*.5f
    val p=item.at
    if(!p.x.isFinite() || !p.z.isFinite() ||
        p.x-w< -west-epsilon || p.x+w>east+epsilon || abs(p.z)+d>north+epsilon)return false
    return !overlap(item,missing) && all.none{it.id!=item.id && (it.type=="rug")== (item.type=="rug") && overlap(it,item)}
}

fun Floor.placeNear(item:Item,point:Point=item.at):Item?{
    val spots=seats.filter{it.standing && it.who.isNotEmpty()}
    for(r in 0..78)for(i in 0..r*6){
        val a=(i*PI*2/(6*r+1)).toFloat()
        val p=Point(round((point.x+sin(a)*r*.45f)*4)/4,round((point.z+cos(a)*r*.45f)*4)/4)
        val test=item.copy(at=p)
        if(fits(test,items) && spots.none{test.blocks(it.at,.65f)})return test
    }
    return null
}

data class Tint(val hex:Int,val linear:FloatArray)
data class Anchor(val at:Point,val height:Float,val angle:Float,val meeting:Boolean,val desk:Boolean)
data class Spec(val type:String,val label:String,val w:Float,val d:Float,val h:Float,val finish:String,
                val styles:List<String>,val anchors:List<Anchor>,val native:Boolean=false){
    fun style(id:Int)=when(type){
        "desk"->listOf(2,1,0)[id%3]
        "plant"->if(id%3==0)1 else 0
        "cart"->if(id==19)1 else 0
        "shelf"->id%2
        else->0
    }
    fun create(id:Int,at:Point,turn:Int=0,finish:String=this.finish,style:Int=style(id),key:Long=id.toLong())=
        Item(id,type,at,w,d,turn*PI.toFloat()/4f,at,finish,style,key)
    fun seats(o:Item):List<Seat> = anchors.map{
        val c=cos(o.angle);val s=sin(o.angle)
        val home=Point(o.origin.x+it.at.x*c+it.at.z*s,o.origin.z+it.at.z*c-it.at.x*s)
        Seat(o,home,it.height,o.angle+it.angle,it.meeting,"",it.desk)
    }
}

fun standing(index:Int,point:Point,id:String,state:String)=Seat(
    Item(-index-1,"floor",point,0f,0f,0f),point,0f,0f,false,id,false,state
)

fun Floor.snapshot():Floor{
    val cloned=items.associate{it.id to it.copy()}
    return Floor(name,cloned.values.toList(),seats.map{s->s.copy(owner=cloned[s.owner.id]?:s.owner.copy())},events)
}

fun Floor.staged(mode:Int):Floor{
    val result=snapshot()
    val people=seats.filter{it.who!=""}
    fun order(s:Seat)=when(mode){
        0->if(s.desk)0 else if(s.meeting)2 else 1
        1->if(s.meeting)0 else if(s.desk)1 else 2
        else->if(s.desk)2 else if(s.meeting)1 else 0
    }
    val slots=seats.indices.sortedWith(compareBy<Int>{if(seats[it].standing)3 else order(seats[it])}
        .thenBy{seats[it].who==""}).take(people.size)
    val moving=seats.filterIndexed{i,s->s.who!="" && i !in slots}.iterator()
    result.seats.forEach{it.who="";it.state="idle"}
    for((i,slot) in slots.withIndex()){
        val s=result.seats[slot]
        s.who=seats[slot].who.ifEmpty{moving.next().who}
        s.state=when(mode){
            0->if(s.desk)listOf("working","thinking","working","reading")[i%4] else "reading"
            1->if(i==0)"celebrating" else if(i%4==0)"thinking" else "listening"
            else->listOf("celebrating","idle","celebrating","waiting")[i%4]
        }
    }
    return Floor(name,result.items,result.seats.filter{!it.standing || it.who!=""},events)
}

private fun JSONObject.requireInt(field:String):Int{
    val v=get(field)
    require(v is Number && v.toDouble()==v.toInt().toDouble())
    return v.toInt()
}
private fun JSONObject.coordinate(field:String):Float{
    val v=get(field)
    require(v is Number && v.toFloat().isFinite())
    return v.toFloat()
}
private fun JSONArray.strings()=List(length()){getString(it)}

class Rooms(data:JSONObject,scene:JSONObject){
    val cast=scene.getJSONArray("cast").mapObjects{it.getString("id")}.toSet()
    private val specs=data.getJSONObject("specs")
    val types=specs.keys().asSequence().associateWith{k->
        val s=specs.getJSONObject(k)
        Spec(k,s.getString("label"),s.n("w"),s.n("d"),s.n("h"),s.getString("finish"),
            s.getJSONArray("styles").strings(),s.getJSONArray("seats").mapObjects{a->
                Anchor(Point(a.n("x"),a.n("z")),a.n("y"),a.n("yaw"),a.optBoolean("meeting"),a.optBoolean("desk"))
            },s.optBoolean("native"))
    }
    val states=data.getJSONArray("states").strings()
    val finishes=data.getJSONObject("finishes").let{all->
        all.keys().asSequence().associateWith{k->
            val a=all.getJSONArray(k)
            Tint(a.getInt(0),FloatArray(3){a.n(1+it)})
        }
    }
    private val presets=scene.getJSONArray("floors")
    val count=presets.length()
    private val names=presets.mapObjects{it.getString("name")}
    private val events=presets.mapObjects{f->f.getJSONArray("events").mapObjects{e->
        Event(e.getString("name"),e.getString("lead"),e.getInt("count"))
    }}
    fun seats(items:List<Item>)=items.flatMap{types.getValue(it.type).seats(it)}
    fun preset(index:Int):Floor{
        val preset=presets.getJSONObject(index)
        val j=JSONObject()
        j.put("items",preset.getJSONArray("items"))
        val p=JSONArray()
        preset.getJSONArray("seats").mapObjects{s->p.put(if(s.optString("id")!="")s else JSONObject.NULL)}
        j.put("people",p)
        return read(index,j)
    }
    fun defaults()=List(count){preset(it)}

    fun rearrange(f:Floor,next:List<Item>):Floor{
        val old=f.seats.filterNot{it.standing}.groupBy{it.owner.id}
        val occupants=HashSet<String>()
        val assigned=next.flatMap{item->
            types.getValue(item.type).seats(item).mapIndexed{j,seat->
                old[item.id]?.getOrNull(j)?.let{p->
                    seat.who=p.who;seat.state=p.state
                    if(seat.who!="")occupants.add(seat.who)
                }
                seat
            }
        }.toMutableList()
        for(lost in f.seats.filter{it.who!="" && it.who !in occupants}){
            val free=assigned.filter{it.who==""}.minByOrNull{it.at.distance(lost.at)}
            if(free!=null){free.who=lost.who;free.state=lost.state}
            else assigned.add(standing(assigned.size,lost.at,lost.who,lost.state))
        }
        return Floor(f.name,next,assigned,f.events)
    }
    fun reset(index:Int,f:Floor):Floor{
        val original=preset(index)
        return rearrange(f,original.items)
    }
    fun read(index:Int,j:JSONObject):Floor{
        require(j.getJSONArray("items").length()<=MAX_PIECES)
        val ids=HashSet<Long>()
        val keySet=j.getJSONArray("items").mapObjects{it.getLong("id")}.toSet()
        var alias=1
        val items=j.getJSONArray("items").mapObjects{o->
            val key=o.getLong("id")
            require(key in 1..9007199254740990L && ids.add(key) && o.get("id") is Number && key.toDouble()==o.getDouble("id"))
            val id=if(key<=Int.MAX_VALUE)key.toInt() else{
                while(alias.toLong() in keySet)alias++
                alias++
                alias-1
            }
            val spec=types.getValue(o.getString("type"))
            val color=o.getString("finish")
            val style=if(o.isNull("style"))spec.style(id) else o.requireInt("style")
            val turn=o.requireInt("turn")
            require(turn in 0..7 && color in finishes && style in 0 until max(1,spec.styles.size))
            spec.create(id,Point(o.coordinate("x"),o.coordinate("z")),turn,color,style,key)
        }
        require(items.all{fits(it,items)}){"Furniture is outside the room or overlaps."}
        val slots=seats(items).toMutableList()
        val people=j.getJSONArray("people")
        val occupied=HashSet<String>()
        val size=slots.size
        require(people.length() in size..(size+cast.size))
        for(i in 0 until people.length()){
            if(people.isNull(i)){require(i<size);continue}
            val player=people.getJSONObject(i)
            val id=player.getString("id")
            val state=player.getString("state")
            require(id in cast && occupied.add(id) && state in states)
            if(i<size){
                require(player.isNull("spot"))
                slots[i].who=id;slots[i].state=state
            }else{
                val spot=player.getJSONObject("spot")
                val p=Point(spot.coordinate("x"),spot.coordinate("z"))
                require(p.x in -west..east && abs(p.z)<=north)
                slots.add(standing(i,p,id,state))
            }
        }
        return Floor(names[index],items,slots,events[index])
    }
    fun write(floor:Floor,web:Boolean=false):JSONObject{
        fun point(p:Point)=JSONObject().put("x",p.x.toDouble()).put("z",p.z.toDouble())
        val items=JSONArray();val people=JSONArray()
        for(item in floor.items){
            if(web && types.getValue(item.type).native)continue
            val o=point(item.at).put("id",item.key).put("type",item.type).put("turn",item.turn).put("finish",item.finish)
            if(types.getValue(item.type).styles.isNotEmpty())o.put("style",item.style)
            items.put(o)
        }
        for(s in floor.seats){
            if(s.who==""){if(!s.standing)people.put(JSONObject.NULL);continue}
            val p=JSONObject().put("id",s.who).put("state",s.state)
            if(s.standing)p.put("spot",point(s.at))
            people.put(p)
        }
        return JSONObject().put("items",items).put("people",people)
    }
    fun encode(rooms:List<Floor>,web:Boolean=false):String{
        val floors=JSONArray()
        rooms.take(if(web)5 else count).forEach{floors.put(write(it,web))}
        return JSONObject().put("version",if(web)6 else 7).put("rooms",floors).toString()
    }
    fun legacy(old:Map<String,*>,adjusted:(String,Int)->Unit={_,_->}):List<Floor>{
        val base=defaults()
        val used=HashSet<String>()
        for(f in base){
            val name=f.name
            for(item in f.items){
                val prefix="$name-${item.id}"
                val x=old["$prefix-x"] as? Float?:continue
                val z=old["$prefix-z"] as? Float?:continue
                if(x.isFinite() && z.isFinite())item.at=Point(x,z)
            }
            // Older builds used an axis-aligned fit test, so validate only
            // after applying the entire layout, including swaps.
            if(!f.items.all{fits(it,f.items)}){
                // Early two-room builds used different coordinates and a
                // tighter desk. Leave every nonintersecting record intact.
                val desired=f.items.associate{it.id to it.at}
                val placed=mutableListOf<Item>()
                val baseFloor=Floor(f.name,placed,emptyList())
                val remaining=mutableListOf<Item>()
                val order=f.items.sortedWith(compareBy<Item>{it.at!=it.origin}.thenByDescending{it.w*it.d})
                for(o in order)if(fits(o,placed))placed+=o else remaining+=o
                val repaired=remaining.all{o->
                    val candidate=baseFloor.placeNear(o)?:baseFloor.placeNear(o,o.origin)
                    if(candidate!=null){o.at=candidate.at;placed+=o}
                    candidate!=null
                }
                if(!repaired)for(o in f.items)o.at=o.origin
                adjusted(name,f.items.count{desired[it.id]!=it.at})
                check(f.items.all{fits(it,f.items)})
            }
            f.seats.forEachIndexed{i,s->
                val id=old["$name-seat-$i"] as? String?:s.who
                val state=old["$name-state-$i"] as? String?:s.state
                s.who=if(id in cast && used.add(id))id else ""
                if(state in states)s.state=state
            }
        }
        return base
    }
    fun decode(raw:String,current:List<Floor>?=null):List<Floor>{
        require(raw.length<=MAX_ROOM_BYTES)
        val j=JSONObject(raw)
        val base=(current?:defaults()).map{it.snapshot()}
        val incoming=when{
            j.has("items")->mapOf(1 to read(1,j))
            j.optInt("version") in 6..7->{
                val rooms=j.getJSONArray("rooms")
                val n=if(j.getInt("version")==6 || rooms.length()==5)5 else count
                require(rooms.length()==n)
                (0 until n).associateWith{read(it,rooms.getJSONObject(it))}
            }
            else->error("Unsupported layout version")
        }
        // A web export can include the same guest on different floors. For
        // transfers there must be a unique seat. A supplied loft takes priority.
        val order=(incoming.keys.sortedBy{it!=1}+base.indices.filter{it !in incoming})
        val used=HashSet<String>()
        val result=base.toMutableList()
        for(i in order){
            val f=incoming[i]?:base[i]
            for(s in f.seats)if(s.who!="" && !used.add(s.who)){s.who="";s.state="idle"}
            result[i]=Floor(f.name,f.items,f.seats.filter{!it.standing || it.who!=""},f.events)
        }
        return result
    }
}
