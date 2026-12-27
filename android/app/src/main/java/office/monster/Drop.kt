package office.monster

import kotlin.math.*

data class Landing(val at:Point,val y:Float,val support:Item?=null,val off:Float=0f,val w:Float=0f,val d:Float=0f){
    fun supported(point:Point):Boolean{
        val o=support?:return false
        val center=o.local(0f,off)
        val lip=if(o.type=="sofa").54f else .21f
        val u=point.x-center.x;val v=point.z-center.z
        return abs(u*cos(o.angle)-v*sin(o.angle))<w+lip && abs(u*sin(o.angle)+v*cos(o.angle))<d+lip
    }
}
private val surfaces=mapOf(
    "desk" to floatArrayOf(1.15f,1.97f,.71f,.96f),"meeting" to floatArrayOf(1.24f,3.15f,1.05f,0f),
    "table" to floatArrayOf(.64f,1.32f,.8f,0f),"sofa" to floatArrayOf(.79f,2.64f,1.22f,0f),
    "ottoman" to floatArrayOf(.93f,1f,1f,0f),"cart" to floatArrayOf(1.49f,1.72f,.79f,0f),
    "shelf" to floatArrayOf(2.18f,1.92f,.58f,0f)
)
fun Floor.support(catalog:Rooms,ray:(Float)->Point):Landing{
    var top=Landing(ray(0f),0f)
    for(item in items){
        if(item.type=="rug")continue
        val shape=surfaces[item.type]
        val y=shape?.get(0)?:catalog.types.getValue(item.type).h
        if(y<=top.y)continue
        val w=shape?.get(1)?:item.w*.5f
        val d=shape?.get(2)?:item.d*.5f
        val off=shape?.get(3)?:0f
        val center=item.local(0f,off);val p=ray(y)
        val a=p.x-center.x;val b=p.z-center.z
        if(abs(a*cos(item.angle)-b*sin(item.angle))<=w && abs(a*sin(item.angle)+b*cos(item.angle))<=d)
            top=Landing(p,y,item,off,w,d)
    }
    return top
}
fun Floor.aisle(start:Point,ignore:Seat?=null):Point?{
    for(r in 0..43)for(i in 0..r*6){
        val a=i*PI*2/(6*r+1)
        val p=Point(round((start.x+sin(a.toFloat())*r*.38f)*4)/4,round((start.z+cos(a.toFloat())*r*.38f)*4)/4)
        if(p.x !in -21.85f..31.6f || abs(p.z)>13.9f || p.x>21.8f && p.z< -8f)continue
        if(items.any{it.blocks(p,.88f)})continue
        if(seats.any{it!==ignore && it.who!="" && it.at.distance(p)<1.88f})continue
        return p
    }
    return null
}

data class FallPose(val at:Point,val y:Float,val roll:Float,val yaw:Float,val squash:Float)
class Drop(val id:String,val start:Float,top:Landing,val landing:Point){
    private val frames=ArrayList<FallPose>()
    private val rate=120
    val duration get()=frames.lastIndex.toFloat()/rate
    init{
        val dt=1f/rate
        val distance=landing.distance(top.at)
        val sign=if(landing.x<top.at.x)-1 else 1
        var y=top.y+1.65f;var vy=0f;var speed=0f;var travel=0f
        var roll=0f;var spin=0f;var squash=0f
        var sliding=false;var impact=-1
        for(i in 0 until 720){
            val p=top.at.mix(landing,if(distance>0f)travel/distance else 1f)
            val h=if(top.supported(p))top.y else 0f
            val age=if(impact<0)0f else (i-impact)*dt
            val shake=sin(PI.toFloat()*((age-.47f)/.52f).coerceIn(0f,1f))
            frames+=FallPose(p,y,roll+shake*.17f*sin(age*40f),shake*.42f*sin(age*32f),squash)
            if(age>1f && distance-travel<.008f && y<.005f)break
            vy-=20*dt
            y+=vy*dt
            squash*=.85f
            if(y<=h && vy<0){
                if(vy< -1.2f)squash=min(.29f,-vy*.032f)
                y=h
                vy=if(vy< -1.2f)-vy*(if(h>0).22f else .26f) else 0f
                if(!sliding){sliding=true;speed=min(3.4f,distance*3)}
                if(h==0f && impact<0)impact=i
            }
            if(sliding){
                val gap=distance-travel
                speed+=min(22f,60*gap-14*speed)*dt
                travel=min(distance,travel+max(0f,speed)*dt)
            }
            val tilt=when{top.y<=0 || !sliding->0f;impact<0 && h>0->.28f;impact<0->1.3f;age<.18f->1.22f;else->0f}
            spin+=(115*(sign*tilt-roll)-17*spin)*dt
            roll+=spin*dt
        }
        frames+=FallPose(landing,0f,0f,0f,0f)
    }
    fun at(time:Float)=frames[((time-start)*rate).roundToInt().coerceIn(frames.indices)]
}
