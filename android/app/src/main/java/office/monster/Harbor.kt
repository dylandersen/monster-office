package office.monster

import kotlin.math.*

/** The rail is independent of the rider. An empty car can coast back
 * between trips, or go to the passenger's platform before the walk ends. */
class CableCar{
    private var initial=0f
    private var anchor=0f
    var position=0f
        private set
    fun start(t:Float){
        initial=position
        anchor=t
    }
    fun tick(t:Float,trip:Trip?,elapsed:Float,reverse:Boolean){
        if(trip?.tram==true){
            val begin=trip.fraction(0f)
            val f=if(reverse)1f else Campus.ease((t-anchor)/min(Campus.CROSSING,trip.sail-2.37f).coerceAtLeast(.05f))
            position=if(elapsed<trip.sail)initial+(begin-initial)*f else trip.fraction(elapsed)
        }else{
            val age=(t-anchor).coerceAtLeast(0f)
            val destination=if(initial<.5f)1f else 0f
            val first=Campus.CROSSING*abs(destination-initial)
            position=if(age<first+4f)initial+(destination-initial)*Campus.ease((age-4f)/first.coerceAtLeast(.01f))
            else {
                val period=Campus.CROSSING+5f
                val x=(age-first-4f)%(2*period)
                val f=Campus.ease(((x%period)-5f)/Campus.CROSSING)
                if(x<period)destination+(1f-2*destination)*f else (1f-destination)+(2*destination-1f)*f
            }
        }
    }
}
class Harbor(private val ball:Int,private val box:Int,private val dock:Int,private val skycar:Int,
             private val paint:(Int,Int,Float,Float,Float,Float,Float,Float,Float,Float,Float)->Unit){
    private val white=0xffffff
    private val cream=0xfff1c5
    private val gold=0xffbf42
    private val blue=0x4b9cab
    private val ink=0x142f39
    private val red=0xdc4f38
    private val rose=0xff9b8d
    private val teal=0x215355
    private val butter=0xffde89
    val car=CableCar()
    private fun b(color:Int,x:Float,y:Float,z:Float,w:Float,h:Float,d:Float,angle:Float=0f,yaw:Float=0f)=
        paint(box,color,x,y,z,w,h,d,angle,yaw,0f)
    private fun o(color:Int,x:Float,y:Float,z:Float,w:Float,h:Float=w,d:Float=w,angle:Float=0f,yaw:Float=0f,pitch:Float=0f)=
        paint(ball,color,x,y,z,w,h,d,angle,yaw,pitch)
    fun station(i:Int){
        if(i!=Campus.LAB && i!=Campus.TIDE)return
        val x=Campus.station(i)-Campus.offset(i)
        val s=if(i==Campus.TIDE)-1 else 1
        paint(dock,white,x,0f,13.6f,1f,1f,1f,0f,0f,0f)
        b(teal,x-4.32f*s,-.265f,13.61f,2.14f,.417f,2.17f)
        b(gold,x-4.32f*s,-.079f,13.61f,2.14f,.095f,2.18f)
        for(j in -5..5)b(if(j%2==0)0xbe8751 else 0xce985e,x-4.21f*s,-.035f,13.61f+j*.18f,1.94f,.066f,.166f)
        for(sign in -1..1 step 2){
            val p=x+sign*3.55f
            b(teal,p,2.96f,16.177f,.285f,6.06f,.276f)
            b(gold,p,6.144f,16.182f,.412f,.44f,.384f)
            o(cream,p,6.562f,16.188f,.497f)
            b(ink,p,5.827f,14.17f,.167f,.189f,4.195f)
            b(red,x+1.38f*sign,.71f,15.86f,.267f,1.36f,.268f)
            b(cream,x+1.38f*sign,1.21f,15.86f,.284f,.216f,.29f)
            for(y in 1..2)b(teal,x+2.445f*sign,y*.65f,15.92f,2.196f,.15f,.161f)
        }
        // Tall cable stays at each outer edge support the moving wires.
        val jack=x-3.55f*s
        b(ink,jack,3.27f,16.19f,.242f,6.89f,.233f)
        b(teal,jack,5.16f,17.19f,.249f,.316f,2.589f)
        o(gold,jack,5.11f,Campus.RAIL_Z,.549f,.548f,.578f)
        b(teal,x-s*1.785f,4.752f,Campus.RAIL_Z,3.79f,.102f,.111f)
        for(j in -4..4)b(if(j%2==0)gold else ink,x+.217f*j,.008f,16.07f,.216f,.023f,.34f)
    }
    fun rail(full:Boolean,port:Boolean){
        val pieces=18
        for(j in 0 until pieces){
            if(!full && (port && j<pieces/2 || !port && j>pieces/2))continue
            val a=j.toFloat()/pieces
            val z=(j+1f)/pieces
            val x=Campus.car((a+z)*.5f).x
            val height=Campus.elevation(a)*Campus.RISE+4.75f
            val delta=(Campus.elevation(z)-Campus.elevation(a))*Campus.RISE
            val length=(Campus.EAST_STATION-Campus.WEST_STATION)/pieces
            b(ink,x,height+delta*.5f,Campus.RAIL_Z,hypot(length,delta)+.046f,.108f,.104f,atan2(delta,length))
        }
    }
    fun coach(gap:Float){
        val f=car.position
        val x=Campus.car(f).x
        val y=Campus.elevation(f)*Campus.RISE-1.606f
        val z=Campus.RAIL_Z
        paint(skycar,white,x,y,z,1f,1f,1f,0f,0f,0f)
        for(s in -1..1 step 2){
            val u=x+s*(.41f+gap*.81f)
            b(teal,u,y+2.92f,z-1.63f,.826f,2.699f,.115f)
            b(0x9fe3d0,u,y+3.22f,z-1.549f,.676f,1.64f,.058f)
            b(gold,u-.339f*s,y+2.92f,z-1.531f,.067f,2.464f,.037f)
            b(gold,x+s*1.3f,y+3.929f,z+1.473f,1.025f,.102f,.117f)
        }
        b(if(gap>.7f)0x3de8a5 else butter,x,y+4.185f,z+1.981f,.717f,.143f,.128f)
    }
    fun wildlife(i:Int,t:Float,near:Boolean){
        if(i==6){
            for(j in 0..if(near)12 else 4){
                val s=if(j%4==0)-1 else 1
                val x=s*((t*.9f+j*2.03f)%41f-20.5f)
                val y=4.7f+1.47f*sin(t*.69f+j*3.51f)+.51f*sin(j*2.1f)
                val wobble=sin(t*6.4f+j)
                val z=-14.638f+.23f*wobble
                val c=if(j%3==0)gold else if(j%2==0)cream else rose
                o(c,x,y,z,1.02f,.541f,.348f,wobble*.13f)
                o(c,x-.575f*s,y,z+.075f*wobble,.307f,.48f,.132f,wobble*.14f,wobble*.36f)
                if(near)o(ink,x+.231f*s,y+.073f,z+.148f,.097f)
            }
        }else if(i==7){
            for(j in 0..if(near)4 else 1){
                val x=(t*1.9f+7.431f*j)%54f-24f
                val y=8.45f+1.831f*sin(t*.62f+j*1.623f)
                val z=-8f+4.19f*cos(t*.529f+j*3.6f)
                val flap=.74f*sin(t*5.31f+j)
                o(white,x,y,z,1.207f,.356f,.466f)
                o(cream,x+.405f,y+.191f,z,.491f,.461f,.45f)
                o(gold,x+.733f,y+.159f,z,.361f,.124f,.199f)
                if(near)o(ink,x+.478f,y+.224f,z+.205f,.079f)
                for(s in -1..1 step 2){
                    o(white,x-.179f,y+.697f*sin(flap),z+.762f*s*cos(flap),.577f,.18f,1.647f,pitch=-s*flap)
                    o(ink,x-.248f,y+1.369f*sin(flap),z+1.37f*s*cos(flap),.367f,.111f,.492f,pitch=-s*flap)
                }
            }
        }
    }
}
