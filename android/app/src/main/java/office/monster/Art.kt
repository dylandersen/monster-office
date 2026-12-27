package office.monster

import android.content.Context
import androidx.core.content.edit
import org.json.*
import kotlin.math.*

fun JSONArray.n(i:Int)=getDouble(i).toFloat()
fun JSONObject.n(key:String)=getDouble(key).toFloat()
fun <T> JSONArray.mapObjects(fn:(JSONObject)->T)=List(length()){fn(getJSONObject(it))}
data class Monster(val id:String,val name:String,val line:String,val trick:String,val family:String,val compact:Int,val mesh:Int,val scale:Float,
                   val base:Float,val h:Float,val w:Float,val cx:Float,val eye:Float,val rgb:FloatArray)
class Art(val context:Context){
    fun json(name:String)=JSONObject(context.assets.open(name).bufferedReader().use { it.readText() })
    val data=json("office.json")
    val cast=data.getJSONArray("cast").mapObjects { j->
        Monster(j.getString("id"),j.getString("name"),j.getString("description"),j.optString("trick"),j.getString("family"),j.getInt("compact"),j.getInt("mesh"),
            j.n("scale"),j.n("base"),j.n("h"),j.n("w"),j.n("cx"),j.n("eye"),FloatArray(3){ j.getJSONArray("rgb").n(it) })
    }.associateBy { it.id }
    private val prefs=context.getSharedPreferences("rooms",Context.MODE_PRIVATE)
    val floors=data.getJSONArray("floors").mapObjects { j->
        val name=j.getString("name")
        val items=j.getJSONArray("items").mapObjects {
            val p=Point(it.n("x"),it.n("z"))
            val id=it.getInt("id")
            Item(id,it.getString("type"),p,it.n("w"),it.n("d"),it.n("turn")*PI.toFloat()/4,
                Point(prefs.getFloat("$name-$id-x",p.x),prefs.getFloat("$name-$id-z",p.z)))
        }
        var i=0
        Floor(name,items,j.getJSONArray("seats").mapObjects { s->
            Seat(items.first{it.id==s.getInt("owner")},Point(s.n("x"),s.n("z")),s.n("y"),s.n("yaw"),
                s.optBoolean("meeting"),prefs.getString("$name-seat-"+i++,s.optString("id")).orEmpty(),s.optBoolean("desk"),
                prefs.getString("$name-state-"+(i-1),s.optString("state","idle"))?:"idle")
        },j.getJSONArray("events").mapObjects { e-> Event(e.getString("name"),e.getString("lead"),e.getInt("count")) })
    }
    fun save(){
        prefs.edit {
            for(f in floors){
                f.items.forEach { putFloat("${f.name}-${it.id}-x",it.at.x).putFloat("${f.name}-${it.id}-z",it.at.z) }
                f.seats.forEachIndexed { i,s-> putString("${f.name}-seat-$i",s.who).putString("${f.name}-state-$i",s.state) }
            }
        }
    }
}
