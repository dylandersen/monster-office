package office.monster

import android.opengl.GLES30.*
import android.opengl.GLSurfaceView
import android.opengl.Matrix.*
import java.nio.*
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.*

private const val rise=13.2f
private val white=floatArrayOf(1f,1f,1f)
private val pine=floatArrayOf(.025f,.13f,.12f)
private val brass=floatArrayOf(.91f,.48f,.12f)
private val cream=floatArrayOf(1f,.84f,.60f)
private fun program(vertex:String,fragment:String):Int {
    val p=glCreateProgram()
    fun compile(type:Int,source:String){
        val id=glCreateShader(type)
        glShaderSource(id,"#version 300 es\nprecision highp float;\n"+source)
        glCompileShader(id)
        val status=IntArray(1)
        glGetShaderiv(id,GL_COMPILE_STATUS,status,0)
        check(status[0]!=0){glGetShaderInfoLog(id)}
        glAttachShader(p,id)
        glDeleteShader(id)
    }
    compile(GL_VERTEX_SHADER,vertex)
    compile(GL_FRAGMENT_SHADER,fragment)
    glLinkProgram(p)
    val ok=IntArray(1)
    glGetProgramiv(p,GL_LINK_STATUS,ok,0)
    check(ok[0]!=0){glGetProgramInfoLog(p)}
    return p
}
private class Mesh(buffer:ByteBuffer,size:Int,val count:Int) {
    val vao=IntArray(1)
    init {
        val v=IntArray(2)
        glGenVertexArrays(1,vao,0); glBindVertexArray(vao[0])
        glGenBuffers(2,v,0)
        fun upload(target:Int,id:Int,len:Int){
            glBindBuffer(target,id)
            glBufferData(target,len,buffer,GL_STATIC_DRAW)
            buffer.position(buffer.position()+len)
        }
        upload(GL_ARRAY_BUFFER,v[0],size)
        upload(GL_ELEMENT_ARRAY_BUFFER,v[1],count*4)
        for(i in 0..2){
            glEnableVertexAttribArray(i)
            glVertexAttribPointer(i,if(i==2)4 else 3,GL_FLOAT,false,40,i*12)
        }
    }
    fun draw(){
        glBindVertexArray(vao[0])
        glDrawElements(GL_TRIANGLES,count,GL_UNSIGNED_INT,0)
    }
}
private data class Piece(val id:Int,val owner:Item?,val mat:FloatArray,val color:FloatArray,val shadow:Boolean,val stairs:Boolean)
class Stage(val art:Art,val report:(String,Int,String)->Unit):GLSurfaceView.Renderer {
    val floors=art.floors
    private val ball=art.data.getInt("ball")
    private val box=art.data.getInt("box")
    private var shader=0
    private var copy=0
    private lateinit var meshes:Array<Mesh?>
    private var dusk=0
    private fun acquire(index:Int):Mesh {
        meshes[index]?.let{return it}
        val a=art.data.getJSONArray("meshes").getJSONArray(index)
        val bytes=art.context.assets.open("$index.mesh").use{it.readBytes()}
        val buffer=ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.nativeOrder())
        buffer.put(bytes);buffer.rewind()
        return Mesh(buffer,a.getInt(0),a.getInt(1)).also{meshes[index]=it}
    }
    private val pieces=mutableMapOf<Int,List<Piece>>()
    private var width=1; private var height=1
    private val vp=FloatArray(16)
    private val mat=FloatArray(16)
    private val cache=IntArray(1)
    private val textures=IntArray(2)
    private var dirty=true
    private val uniforms=mutableMapOf<String,Int>()
    private fun loc(name:String)=uniforms.getOrPut(name){glGetUniformLocation(shader,name)}
    var level=1
    var who="moss"
    var zoom=2.15f
    var center=Point(-.5f,0f)
    var paused=false
    var edit=false
    var reduced=false
    private var time=0f
    private var last=0L
    private var ride:Trip?=null
    private var outing:Break?=null
    private var nextBreak=3f
    private var departure=0f
    private var visiting=false
    private var returning=false
    private var next=9f
    private var queued:Pair<String,Int>?=null
    private var cue=-10f
    private var performer=""
    private var ensemble=emptyList<Seat>()
    private var eventKey=""
    private var eventRound=0
    private val dance by lazy{art.json("dance.json")}
    private var entrance=0f
    private var finale=0f
    private var onStage=emptyMap<Seat,List<FloatArray>>()
    private fun danceFloor(room:Floor):Boolean {
        if(room.items.any{it.at!=it.origin} || reduced || outing?.level==4 || ride!=null)return false
        val paths=dance.getJSONArray("dancers").mapObjects{obj->
            val seat=room.seats[obj.getInt("index")]
            val path=obj.getJSONArray("frames")
            seat to List(path.length()){i->val a=path.getJSONArray(i);FloatArray(5){a.n(it)}}
        }
        if(paths.any{it.first.who=="" || it.first===ride?.seat})return false
        onStage=paths.toMap()
        ensemble=paths.map{it.first}
        entrance=time
        cue=time+dance.n("start")
        finale=time+dance.n("finish")
        nextShow=finale+3f
        return true
    }
    fun perform(number:Int,automatic:Boolean=false,at:Int=level){
        val room=floors.getOrNull(at)?:return
        if(!automatic){outing=null;nextBreak=time+10f}
        val event=room.events[number]
        onStage=emptyMap()
        if(at==4 && number==0 && danceFloor(room)){
            eventKey="duet4-0-";performer=""
            if(!automatic){
                paused=false;onEffect("cheer")
                center=Point(7f,-1.5f);zoom=2.93f;dirty=true;who=ensemble.first().who;show(event.name)
            }
            return
        }
        val available=room.seats.filter{it!==ride?.seat && it!==outing?.seat && it.who!=""}
        if(available.size<2){if(!automatic)show("Invite a partner first");return}
        val lead=available.firstOrNull{it.who==event.lead}?:available.first()
        ensemble=listOf(lead)+available.filter{it!==lead}.sortedBy{it.at.distance(lead.at)}.take(event.count-1)
        eventKey="duet$at-$number-"
        performer="";cue=time;nextShow=time+8.3f
        if(!automatic){
            paused=false;onEffect("cheer")
            who=lead.who
            val a=ensemble.minOf{it.at.x};val b=ensemble.maxOf{it.at.x}
            val c=ensemble.minOf{it.at.z};val d=ensemble.maxOf{it.at.z}
            center=Point((a+b)*.5f,(c+d)*.5f)
            zoom=min(58f/(b-a+.35f*(d-c)+7f),28f/(d-c+.35f*(b-a)+7f)).coerceIn(1f,5f)
            dirty=true
            show(event.name)
        }
    }
    private var nextShow=4f
    private val clips=mutableMapOf<String,Performance>()
    private val paint=FloatArray(3)
    var weather=0
    var light=0
    private var night=0f
    var onEffect:(String)->Unit={}
    private val gliders=setOf("orbit","ripple","wisp","lumen","cirrus","halo","gale","nimbus","aurora")
    private var dragging:Item?=null
    private var carried:Seat?=null
    private val pitch get()=if(level<0).26f else .57f
    private val yaw get()=if(level<0).18f else .34f
    private val pixels get()=min(width/67f,height/(if(level<0)floors.size*rise+12 else 36f))*zoom

    override fun onSurfaceCreated(gl:GL10?,config:EGLConfig?){
        uniforms.clear()
        val acting=art.context.assets.open("acting.glsl").bufferedReader().use{it.readText()}
        shader=program("""
            layout(location=0) in vec3 pos;
            layout(location=1) in vec3 norm;
            layout(location=2) in vec4 ink;
            uniform mat4 model, vp;
            uniform float blink;
            uniform vec3 color;
            uniform highp int mode;
            out vec3 tint,normal;
            out vec2 uv;
            out float enamel;
            $acting
            void main(){
              vec3 p=pos, n=norm;
              enamel=ink.a;
              if(mode==1){
                if(ink.a>.25)p.y=facePose.x+(p.y-facePose.x)*blink;
                perform(p,n,ink.a);
              }
              uv=p.xy;
              normal=transpose(inverse(mat3(model)))*n;
              tint=color*ink.rgb;
              gl_Position=vp*model*vec4(p,1.);
            }
        ""","""
            in vec3 tint,normal;
            in vec2 uv;
            in float enamel;
            uniform highp int mode;
            out vec4 frag;
            void main(){
              if(mode==2){frag=vec4(.22,.09,.12,.34*(1.-smoothstep(.0,.50,length(uv))));return;}
              vec3 n=normalize(normal);
              float diffuse=clamp(.42+.62*dot(n,vec3(-.42,.78,.46)),0.,1.);
              float rim=pow(1.-max(0.,dot(n,vec3(.28,.54,.79))),3.);
              float sheen=pow(max(0.,dot(n,vec3(-.09,.69,.717))),22.);
              vec3 c=tint*mix(vec3(.45,.37,.5),vec3(1.23,1.13,1.02),diffuse);
              if(mode==1)c+=rim*.09+sheen*.065;
              if(enamel>.25)c=tint*1.18+sheen*.14;
              vec3 b=max(vec3(0.),c-.77);
              frag=vec4(sqrt(min(c,vec3(.77))+b/(1.+3.*b)),1.);
            }
        """)
        copy=program("""
            out vec2 uv;
            void main(){
              uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
              gl_Position=vec4(uv*2.-1.,0.,1.);
            }
        ""","""
            uniform highp sampler2D image,depth;
            uniform float night;
            in vec2 uv;
            out vec4 frag;
            void main(){frag=texture(image,uv);gl_FragDepth=texture(depth,uv).r;
              vec3 dark=vec3(.43,.49,.70)*frag.rgb+vec3(.021,.05,.09);
              if(frag.r>frag.b*1.55 && frag.r>.86)dark=mix(dark,vec3(1.,.72,.37),.65);
              frag.rgb=mix(frag.rgb,dark,night);}
        """)
        glUseProgram(copy)
        glUniform1i(glGetUniformLocation(copy,"depth"),1)
        meshes=arrayOfNulls(art.data.getJSONArray("meshes").length())
        dusk=glGetUniformLocation(copy,"night")
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        textures.fill(0);cache.fill(0)
    }
    override fun onSurfaceChanged(gl:GL10?,w:Int,h:Int){
        width=w;height=h
        glViewport(0,0,w,h)
        glDeleteFramebuffers(1,cache,0);glDeleteTextures(2,textures,0)
        glGenFramebuffers(1,cache,0);glGenTextures(2,textures,0)
        glBindFramebuffer(GL_FRAMEBUFFER,cache[0])
        for(i in 0..1){
            glBindTexture(GL_TEXTURE_2D,textures[i])
            glTexStorage2D(GL_TEXTURE_2D,1,if(i==0)GL_RGBA8 else GL_DEPTH_COMPONENT24,w,h)
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST)
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST)
            glFramebufferTexture2D(GL_FRAMEBUFFER,if(i==0)GL_COLOR_ATTACHMENT0 else GL_DEPTH_ATTACHMENT,GL_TEXTURE_2D,textures[i],0)
        }
        check(glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE)
        dirty=true
    }
    private fun load(index:Int):List<Piece> {
        val data=art.json("floor$index.json")
        return data.keys().asSequence().flatMap { key->
            val owner=floors[index].items.find{it.id==key.toInt()}
            val parts=data.getJSONArray(key)
            val stairs=key=="-1"
            List(parts.length()){
                val a=parts.getJSONArray(it)
                Piece(a.getInt(0),owner,FloatArray(16){a.n(it+1)},FloatArray(3){a.n(it+17)},a.getInt(20)==1,stairs)
            }
        }.sortedBy{it.shadow}.toList()
    }
    private fun draw(mesh:Int,color:FloatArray,mode:Int=0){
        glUniform1i(loc("mode"),mode)
        glUniform3fv(loc("color"),1,color,0)
        glUniformMatrix4fv(loc("model"),1,false,mat,0)
        acquire(mesh).draw()
    }
    private fun part(id:Int,color:FloatArray,x:Float,y:Float,z:Float,w:Float,h:Float,d:Float){
        setIdentityM(mat,0);translateM(mat,0,x,y,z);scaleM(mat,0,w,h,d)
        draw(id,color)
    }
    private fun room(i:Int,y:Float){
        val list=pieces.getOrPut(i){load(i)}
        var shadows=false
        for(p in list){
            if(p.stairs && level>=0)continue
            if(p.shadow && !shadows){glEnable(GL_BLEND);glDepthMask(false);shadows=true}
            p.mat.copyInto(mat)
            p.owner?.let{mat[12]+=it.at.x-it.origin.x;mat[14]+=it.at.z-it.origin.z}
            mat[13]+=y
            draw(p.id,p.color,if(shadows)2 else 0)
        }
        glDisable(GL_BLEND);glDepthMask(true)
    }
    private fun actor(m:Monster,p:Point,y:Float,angle:Float,scale:Float,walking:Boolean,desk:Boolean,state:String="idle",role:Int=-1,breakPose:Break?=null){
        val seed=m.id.hashCode()%83*.37f
        val t=if(reduced)seed else time+seed
        val glider=m.id in gliders
        val beat=t*(if(glider)5f else if(m.h>1.4f)10f else 14f)
        val step=if(walking) sin(beat) else 0f
        val live=performer==m.id && !walking && time-cue in 0f..5.6f && !reduced
        val track=when{
            role>=0 && !reduced->eventKey+role
            live && m.trick.isNotEmpty()->m.id
            else->null
        }
        val clip=track?.let{clips.getOrPut(it){Performance(art.context.assets,it)}.frame(time-cue)}
        fun offset(i:Int)=clip?.get(i)?:0f
        val act=if(live && clip==null) ((time-cue)/4f).coerceAtMost(1f) else 0f
        val wave=if(act==1f)0f else sin(act*PI.toFloat())
        val rhythm=when(state){
            "working"->.041f*sin(t*14)
            "celebrating"->.22f*sin(t*6)
            "thinking"->-.11f+.08f*cos(t)
            "listening"->.145f*sin(4*t)
            "reading"->.07f*sin(t*2)
            "waiting"->.14f*cos(t*1.2f)
            else->0f
        }
        val hop=if(act<.24f)0f else max(0f,sin((act-.24f)*10f))*wave
        val sway=.05f*sin(t*2f)+step*.11f+wave*.18f*sin(act*19f)
        val base=y+hop*.75f+if(walking) (if(glider).4f+step*.15f else .11f+.17f*abs(step)) else 0f
        glUniform4f(loc("spine"),sway+offset(0)+rhythm,.025f*cos(t*2f)+offset(1)+if(state=="reading").13f else 0f,.13f*sin(t*1.7f)+wave*.42f+offset(2), .13f*cos(beat*.5f)+sway+offset(3))
        glUniform4f(loc("facePose"),m.eye,.021f*sin(t*1.3f)+offset(4),.013f*cos(t*1.43f)+offset(5),.35f*sin(4*t)+wave+offset(6))
        glUniform4f(loc("proportions"),m.base,m.h,m.w,m.cx)
        glUniform1f(loc("blink"),if(live && m.trick=="flash" && abs(time-cue-2.6f)<.17f).05f else if(reduced)1f else (abs((t+60)%4.1f-2f)*11).coerceIn(.055f,1f))
        setIdentityM(mat,0);translateM(mat,0,p.x,base,p.z);rotateM(mat,0,angle*57.29578f,0f,1f,0f)
        if(breakPose!=null){
            rotateM(mat,0,breakPose[4]*57.29578f,1f,0f,0f)
            rotateM(mat,0,breakPose[5]*57.29578f,0f,0f,1f)
            scaleM(mat,0,breakPose[6],breakPose[7],breakPose[6])
            glUniform1f(loc("blink"),breakPose[8])
        }
        if(clip!=null){
            translateM(mat,0,clip[7],clip[8],0f)
            rotateM(mat,0,clip[9]*57.29578f,1f,0f,0f)
            rotateM(mat,0,clip[10]*57.29578f,0f,0f,1f)
        }
        val stretch=(1+.025f*sin(2*t)+hop*.12f-wave*.1f)*(clip?.get(11)?:1f)
        scaleM(mat,0,scale,scale*stretch,scale)
        translateM(mat,0,0f,-m.base,0f)
        draw(if(pixels*scale>69f)m.mesh else m.compact,white,1)
        if(clip!=null){
            val ratio=scale/m.scale
            for(j in 0 until clip[12].toInt()){
                val i=13+14*j
                for(c in 0..2)paint[c]=clip[i+c+1]
                setIdentityM(mat,0);translateM(mat,0,p.x,y,p.z)
                if(role>=0){
                    val partner=ensemble[1]
                    val t=clip[i+13]
                    translateM(mat,0,t*(partner.at.x-p.x),t*(partner.y-ensemble[0].y),t*(partner.at.z-p.z))
                }else rotateM(mat,0,angle*57.29578f,0f,1f,0f)
                scaleM(mat,0,ratio,ratio,ratio)
                translateM(mat,0,clip[i+4],clip[i+5],clip[i+6])
                rotateM(mat,0,clip[i+10]*57.29578f,0f,1f,0f)
                rotateM(mat,0,clip[i+12]*57.29578f,1f,0f,0f)
                rotateM(mat,0,clip[i+11]*57.29578f,0f,0f,1f)
                scaleM(mat,0,clip[i+7],clip[i+8],clip[i+9])
                draw(clip[i].toInt(),paint)
            }
            return
        }
        for(s in -1..1 step 2){
            fun paw(u:Float,v:Float,l:Float,size:Float){
                part(ball,m.rgb,p.x+cos(angle)*u+sin(angle)*l,v,p.z+cos(angle)*l-sin(angle)*u,size,.245f,.31f)
            }
            if(walking && !glider)paw(s*.32f,y+.128f+max(0f,step*s)*.23f,.12f+.27f*cos(beat)*s,.39f)
            if((desk || walking || wave>0f) && (breakPose?.hands?:0)==0)paw(s*(if(desk).44f else .73f),base+(if(desk).38f else .63f)+.06f*s*sin(12*t)+wave*.60f,.77f+step*s*.23f,.35f)
        }
        // A ring of paper stars opens after the windup, then falls away.
        if(act in .26f.. .88f){
            val u=(act-.26f)/.62f
            for(j in 0..11){
                val a=j*PI.toFloat()/6+u
                val r=u*2.5f
                val size=.21f*sin(u*PI.toFloat())
                part(box,if(j%2==0)brass else cream,p.x+r*cos(a),y+1.2f+sin(u*PI.toFloat())*2.3f,p.z+r*sin(a),size,size*.8f,size*.45f)
            }
        }
    }
    private fun renderBreak(clip:Break,m:Monster,h:Float){
        actor(m,Point(clip[0],clip[2]),h+clip[1],clip[3],m.scale,clip[9]==1f,false,breakPose=clip)
        for(i in 0 until clip.hands){
            val off=12+i*3
            part(ball,m.rgb,clip[off],h+clip[off+1],clip[off+2],.32f,.27f,.33f)
        }
        for(i in 0 until clip.figures){
            val off=12+clip.hands*3+i*20
            for(c in 0..2)paint[c]=clip[off+1+c]
            for(k in 0..15)mat[k]=clip[off+4+k]
            mat[13]+=h
            draw(clip[off].toInt(),paint)
        }
    }
    private fun show(message:String=""){ report(who,level,message) }
    fun restorePositions(){
        val room=floors.getOrNull(level)?:return
        if(ride!=null && !visiting){show("Wait for the elevator to arrive");return}
        ride=null;outing=null;onStage=emptyMap();ensemble=emptyList()
        room.items.forEach{it.at=it.origin}
        art.save()
        floor(level)
        show("Restored furniture positions")
    }
    fun floor(index:Int){
        dragging=null;carried=null
        level=index;zoom=1f;center=Point(6f,0f);outing=null;nextBreak=time+3f
        who=floors.getOrNull(index)?.seats?.firstOrNull{it.who!=""}?.who.orEmpty()
        dirty=true;show()
    }
    fun select(id:String,close:Boolean=true){
        val i=floors.indexOfFirst{ f-> f.seats.any{it.who==id} }
        if(i<0)return
        if(outing?.seat?.who==id)outing=null
        who=id;level=i;
        if(close){ center=floors[i].seats.first{it.who==id}.at;zoom=5f }
        dirty=true;show()
    }
    fun cheer(){
        onStage=emptyMap();ensemble=emptyList();cue=time;performer=who;paused=false;nextShow=time+9f
        select(who)
        onEffect("cheer")
        show(if(reduced)"Motion reduced in system settings" else art.cast[who]?.line.orEmpty())
    }
    fun invite(id:String){
        outing=null
        if(floors.any{f->f.seats.any{it.who==id}}){select(id);return}
        val f=floors.getOrNull(level)?:return
        val s=f.seats.firstOrNull{it.who=="" && it!==ride?.dest}?:run{show("Every seat is taken");return}
        s.who=id;s.state="idle";art.save();select(id)
    }
    fun activity(value:String){
        floors.getOrNull(level)?.seats?.firstOrNull{it.who==who}?.let{
            it.state=value;art.save();show(value.replaceFirstChar{c->c.uppercase()})
        }
    }
    fun fixtures(f:Floor,y:Float){
        for(o in f.items){
            val t=time+o.id*15.91f
            fun paint(mesh:Int,c:FloatArray,u:Float,v:Float,w:Float,a:Float,b:Float=a,d:Float=a,turn:Float=0f){
                setIdentityM(mat,0);translateM(mat,0,o.at.x,y,o.at.z)
                rotateM(mat,0,o.angle*57.29578f,0f,1f,0f)
                translateM(mat,0,u,v,w);rotateM(mat,0,turn*57.29578f,0f,1f,0f);scaleM(mat,0,a,b,d);draw(mesh,c)
            }
            when(o.type){
                "printer"->{
                    val x=.73f*sin(t*2);val z=.73f*cos(t*2)
                    paint(box,pine,0f,3.78f,z,4.66f,.14f,.16f)
                    paint(box,brass,x,3.6f,z,1.03f,.86f,.92f)
                    paint(box,pine,x,2.82f,z,.26f,.87f,.27f)
                }
                "cart","patisserie"->for(j in 0..5){
                    val u=(t*.67f+j/6f)%1
                    val cafe=o.type=="patisserie"
                    val w=.12f*sin(u*3.14159f)
                    paint(ball,white,(if(cafe).23f else .4f)+.08f*sin(6*u+t),(if(cafe)7.76f else 1.93f)+u,if(cafe)-.43f else .52f,w,w*1.6f,w)
                }
                "booth"->{
                    for(s in -1..1 step 2)paint(ball,cream,2f*s+.75f*sin(t*3),2.63f,.75f*cos(t*3),.21f,.05f,.17f)
                    for(j in 0..8){
                        val h=.87f+.48f*cos(t*5+j)
                        paint(box,if(j%2==0)brass else cream,(j-4)*.207f,.45f+h/2,1.6f,.125f,h,.08f)
                    }
                }
                "plumtree"->for(j in 0..5){
                    val u=(t*.14f+j/6f)%1
                    paint(ball,cream,2.15f*sin(j*4.2f)+u*sin(6*u+j),.13f+(1-u)*5,2f*cos(j*4.2f)+u,.18f,.086f,.22f,t)
                }
                "automaton"->paint(ball,if(sin(t*4)>0)cream else brass,0f,8f,0f,.7f)
                "lagoon"->for(j in 0..2){
                    val a=t*.53f+j*2.1f;val x=4.53f*sin(a);val z=2.84f*cos(a)
                    val turn=atan2(4.53f*cos(a),-2.84f*sin(a))
                    paint(ball,if(j==2)cream else brass,x,1.11f,z,.45f,.23f,1.12f,turn)
                    paint(ball,cream,x-.63f*sin(turn),1.14f,z-.63f*cos(turn),.48f,.14f,.36f,turn+sin(t*7)*.45f)
                }
                "lamp"->if(night>.1f)paint(ball,cream,0f,2.07f,0f,.54f)
            }
        }
    }
    fun send(end:Int,automatic:Boolean=false){
        if(!automatic && visiting)ride=null
        if(!automatic)outing=null
        if(!automatic){onStage=emptyMap();ensemble=emptyList()}
        if(!automatic)paused=false
        if(ride!=null){if(!automatic){queued=who to end;show("Next in line for "+floors[end].name)};return}
        val start=if(automatic) (floors.indices).random() else level
        if(start !in floors.indices)return
        val id=if(automatic)floors[start].seats.filter { it.who!="" && it.who!=who && it.who!=performer && it !in ensemble }.randomOrNull()?.who ?:return else who
        ride=plan(floors,start,end,id,automatic && abs(start-end)==1 && time.toInt()%2==0)
        if(ride==null){ if(!automatic)show("No open route");return }
        visiting=automatic;returning=false
        departure=time
        if(!automatic){
            floor(-1);who=id;paused=false;onEffect("lift")
            show("Riding to "+floors[end].name)
        }
    }
    private fun ground(x:Float,y:Float,h:Float=0f):Point {
        val u=(x-width/2)/pixels
        val v=((y-height/2)/pixels+(h-1.8f)*cos(pitch))/sin(pitch)
        return Point(center.x+u*cos(yaw)+v*sin(yaw),center.z-u*sin(yaw)+v*cos(yaw))
    }
    fun tap(x:Float,y:Float){
        if(level<0){
            val i=round((height/2-y)/pixels/(rise*cos(pitch))+(floors.size-1)*.5f).toInt()
            floor(i.coerceIn(floors.indices))
            return
        }
        val s=floors[level].seats.filter{it.who!=""}.minByOrNull { it.at.distance(ground(x,y,it.y+.72f)) } ?:return
        if(s.at.distance(ground(x,y,s.y+.72f))<2.2f)select(s.who)
    }
    fun begin(x:Float,y:Float){
        if(!edit || level<0)return
        outing=null;onStage=emptyMap();ensemble=emptyList()
        if(ride!=null){
            if(visiting){ride=null;next=time+12f}
            else {show("Wait for the elevator to arrive");return}
        }
        val f=floors[level]
        carried=f.seats.firstOrNull{ it.who!="" && it.at.distance(ground(x,y,it.y+.7f))<1f }
        if(carried==null)dragging=f.items.firstOrNull{it.type!="rug" && it.blocks(ground(x,y,1f),.06f)}
            ?:f.items.firstOrNull{it.blocks(ground(x,y),0f)}
    }
    fun move(x:Float,y:Float,dx:Float,dy:Float,factor:Float){
        if(dragging!=null){
            if(floors[level].move(dragging!!,ground(x,y,1f))) dirty=true
        }else if(carried==null){

            val p=ground(width/2f-dx,height/2f-dy,1.8f)
            if(level>=0)center=Point(p.x.coerceIn(-22f,34f),p.z.coerceIn(-15f,15f))
            zoom=(zoom*factor).coerceIn(.75f,10f);dirty=true
        }
    }
    fun release(x:Float,y:Float){
        carried?.let { from->
            floors[level].seats.minByOrNull{it.at.distance(ground(x,y,it.y))}?.let { to->
                if(to.at.distance(ground(x,y,to.y))<2.5f){
                    val id=from.who;from.who=to.who;to.who=id;who=id
                    val action=from.state;from.state=to.state;to.state=action;show()
                }
            }
        }
        if(carried!=null || dragging!=null)art.save()
        carried=null;dragging=null
    }
    override fun onDrawFrame(gl:GL10?){
        val now=System.nanoTime()
        if(!paused && (!edit || ride!=null) && (!reduced || ride!=null))time+=min(.06f,(now-last)*1e-9f)
        last=now
        if(outing?.advance(time)==false){outing=null;nextBreak=time+2.6f}
        if(time>next && ride==null && outing==null && !edit && onStage.isEmpty()){
            next=time+19f
            send(floors.indices.random(),true)
        }
        if(time>nextBreak && outing==null && ride==null && level>=0 && !edit && !reduced && onStage.isEmpty()){
            nextBreak=time+4f
            outing=art.breakFor(level,time,(ensemble.map{it.who}+listOf(who,performer)).toSet())
        }
        var elapsed=time-departure
        ride?.let {
            if(visiting && elapsed>=it.finish && elapsed<it.finish*2+4f){
                if(!returning){
                    returning=true;performer=it.seat.who;cue=time;nextShow=time+7f
                }
                elapsed=min(it.finish,it.finish*2+4f-elapsed)
            }else if(elapsed>=it.finish){
                val id=it.seat.who
                if(!visiting){it.arrive();art.save()}
                ride=null
                if(!visiting && id==who){select(id);cue=time;performer=id;nextShow=time+9f;onEffect("lift")}else show()
                next=time+10f
                queued?.let{(waiting,dest)->queued=null;select(waiting);send(dest)}
            }
        }
        if(time>=finale && onStage.isNotEmpty())onStage=emptyMap()
        if(time-cue>5.6f && ensemble.isNotEmpty() && onStage.isEmpty())ensemble=emptyList()
        val visible=if(level<0)floors.indices else level..level
        if(time>nextShow && !edit && !reduced){
            val star=visible.flatMap{floors[it].seats}.filter{it!==ride?.seat && it!==outing?.seat && !art.cast[it.who]?.trick.isNullOrEmpty()}.randomOrNull()
            cue=time;nextShow=time+8.3f
            if(star==null || eventRound%2==1)perform(eventRound/2%2,true,visible.random())
            else performer=star.who
            eventRound++
        }
        night=when(light){1->0f;2->1f;else->(.5f-.69f*cos(time*.038f)).coerceIn(0f,1f)}
        if(dirty){
            val hw=width/pixels*.5f;val hh=height/pixels*.5f
            orthoM(vp,0,-hw,hw,-hh,hh,-150f,150f)
            rotateM(vp,0,pitch*57.29578f,1f,0f,0f)
            rotateM(vp,0,-yaw*57.29578f,0f,1f,0f)
            translateM(vp,0,-center.x,-1.8f-(if(level<0)(floors.size-1)*rise*.5f else 0f),-center.z)
            glBindFramebuffer(GL_FRAMEBUFFER,cache[0])
            glClearColor(.92f,.89f,.81f,1f)
            glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT)
            glUseProgram(shader)
            glUniformMatrix4fv(loc("vp"),1,false,vp,0)
            for(i in visible)room(i,if(level<0)i*rise else 0f)
            dirty=false
        }
        glBindFramebuffer(GL_FRAMEBUFFER,0)
        glClear(GL_DEPTH_BUFFER_BIT)
        glUseProgram(copy)
        glUniform1f(dusk,night)
        for(i in 0..1){
            glActiveTexture(GL_TEXTURE0+i)
            glBindTexture(GL_TEXTURE_2D,textures[i])
        }
        glBindVertexArray(0)
        glDrawArrays(GL_TRIANGLES,0,3)
        glUseProgram(shader)
        for(i in visible){
            val h=if(level<0)i*rise else 0f
            fixtures(floors[i],h)
            for(s in floors[i].seats){
                val m=art.cast[s.who] ?:continue
                if(s===ride?.seat)continue
                val trip=outing
                if(s===trip?.seat){renderBreak(trip,m,h);continue}
                val path=onStage[s]
                if(path!=null){
                    val pos=path[((time-entrance)*30).toInt().coerceIn(path.indices)]
                    val role=if(time-cue in 0f..5.6f)ensemble.indexOf(s) else -1
                    actor(m,Point(pos[0],pos[2]),h+pos[1],pos[3],m.scale,pos[4]!=0f,false,role=role)
                    if(pos[1]==0f && pos[4]==0f){
                        for(side in -1..1 step 2)part(ball,m.rgb,pos[0]+side*.36f,h+.11f,pos[2]+.24f+side*.14f*cos(time*7),.36f,.22f,.4f)
                    }
                    continue
                }
                actor(m,s.at,h+s.y,s.yaw,m.scale*(if(s.meeting).7f else 1f),false,s.desk,s.state,ensemble.indexOf(s))
            }
            val gap=ride?.door(i,elapsed)?:0f
            for(side in -1..1 step 2){
                part(box,pine,35.4f+side*(1f+gap*.87f),h+2.29f,12.27f,1.97f-gap*1.74f,4.58f,.15f)
                part(box,brass,35.4f+side*(.1f+gap*1.7f),h+2.29f,12.37f,.06f,4.17f,.04f)
                if(level<0 && i<floors.lastIndex)part(box,pine,35.4f+side*2.21f,h+9.1f,7.81f,.28f,8.4f,.31f)
            }
            if(level>=0)part(box,brass,35.4f,h-.11f,10f,4.16f,.21f,4.1f)
            for(j in floors.indices)part(ball,if(i==j)brass else cream,35.4f+(j-2)*.31f,h+5.1f,12.66f,.16f,.16f,.05f)
        }
        ride?.let {
            val l=it.level(elapsed)
            if(level<0 || l==level.toFloat()){
                val m=art.cast.getValue(it.seat.who)
                val p=it.point(elapsed);val q=it.point(elapsed+if(returning)-.03f else .03f)
                val y=if(level<0)l*rise else 0f
                if(!it.stairs && elapsed in it.up-.9f..it.down+.9f){
                    part(box,brass,35.4f,y-.1f,10f,4.12f,.2f,4f)
                    part(box,pine,35.4f,y+1.55f,8.17f,4.12f,3.35f,.23f)
                    part(box,brass,35.4f,y+3.22f,10f,4.12f,.2f,4f)
                }
                val stop=elapsed==it.finish
                val angle=if(stop)it.dest.yaw else atan2(q.x-p.x,q.z-p.z)
                actor(m,p,y+it.height(elapsed),angle,m.scale*(if(stop&&it.dest.meeting).7f else 1f),!stop&&(it.stairs || elapsed !in it.up..it.down),false)
            }
        }
        if(weather>0){
            val ceiling=if(level<0)floors.size*rise else 12f
            val rain=weather==1
            for(j in 0..89){
                val y=ceiling-(j*17.2f+time*(if(rain)12 else 2))%ceiling
                val x=-24+(j*29.19f)%63+.63f*sin(time+j)
                val r=if(rain).047f else .15f
                part(ball,white,x,y,if(level==4)-13+(j*8.35f)%27 else if(j%3==0)17f else -16f,r,if(rain).64f else r,r)
            }
        }
    }
}
