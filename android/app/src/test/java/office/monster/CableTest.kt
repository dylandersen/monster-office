package office.monster

import org.junit.Assert.*
import org.junit.Test
import kotlin.math.*

class CableTest{
    @Test fun lensSelectsAllVisibleFloorsAfterZoomAndPan(){
        for(view in -3..-1){
            val lens=Lens(Point(52f,-4f),30.86f,.158f,.246f,5.6f)
            for(i in Campus.floors(view)){
                for(x in listOf(-21f,1f,26f)){
                    val dx=Campus.offset(i)+x-lens.at.x
                    val z=-lens.at.z
                    val h=Campus.local(i)*Campus.RISE+3f-lens.height
                    val u=(dx*cos(lens.yaw)-z*sin(lens.yaw))*lens.scale
                    val v=((dx*sin(lens.yaw)+z*cos(lens.yaw))*sin(lens.pitch)-h*cos(lens.pitch))*lens.scale
                    assertEquals(i,lens.pick(view,u,v))
                }
            }
        }
    }
    @Test fun occupiedCarAndTripMatchInBothDirections(){
        for(forward in listOf(true,false)){
            val start=if(forward)2 else 6
            val end=if(forward)6 else 2
            fun room(index:Int):Floor{
                val x=if(Campus.port(index))-17f else 17f
                val item=Item(1,"desk",Point(x,7f),4f,3f,0f)
                return Floor("test",listOf(item),listOf(Seat(item,item.at,.8f,0f,false,if(index==start)"sol" else "",true)))
            }
            val trip=plan(List(8){room(it)},start,end,"sol")!!
            val car=CableCar()
            car.tick(11f,null,0f,false)
            car.start(11f)
            var prev=car.position
            for(frame in 0..(trip.finish*120).toInt()){
                val t=frame/60f
                val e=min(t,trip.finish*2-t)
                car.tick(11f+t,trip,e,t>trip.finish)
                assertTrue(abs(car.position-prev)<.012f)
                prev=car.position
                if(trip.aboard(e)){
                    val p=trip.point(e)
                    assertEquals(0f,p.distance(Campus.car(car.position)),.0001f)
                    assertEquals(Campus.elevation(car.position),trip.level(e),.0001f)
                }
            }
        }
    }
}
