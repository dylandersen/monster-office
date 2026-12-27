package office.monster

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/** Cosmetics that cost real money are never granted by a save or a layout import. */
object Save {
    fun encode(book:Book):String=with(book){
        JSONObject().apply {
            put("version",1)
            put("xp",xp);put("buttons",buttons);put("wins",wins)
            put("scores",JSONObject(scores));put("bonds",JSONObject(bonds))
            put("supplies",JSONObject(supplies));put("shifts",JSONObject(shifts));put("studios",JSONObject(studios))
            put("looks",JSONObject().apply{
                for((id,look) in looks)put(id,JSONArray(listOf(look.hat,look.dye)))
            })
            put("crafted",JSONArray(crafted));put("stamps",JSONArray(stamps));put("moments",JSONArray(moments))
            put("roster",JSONArray(roster));put("seenTips",JSONArray(seenTips));put("tracks",JSONArray(unlockedTracks))
            put("daily",daily);put("mask",dailyCleared);put("days",days)
            put("record",record);put("welcomed",welcomed)
            round?.let{run->
                put("round",JSONObject().apply {
                    put("kind",run.job.kind.name);put("index",run.job.index)
                    put("serial",run.job.serial);put("day",run.job.day)
                    put("crew",JSONArray(run.crew));put("actions",JSONArray(run.actions))
                    put("hints",run.hints);put("resets",run.resets);put("id",run.id)
                })
            }
        }.toString()
    }
    private fun JSONObject.numbers(key:String,maxValue:Int=10_000_000):Map<String,Int> {
        val data=optJSONObject(key)?:return emptyMap()
        return data.keys().asSequence().associateWith{data.getInt(it).coerceIn(0,maxValue)}
    }
    private fun JSONObject.list(key:String):List<String>{
        val a=optJSONArray(key)?:return emptyList()
        return List(a.length()){a.getString(it)}
    }
    fun decode(raw:String):Book{
        require(raw.length<=1_000_000)
        val json=JSONObject(raw)
        require(json.getInt("version")==1)
        val looks=json.optJSONObject("looks")
        val record=json.optLong("record",0).coerceAtLeast(0)
        val partial=json.optJSONObject("round")?.let{j->
            // A replay format change must never discard the rest of the save.
            runCatching{
                val job=Job(JobKind.valueOf(j.getString("kind")),j.getInt("index"),j.getLong("day"),j.getInt("serial"))
                val a=j.getJSONArray("actions")
                require(job.valid() && a.length()<=8192)
                val crew=j.list("crew").filter{it in Letters.byId}.distinct().take(2)
                require(crew.isNotEmpty() && j.getLong("id")==record)
                val run=Round(job,crew,List(a.length()){a.getInt(it)},j.getInt("hints"),j.getInt("resets"),record)
                require(run.replay(job.puzzle())!=null)
                run
            }.getOrNull()
        }
        return Book(
            xp=json.getInt("xp").coerceIn(0,100_000_000),buttons=json.getInt("buttons").coerceIn(0,100_000_000),
            wins=json.getInt("wins").coerceIn(0,100_000_000),
            scores=json.numbers("scores",3).filter{it.key in Letters.byId && it.value>0},
            bonds=json.numbers("bonds",20).filterKeys{it in Letters.byId},
            supplies=json.numbers("supplies"),shifts=json.numbers("shifts"),studios=json.numbers("studios",3),
            looks=looks?.keys()?.asSequence()?.filter{it in Letters.byId}?.associateWith{id->
                val a=looks.getJSONArray(id);Look(a.optString(0),a.optString(1))
            }?:emptyMap(),crafted=json.list("crafted").filter{(Wardrobe.hatByKey[it]?.cost?:0)>0}.toSet(),
            stamps=json.list("stamps").toSet(),moments=json.list("moments").toSet(),
            roster=json.list("roster").filter{it in Letters.byId}.distinct().take(2),
            daily=json.optLong("daily",-1),dailyCleared=json.optInt("mask",0) and 7,days=json.optInt("days",0),
            record=record,round=partial,welcomed=json.optBoolean("welcomed"),
            seenTips=json.list("seenTips").toSet(),unlockedTracks=json.list("tracks").toSet()
        )
    }
}

/** Store the last complete state and its predecessor in the same atomic preferences write. */
class Journal(context:Context){
    private val prefs=context.getSharedPreferences("journal",Context.MODE_PRIVATE)
    private var current:String?=null
    var recovery=false
        private set
    fun load():Book{
        for(key in listOf("now","before")){
            val raw=prefs.getString(key,null)?:continue
            runCatching{Save.decode(raw)}.getOrNull()?.let{current=raw;return it}
            recovery=true
        }
        return Book()
    }
    fun write(book:Book){
        val json=Save.encode(book)
        if(json==current)return
        prefs.edit().putString("before",current).putString("now",json).apply()
        current=json
    }
}
