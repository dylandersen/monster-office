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
    val catalog=Rooms(json("catalog.json"),data)
    val originals=catalog.defaults()
    var recovered=false
    var adjusted=0
        private set
    val floors:MutableList<Floor> = load().toMutableList()

    private fun load():List<Floor>{
        for(key in listOf("campus","previousCampus")){
            val raw=prefs.getString(key,null)?:continue
            runCatching{catalog.decode(raw,originals)}.onFailure{
                android.util.Log.w("RoomLedger","Unreadable $key at ${it.stackTrace.firstOrNull()}")
            }.getOrNull()?.let{return it}
            recovered=true
        }
        val legacy=runCatching{catalog.legacy(prefs.all){name,n->
            adjusted+=n
            android.util.Log.i("RoomLedger","Repaired $n old placements in $name")
        }}.getOrElse{
            android.util.Log.w("RoomLedger","Legacy import rejected at ${it.stackTrace.firstOrNull()}")
            recovered=true;originals.map{f->f.snapshot()}
        }
        if(!recovered)prefs.edit{putString("campus",catalog.encode(legacy))}
        return legacy
    }
    fun save(){
        val before=prefs.getString("campus",null)
        val now=catalog.encode(floors)
        if(before==now)return
        prefs.edit{
            if(!recovered)putString("previousCampus",before)
            putString("campus",now)
        }
        recovered=false
    }
}
