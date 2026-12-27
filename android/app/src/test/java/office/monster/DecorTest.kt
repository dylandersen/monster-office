package office.monster

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import java.io.File

class DecorTest{
    private val dir=File("build/clay")
    private val scene=JSONObject(File(dir,"office.json").readText())
    private val catalog=Rooms(JSONObject(File(dir,"catalog.json").readText()),scene)
    @Test fun allStylesAndColorsAssembleIntoFiniteGeometry(){
        val dressing=Dressing(catalog){File(dir,it).readBytes()}
        val meshes=scene.getJSONArray("meshes").length()
        val origin=Point(0f,0f)
        for((type,s) in catalog.types){
            assertTrue(File(dir,"catalog-$type.webp").length()>200)
            for(style in 0 until s.styles.size.coerceAtLeast(1)){
                val items=catalog.finishes.keys.mapIndexed{i,c->s.create(i+1,origin,i%8,c,style)}
                val f=Floor("test",items,emptyList())
                val buckets=dressing.build(1,f)
                val owners=HashSet<Int>()
                for((key,b) in buckets){
                    assertTrue(key.mesh in 0 until meshes)
                    assertEquals(0,b.remaining()%20)
                    while(b.hasRemaining()){
                        owners.add(b.get().toInt())
                        repeat(19){assertTrue(b.get().isFinite())}
                    }
                }
                assertTrue(type,owners.containsAll(items.map{it.id}))
            }
        }
    }
    @Test fun addStyleCopyUndoRedoAndRemoveOnEveryLevel(){
        val floors=catalog.defaults().toMutableList()
        val editor=Decorator(catalog,floors)
        for(i in floors.indices){
            editor.open(i)
            val before=catalog.encode(floors)
            assertTrue(editor.add("plant",Point(0f,0f)))
            assertTrue(editor.change(finish="clay",style=1))
            assertTrue(editor.change(turn=1))
            assertEquals(1,editor.piece!!.turn)
            assertTrue(editor.add("plant",editor.piece!!.at,true))
            val copy=editor.piece!!
            assertEquals("clay",copy.finish);assertEquals(1,copy.style)
            val fresh=catalog.encode(floors)
            assertTrue(editor.remove())
            assertTrue(editor.undo(false))
            assertEquals(fresh,catalog.encode(floors))
            repeat(4){assertTrue(editor.undo(false))}
            assertEquals(before,catalog.encode(floors))
            repeat(4){assertTrue(editor.undo(true))}
            assertEquals(fresh,catalog.encode(floors))
            assertEquals(fresh,catalog.encode(catalog.decode(fresh)))
        }
    }
    @Test fun dropsClearFurnitureAndSettleOnTheFloor(){
        val floors=catalog.defaults().toMutableList()
        val editor=Decorator(catalog,floors)
        for((i,f) in floors.withIndex()){
            editor.open(i)
            val person=f.seats.first{it.who.isNotEmpty()}
            val id=person.who
            val target=f.items.firstOrNull{it.type=="table"}?:f.items.first{it.type!="rug"}
            val top=f.support(catalog){target.at}
            assertNotNull(top.support);assertTrue(top.y>0)
            val end=f.aisle(top.at,person)!!
            assertTrue(f.items.none{it.blocks(end,.71f)})
            val drop=Drop(id,10f,top,end)
            assertTrue(drop.duration in 1f..6f)
            assertEquals(end,drop.at(10f+drop.duration).at)
            assertEquals(0f,drop.at(10f+drop.duration).y,.00001f)
            var squish=false
            for(frame in 0..(drop.duration*120).toInt()){
                val pose=drop.at(10f+frame/120f)
                assertTrue(pose.y>=0 && pose.roll.isFinite())
                if(pose.squash>0f)squish=true
            }
            assertTrue(squish)
            editor.beginDrag();editor.drop(person,end);editor.finishDrag()
            val saved=catalog.decode(catalog.encode(floors))
            assertEquals(end,saved[i].seats.single{it.who==id}.at)
            assertTrue(editor.undo(false))
            assertFalse(floors[i].seats.any{it.standing})
        }
    }
    @Test fun stageLayoutsNeverDuplicatePeople(){
        for(f in catalog.defaults())for(i in 0..2){
            val result=f.staged(i)
            assertEquals(f.seats.map{it.who}.sorted(),result.seats.map{it.who}.sorted())
            assertEquals(result.seats,catalog.read(0,catalog.write(result)).seats)
        }
    }
}
