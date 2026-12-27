package office.monster

import kotlin.math.*

/** Camera lives in continuous world space so that the cab, the tram and
 * the viewer all agree about where two towers of different heights meet. */
data class Lens(val at:Point,val height:Float,val yaw:Float,val pitch:Float,val scale:Float){
    fun move(to:Lens,t:Float):Lens{
        val f=Campus.ease(t)
        return Lens(at.mix(to.at,f),height+(to.height-height)*f,yaw+(to.yaw-yaw)*f,
            pitch+(to.pitch-pitch)*f,scale*(to.scale/scale).pow(f))
    }
    /** Choose the nearest projected floor center after undoing camera yaw
     * and the vertical component of the sightline. Input is relative to center. */
    fun pick(view:Int,screenX:Float,screenY:Float):Int{
        val dx=screenX/scale
        val x=at.x+dx/cos(yaw)
        val port=when(view){
            Campus.HEADQUARTERS->false
            Campus.LANTERN->true
            else->x>(Campus.WEST_STATION+Campus.EAST_STATION)*.5f
        }
        val above=height+(tan(yaw)*dx*sin(pitch)-screenY/scale)/cos(pitch)
        val index=((above-2.61f)/Campus.RISE).roundToInt()
        return if(port)index.coerceIn(0,2)+Campus.FIRST_PORT else index.coerceIn(0,4)
    }
}
class JourneyCamera{
    var last:Lens?=null
        private set
    private var origin:Lens?=null
    private var since=0f
    private var length=0f
    val moving get()=origin!=null
    fun cancel(){origin=null}
    fun glide(time:Float,duration:Float=.53f){
        origin=last;since=time;length=duration
    }
    fun resolve(target:Lens,t:Float):Lens{
        val from=origin
        val value=if(from==null || t>=since+length){
            origin=null;target
        }else from.move(target,(t-since)/length)
        last=value
        return value
    }
}
