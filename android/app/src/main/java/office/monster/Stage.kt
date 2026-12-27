package office.monster

import android.opengl.GLES30.*
import android.opengl.GLSurfaceView
import android.opengl.Matrix.*
import java.nio.*
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.*

private const val rise=11f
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
private data class Piece(val id:Int,val owner:Item?,val mat:FloatArray,val color:FloatArray,val shadow:Boolean)
class Stage(val art:Art,val report:(String,Int,String)->Unit):GLSurfaceView.Renderer {
    val floors=art.floors
    private val ball=art.data.getInt("ball")
    private val box=art.data.getInt("box")
    private var shader=0
    private var copy=0
    private lateinit var meshes:List<Mesh>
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
    private var departure=0f
    private var next=9f
    private var queued:Pair<String,Int>?=null
    private var cue=-10f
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
            in vec2 uv;
            out vec4 frag;
            void main(){frag=texture(image,uv);gl_FragDepth=texture(depth,uv).r;}
        """)
        glUseProgram(copy)
        glUniform1i(glGetUniformLocation(copy,"depth"),1)
        val bytes=art.context.assets.open("office.bin").use { it.readBytes() }
        val buf=ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.nativeOrder())
        buf.put(bytes);buf.rewind()
        val parts=art.data.getJSONArray("meshes")
        meshes=List(parts.length()){
            val a=parts.getJSONArray(it)
            Mesh(buf,a.getInt(0),a.getInt(1))
        }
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
            List(parts.length()){
                val a=parts.getJSONArray(it)
                Piece(a.getInt(0),owner,FloatArray(16){a.n(it+1)},FloatArray(3){a.n(it+17)},a.getInt(20)==1)
            }
        }.sortedBy{it.shadow}.toList()
    }
    private fun draw(mesh:Int,color:FloatArray,mode:Int=0){
        glUniform1i(loc("mode"),mode)
        glUniform3fv(loc("color"),1,color,0)
        glUniformMatrix4fv(loc("model"),1,false,mat,0)
        meshes[mesh].draw()
    }
    private fun part(id:Int,color:FloatArray,x:Float,y:Float,z:Float,w:Float,h:Float,d:Float){
        setIdentityM(mat,0);translateM(mat,0,x,y,z);scaleM(mat,0,w,h,d)
        draw(id,color)
    }
    private fun room(i:Int,y:Float){
        val list=pieces.getOrPut(i){load(i)}
        var shadows=false
        for(p in list){
            if(p.shadow && !shadows){glEnable(GL_BLEND);glDepthMask(false);shadows=true}
            p.mat.copyInto(mat)
            p.owner?.let{mat[12]+=it.at.x-it.origin.x;mat[14]+=it.at.z-it.origin.z}
            mat[13]+=y
            draw(p.id,p.color,if(shadows)2 else 0)
        }
        glDisable(GL_BLEND);glDepthMask(true)
        part(box,pine,35.4f,y-.34f,10f,5f,.68f,5f)
        part(box,pine,35.4f,y+2.5f,7.7f,5f,5f,.3f)
        for(s in listOf(-1,1))part(box,brass,35.4f+s*2.28f,y+2.5f,12f,.28f,5f,.3f)
        part(box,pine,35.4f,y+4.8f,10f,5f,.5f,5f)
    }
    private fun actor(m:Monster,p:Point,y:Float,angle:Float,scale:Float,walking:Boolean,desk:Boolean){
        val seed=m.id.hashCode()%83*.37f
        val t=if(reduced)seed else time+seed
        val glider=m.id in listOf("orbit","ripple","wisp","lumen")
        val beat=t*(if(glider)5f else if(m.h>1.4f)10f else 14f)
        val step=if(walking) sin(beat) else 0f
        val act=if(who==m.id && time-cue in 0f..4f && !reduced) (time-cue)/4f else 0f
        val wave=sin(act*PI.toFloat())
        val hop=if(act<.24f)0f else max(0f,sin((act-.24f)*10f))*wave
        val sway=.05f*sin(t*2f)+step*.11f+wave*.18f*sin(act*19f)
        val base=y+hop*.75f+if(walking) (if(glider).4f+step*.15f else .11f+.17f*abs(step)) else 0f
        glUniform4f(loc("spine"),sway,.025f*cos(t*2f),.13f*sin(t*1.7f)+wave*.42f, .13f*cos(beat*.5f)+sway)
        glUniform4f(loc("facePose"),m.eye,.021f*sin(t*1.3f),.013f*cos(t*1.43f),.35f*sin(4*t)+wave)
        glUniform4f(loc("proportions"),m.base,m.h,m.w,m.cx)
        glUniform1f(loc("blink"),if(reduced)1f else (abs((t+60)%4.1f-2f)*11).coerceIn(.055f,1f))
        setIdentityM(mat,0);translateM(mat,0,p.x,base,p.z);rotateM(mat,0,angle*57.29578f,0f,1f,0f)
        val stretch=1+.025f*sin(2*t)+hop*.12f-wave*.1f
        scaleM(mat,0,scale,scale*stretch,scale)
        translateM(mat,0,0f,-m.base,0f)
        draw(m.mesh,white,1)
        for(s in -1..1 step 2){
            fun paw(u:Float,v:Float,l:Float,size:Float){
                part(ball,m.rgb,p.x+cos(angle)*u+sin(angle)*l,v,p.z+cos(angle)*l-sin(angle)*u,size,.245f,.31f)
            }
            if(walking && !glider)paw(s*.32f,y+.128f+max(0f,step*s)*.23f,.12f+.27f*cos(beat)*s,.39f)
            if(desk || walking || wave>0f)paw(s*(if(desk).44f else .73f),base+(if(desk).38f else .63f)+.06f*s*sin(12*t)+wave*.60f,.77f+step*s*.23f,.35f)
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
    private fun show(message:String=""){ report(who,level,message) }
    fun floor(index:Int){
        level=index;zoom=1f;center=Point(6f,0f)
        who=floors.getOrNull(index)?.seats?.firstOrNull{it.who!=""}?.who.orEmpty()
        dirty=true;show()
    }
    fun select(id:String,close:Boolean=true){
        val i=floors.indexOfFirst{ f-> f.seats.any{it.who==id} }
        if(i<0)return
        who=id;level=i;
        if(close){ center=floors[i].seats.first{it.who==id}.at;zoom=5f }
        dirty=true;show()
    }
    fun cheer(){cue=time;paused=false;show("Confetti jump")}
    fun send(end:Int,automatic:Boolean=false){
        if(ride!=null){if(!automatic){queued=who to end;show("Next in line for "+floors[end].name)};return}
        val start=if(automatic) (floors.indices).random() else level
        if(start !in floors.indices)return
        val id=if(automatic)floors[start].seats.filter { it.who!="" && it.who!=who }.randomOrNull()?.who ?:return else who
        ride=plan(floors,start,end,id)
        if(ride==null){ if(!automatic)show("No open route");return }
        departure=time
        if(!automatic){
            floor(-1);who=id;paused=false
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
        if(!edit || level<0 || ride!=null)return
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
                    val id=from.who;from.who=to.who;to.who=id;who=id;show()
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
        if(time>next && ride==null && !edit){
            next=time+19f
            send(floors.indices.random(),true)
        }
        val elapsed=time-departure
        ride?.let {
            if(elapsed>=it.finish){
                val id=it.seat.who
                it.arrive();art.save();ride=null
                if(id==who){select(id);cue=time}else show()
                next=time+10f
                queued?.let{(waiting,dest)->queued=null;select(waiting);send(dest)}
            }
        }
        val visible=if(level<0)floors.indices else level..level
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
        for(i in 0..1){
            glActiveTexture(GL_TEXTURE0+i)
            glBindTexture(GL_TEXTURE_2D,textures[i])
        }
        glBindVertexArray(0)
        glDrawArrays(GL_TRIANGLES,0,3)
        glUseProgram(shader)
        for(i in visible){
            val h=if(level<0)i*rise else 0f
            for(s in floors[i].seats){
                val m=art.cast[s.who] ?:continue
                if(s===ride?.seat)continue
                actor(m,s.at,h+s.y,s.yaw,m.scale*(if(s.meeting).7f else 1f),false,s.desk)
            }
            val gap=ride?.let{if(i==it.start||i==it.end)it.door(elapsed) else 1f}?:1f
            for(side in -1..1 step 2)part(box,brass,35.4f+side*(2.05f-gap),h+2.1f,12f,2f,4.2f,.09f)
        }
        ride?.let {
            val l=it.level(elapsed)
            if(level<0 || l==level.toFloat()){
                val m=art.cast.getValue(it.seat.who)
                val p=it.point(elapsed);val q=it.point(elapsed+.03f)
                val y=if(level<0)l*rise else 0f
                if(elapsed in it.up..it.down)part(box,brass,35.4f,y,10f,4f,.1f,4f)
                actor(m,p,y+it.height(elapsed),atan2(q.x-p.x,q.z-p.z),m.scale,elapsed !in it.up..it.down,false)
            }
        }
    }
}
