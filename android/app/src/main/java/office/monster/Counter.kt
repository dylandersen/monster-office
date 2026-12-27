package office.monster

import kotlin.math.*

/** Tabletop tools lie between the two crew members. Reactions use the actual
 * delivery step as a cue. No prerecorded views of the office are composited. */
class Counter(val ball:Int,val box:Int,val render:(Int,Int,Float,Float,Float,Float,Float,Float,Float,Float,Float)->Unit){
    private val green=0x276657
    private val ink=0x183d3b
    private val red=0xd95448
    private val pink=0xfb9084
    private val gold=0xffb237
    private val maize=0xffdd89
    private val aqua=0x65deca
    private val white=0xfff2cb
    private val plum=0x7064a9
    private val bark=0x995139
    private fun b(c:Int,x:Float,y:Float,z:Float,w:Float,h:Float,d:Float,tilt:Float=0f,yaw:Float=0f)=render(box,c,x,y,z,w,h,d,tilt,yaw,0f)
    private fun o(c:Int,x:Float,y:Float,z:Float,w:Float,h:Float=w,d:Float=w,tilt:Float=0f)=render(ball,c,x,y,z,w,h,d,tilt,0f,0f)
    private fun flower(x:Float,y:Float,z:Float,size:Float,phase:Float,col:Int){
        for(i in 0..4){
            val a=phase+i*1.256637f
            o(col,x+cos(a)*size*.6f,y+sin(a)*size*.6f,z,size*.8f,size*.83f,size*.46f)
        }
        o(maize,x,y,z+size*.23f,size*.88f,size*.88f,size*.62f)
    }
    private fun parcel(x:Float,y:Float,z:Float,s:Float,tilt:Float){
        b(0xe7a05c,x,y,z,.88f*s,.71f*s,.76f*s,tilt)
        b(red,x,y,z,.13f*s,.73f*s,.78f*s,tilt)
        b(red,x,y,z,.9f*s,.09f*s,.78f*s,tilt)
        for(i in listOf(-1,1))o(red,x+i*.11f*s,y+.4f*s,z,.27f*s,.13f*s,.1f*s,i*.35f)
    }
    fun paint(kind:Trade,t:Float,pulse:Float,step:Int,delivered:Boolean){
        val bob=sin(t*3f)
        b(ink,0f,.03f,.16f,1.28f,.19f,.94f)
        b(green,0f,.23f,.16f,1.19f,.37f,.91f)
        b(gold,0f,.41f,.16f,1.35f,.12f,1.05f)
        b(white,0f,.49f,.16f,1.38f,.09f,1.07f)
        for(j in -1..1)o(if(delivered || j==(step%3)-1)gold else ink,j*.22f,.22f,.63f,.12f,.12f,.06f)
        if(delivered){
            parcel(0f,1.02f+.15f*bob+pulse*.4f,.14f,1f,.13f*bob)
            for(i in 0..5){
                val a=i*1.0472f+t
                o(if(i%2==0)gold else aqua,.73f*cos(a),1.36f+sin(a*2f)*.32f,.62f*sin(a),.088f)
            }
            return
        }
        when(kind){
            Trade.ROUTE->{
                b(red,0f,.87f,.15f,.91f,.7f,.7f)
                b(0xff7962,0f,1.25f,.15f,1.06f,.14f,.8f)
                b(ink,0f,1f,.52f,.68f,.13f,.05f)
                b(maize,0f,.75f,.51f,.5f,.22f,.05f)
                b(gold,0f,1.39f,.14f,.51f,.18f,.41f)
                val y=1.57f+.06f*bob+pulse*.22f
                b(white,0f,y,.16f,.76f,.48f,.076f,bob*.19f)
                o(red,0f,y,.207f,.18f,.18f,.05f)
                b(bark,.52f,1.23f,.28f,.06f,.82f,.08f)
                b(gold,.66f,1.55f,.28f,.32f,.21f,.11f)
            }
            Trade.BAKERY->{
                o(aqua,0f,.57f,.11f,1.12f,.12f,.86f)
                for(i in 0..2){
                    val y=.69f+i*.27f+if(i==2)pulse*.28f else 0f
                    b(if(i==1)pink else gold,0f,y,.14f,.86f,.24f,.69f)
                    b(white,0f,y+.12f,.14f,.89f,.11f,.71f)
                    for(j in -1..1)o(white,j*.28f,y+.08f,.49f,.14f,.14f,.09f)
                }
                o(red,0f,1.51f+pulse*.32f,.17f,.32f)
                o(green,.11f,1.72f+pulse*.32f,.16f,.21f,.1f,.15f,.6f)
            }
            Trade.CHARGE->{
                b(plum,0f,.94f,.14f,1.06f,.81f,.76f)
                b(ink,0f,1f,.56f,.8f,.4f,.12f)
                for(i in -1..1)b(if(i==1 && step%3==0)green else aqua,i*.2f,1f,.636f,.12f,.26f,.06f)
                for(i in listOf(-1,1)){
                    b(ink,.26f*i,1.4f,.14f,.16f,.46f,.18f,i*.3f)
                    o(if(i>0)gold else pink,.31f*i,1.68f+.19f*pulse,.15f,.33f+.06f*bob)
                }
            }
            Trade.GROW->{
                b(0xd16b4c,0f,.75f,.13f,.76f,.42f,.66f)
                b(pink,0f,.94f,.13f,.91f,.14f,.72f)
                b(bark,0f,1f,.13f,.77f,.07f,.6f)
                for(i in -1..1){
                    val x=.36f*i+.04f*bob
                    val y=1.59f-.28f*abs(i)+.23f*pulse
                    b(green,x*.82f,(y+1)*.5f,.15f,.066f,y-1,.056f,-.27f*i)
                    flower(x,y,.22f+.05f*i,.26f+.06f*(1-abs(i)),t*.3f,if(i==0)white else pink)
                }
            }
            Trade.STARS->{
                b(plum,0f,.9f,.14f,1.04f,.69f,.73f)
                for(i in listOf(-1,1)){
                    o(ink,i*.25f,.91f,.53f,.42f,.42f,.13f)
                    o(aqua,i*.25f,.91f,.599f,.18f+pulse*.09f,.18f+pulse*.09f,.08f)
                }
                b(gold,0f,1.28f,.14f,1.15f,.12f,.83f)
                o(ink,0f,1.36f,.14f,.74f,.062f,.74f)
                o(pink,0f,1.4f,.14f,.22f,.06f,.22f)
                for(i in 0..2){
                    val y=1.69f+.09f*sin(i*3f+t*2)+pulse*.28f
                    o(if(i==step%3)gold else white,(i-1)*.36f,y,.1f,.17f,.13f,.12f,.45f)
                    b(ink,(i-1)*.36f+.08f,y+.1f,.1f,.04f,.24f,.05f)
                }
            }
            Trade.FREIGHT->{
                parcel(0f,.89f,.12f,.95f,0f)
                parcel(.06f*bob,1.51f+.22f*pulse,.12f,.68f,bob*.11f)
            }
            Trade.REEF->{
                b(0x3e8ba0,0f,1f,-.08f,.99f,.88f,.51f)
                b(ink,0f,1.48f,.03f,1.12f,.1f,.8f)
                for(i in -1..1){
                    o(if(i==0)white else gold,i*.29f,.63f,.26f,.32f,.14f,.24f)
                }
                val x=.17f*bob;val y=1.06f+.11f*cos(t*2.5f)+pulse*.13f
                o(pink,x,y,.39f,.61f,.39f,.28f)
                o(gold,x-.27f,y,.37f,.19f,.37f,.14f)
                o(ink,x+.162f,y+.039f,.51f,.065f)
                repeat(3){i->o(white,.3f+.044f*sin(t+i),1.23f+(t*.19f+i*.25f)%.7f,.26f,.085f)}
            }
            Trade.BEAM->{
                b(ink,0f,.61f,.15f,.86f,.18f,.78f)
                for(i in 0..2)b(if(i==1)red else white,0f,.79f+i*.2f,.16f,.63f-i*.06f,.25f,.56f-i*.04f)
                b(ink,0f,1.3f,.15f,.78f,.1f,.7f)
                o(gold,0f,1.49f,.14f,.52f,.5f,.47f)
                o(white,.23f*cos(t*3),1.53f,.21f+.22f*sin(t*3),.19f+pulse*.18f)
                o(red,0f,1.79f,.15f,.79f,.28f,.74f)
            }
        }
    }
}
