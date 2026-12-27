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
// Each instance stores its original transform and linear color. Share the
// indexed mesh with moving props, but keep a separate transform buffer per
// batch. Moving the camera never rebuilds or uploads the room geometry.
private class Batch(val mesh:Int,val shadow:Boolean,val stairs:Boolean,val count:Int,
                    data:FloatBuffer,items:Map<Int,Item>) {
    private val buffer=IntArray(1)
    private val memory=ByteBuffer.allocateDirect(count*76).order(ByteOrder.nativeOrder()).asFloatBuffer()
    private val owners=arrayOfNulls<Item>(count)
    private val positions=FloatArray(count*2)
    var changed=true
    init {
        glGenBuffers(1,buffer,0)
        for(i in 0 until count){
            owners[i]=items[data.get().toInt()]
            repeat(19){memory.put(data.get())}
            positions[i*2]=memory[i*19+12]
            positions[i*2+1]=memory[i*19+14]
        }
    }
    fun dispose(){glDeleteBuffers(1,buffer,0)}
    fun draw(geometry:Mesh){
        glBindVertexArray(geometry.vao[0])
        glBindBuffer(GL_ARRAY_BUFFER,buffer[0])
        if(changed){
            owners.forEachIndexed{i,owner->if(owner!=null){
                memory.put(i*19+12,positions[i*2]+owner.at.x-owner.origin.x)
                memory.put(i*19+14,positions[i*2+1]+owner.at.z-owner.origin.z)
            }}
            memory.rewind()
            glBufferData(GL_ARRAY_BUFFER,count*76,memory,GL_DYNAMIC_DRAW)
            changed=false
        }
        for(i in 0..4){
            glEnableVertexAttribArray(i+3)
            glVertexAttribPointer(i+3,if(i==4)3 else 4,GL_FLOAT,false,76,i*16)
            glVertexAttribDivisor(i+3,1)
        }
        glDrawElementsInstanced(GL_TRIANGLES,geometry.count,GL_UNSIGNED_INT,0,count)
        for(i in 3..7)glDisableVertexAttribArray(i)
    }
}

class Stage(val art:Art,val report:(String,Int,String,Boolean)->Unit):GLSurfaceView.Renderer {
    val floors=art.floors
    var exhibit:Exhibit?=null
    private var lastExhibit:Exhibit?=null
    private var shownAt=0f
    private var reaction=0f
    private var mood=0f
    private val ball=art.data.getInt("ball")
    private val box=art.data.getInt("box")
    private val shadow=art.data.getInt("shadow")
    private val mailVan=art.data.getInt("van")
    private val sailboat=art.data.getInt("boat")
    private var shader=0
    private var copy=0
    private lateinit var meshes:Array<Mesh?>
    private var dusk=0
    private var sky=0
    private var inverse=0
    private var lookout=0
    private var storm=0
    private val coast=IntArray(1)
    private val inverseView=FloatArray(16)
    private fun acquire(index:Int):Mesh {
        meshes[index]?.let{return it}
        val a=art.data.getJSONArray("meshes").getJSONArray(index)
        val bytes=art.context.assets.open("$index.mesh").use{it.readBytes()}
        val buffer=ByteBuffer.allocateDirect(bytes.size).order(ByteOrder.nativeOrder())
        buffer.put(bytes);buffer.rewind()
        return Mesh(buffer,a.getInt(0),a.getInt(1)).also{meshes[index]=it}
    }
    private val pieces=mutableMapOf<Int,List<Batch>>()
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
    private var tracking=false
    private var stairsNext=false
    private var focusHeight=0f
    private val stack get()=level<0 || tracking
    private val camera=JourneyCamera()
    private var prior=1
    private var midFlight=false
    private var followThrough=false
    var onJourney:(Journey)->Unit={}
    var onArrival:(String,Int,Int)->Unit={_,_,_->}
    private var lastJourney:Journey?=null
    private var travelSpeed=1
    fun cycleSpeed(){travelSpeed=if(travelSpeed==4)1 else travelSpeed*2;paused=false}
    private fun celebrateArrival(trip:Trip){
        if(!followThrough)return
        onArrival(trip.seat.who,trip.start,trip.end)
        if(trip.tram)onEffect("tram") else if(!trip.stairs)onEffect("elevator")
    }
    private fun glide(duration:Float=.53f){
        prior=level
        if(reduced || paused || edit)camera.cancel() else camera.glide(time,duration)
    }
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
        if(!original(4) || reduced || outing?.level==4 || ride!=null)return false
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
        if(!automatic){glide();outing=null;nextBreak=time+10f}
        val event=room.events[number]
        onStage=emptyMap()
        if(at==4 && number==0 && danceFloor(room)){
            eventKey="duet4-0-";performer=""
            if(!automatic){
                paused=false;onEffect("cheer");onEffect("show-$at")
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
            paused=false;onEffect("cheer");onEffect("show-$at")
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
    val decorator=Decorator(art.catalog,floors)
    var onSelection:(Selection)->Unit={}
    var onEdit:(Boolean)->Unit={}
    private var originPoint=Point(0f,0f)
    private var originTouch=Point(0f,0f)
    private var originX=0f
    private var originY=0f
    private var falling:Drop?=null
    private var held:Point?=null
    private var dragging:Item?=null
    private var carried:Seat?=null
    private val pitch get()=if(tracking).315f else if(level<0).322f else .57f
    private val yaw get()=if(tracking).211f else if(level<0).133f else .34f
    private val pixels get()=when{
        tracking->min(width/58f,height/29f)
        level==Campus.BOTH->min(width/189f,height/108f)
        level==Campus.HEADQUARTERS->min(width/88f,height/108f)
        level==Campus.LANTERN->min(width/85f,height/86f)
        else->min(width/(if(level==2 || level==6)78f else 72f),height/38f)
    }*zoom
    private fun targetLens():Lens{
        val pos=if(stack)center else Campus.world(center,level)
        val y=when{
            tracking->focusHeight
            level==Campus.LANTERN->9.1f
            level<0->22.55f
            else->1.8f+Campus.local(level)*rise
        }
        return Lens(pos,y,yaw,pitch,pixels)
    }
    private fun origin(i:Int){
        glUniform2f(loc("origin"),Campus.offset(i),Campus.local(i)*rise)
    }

    override fun onSurfaceCreated(gl:GL10?,config:EGLConfig?){
        uniforms.clear();pieces.clear()
        val acting=art.context.assets.open("acting.glsl").bufferedReader().use{it.readText()}
        shader=program("""
            layout(location=0) in vec3 pos;
            layout(location=1) in vec3 norm;
            layout(location=2) in vec4 ink;
            layout(location=3) in mat4 placement;
            layout(location=7) in vec3 paint;
            uniform vec2 origin;
            uniform vec4 focus;
            uniform vec2 surfaceSize;
            out vec4 foreground;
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
              mat4 transform=model;
              tint=color*ink.rgb;
              if(mode==3||mode==2){
                transform=placement;
                tint=paint*ink.rgb;
              }
              normal=transpose(inverse(mat3(transform)))*n;
              vec4 world=transform*vec4(p,1.);
              world.xy+=origin;
              gl_Position=vp*world;
              foreground=vec4(0.);
              if(focus.w>0. && mode!=1){
                vec4 target=vp*vec4(focus.xyz,1.);
                foreground=vec4((gl_Position.xy-target.xy)*surfaceSize*(.5/focus.w),
                                (target.z-gl_Position.z)*150.,world.y-focus.y);
              }
            }
        ""","""
            in vec3 tint,normal;
            in vec4 foreground;
            in vec2 uv;
            in float enamel;
            uniform highp int mode;
            out vec4 frag;
            void main(){
              // Cut a feathered sightline through the foreground leaves,
              // tall dividers or lift doors when escorting a traveler.
              if(foreground.z>1.05 && foreground.w>-.76){
                float density=smoothstep(1.12,1.66,length(foreground.xy));
                float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
                if(noise>=density)discard;
              }
              if(mode==2 || mode==4){frag=vec4(.22,.09,.12,.34*(1.-smoothstep(.0,.50,length(uv))));return;}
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
        meshes=arrayOfNulls(art.data.getJSONArray("meshes").length())
        if(exhibit!=null){
            glEnable(GL_DEPTH_TEST)
            glDepthFunc(GL_LEQUAL)
            glBlendFuncSeparate(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA,GL_ONE,GL_ONE_MINUS_SRC_ALPHA)
            return
        }
        val coastShader=art.context.assets.open("harbor.glsl").bufferedReader().use{it.readText()}
        copy=program("""
            out vec2 uv;
            void main(){
              uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
              gl_Position=vec4(uv*2.-1.,0.,1.);
            }
        ""","""
            uniform highp sampler2D image,depth;
            uniform float night;
            uniform vec2 sky;
            uniform mat4 inverseView;
            in vec2 uv;
            out vec4 frag;
            float pool(vec2 p,float k){return exp(-dot(p,p)*k);}
            float hash(vec2 p){return fract(sin(dot(p,vec2(74.17,11.37)))*78361.53);}
            $coastShader
            void main(){
              gl_FragDepth=texture(depth,uv).r;
              if(gl_FragDepth>=.99999){
                frag=vec4(harborSky(uv),1.);
                return;
              }
              frag=texture(image,uv);
              vec3 point=(inverseView*vec4(uv*2.-1.,gl_FragDepth*2.-1.,1.)).xyz;
              float mist=smoothstep(18.,67.,-point.z);
              frag.rgb=mix(frag.rgb,vec3(.79,.88,.812),mist*.51);
              if(night<.001)return;
              vec2 p=point.xz;
              bool port=p.x>58.5;
              if(port)p.x-=108.;
              float level=sky.x<0.?floor((point.y+1.)/13.2)+(port?5.:0.):sky.x;
              float warm=smoothstep(.72,.94,frag.r)*smoothstep(.06,.35,frag.r-frag.b);
              vec3 dark=vec3(.42,.50,.68)*frag.rgb+vec3(.02,.04,.09)+vec3(.49,.24,.05)*warm;
              float amber=pool(p-vec2(-4.,-6.),.017)+pool(p-vec2(20.,5.),.022);
              if(level>6.5){
                vec2 pos=p-vec2(-3.479,-6.57);
                float angle=atan(pos.y,pos.x)+sky.y*.79;
                float lamp=smoothstep(.969,1.,abs(cos(angle)));
                dark+=vec3(.42,.34,.14)*lamp*exp(-.039*length(pos));
                amber=pool(pos,.014)+pool(p-vec2(24.,8.),.021);
              }else if(level>5.5){
                float glitter=sin(.72*p.x+1.4*sin(p.y+sky.y*.67))+sin(p.y*.79+sky.y);
                dark+=vec3(.08,.24,.24)*(.68+.25*glitter);
                amber=pool(p-vec2(-4.,-6.),.038);
              }else if(level>4.5){
                amber=pool(p-vec2(-2.,-6.),.012)+pool(p-vec2(13.,-10.),.013)
                      +pool(p-vec2(27.,-5.),.019);
              }else if(level>3.5){
                amber=pool(p-vec2(-10.,-5.),.028)+pool(p-vec2(10.,-8.),.029);
                vec2 drift=vec2(sin(sky.y*.71),cos(sky.y*.77))*3.;
                dark+=vec3(.08,.23,.22)*pool(p-vec2(8.,-1.)+drift,.027)
                     +vec3(.29,.07,.12)*pool(p-vec2(2.,.7)-drift,.028);
              }else if(level>2.5)dark+=vec3(.02,.2,.17)*pool(p-vec2(-3.,-2.),.029);
              dark+=frag.rgb*vec3(.44,.27,.12)*amber;
              frag.rgb=mix(frag.rgb,dark,night);
            }
        """)
        glUseProgram(copy)
        glUniform1i(glGetUniformLocation(copy,"depth"),1)
        glUniform1i(glGetUniformLocation(copy,"coast"),2)
        lookout=glGetUniformLocation(copy,"lookout")
        storm=glGetUniformLocation(copy,"storm")
        glGenTextures(1,coast,0)
        glBindTexture(GL_TEXTURE_2D,coast[0])
        val coastImage=art.context.assets.open("coast.webp").use{android.graphics.BitmapFactory.decodeStream(it)}
        android.opengl.GLUtils.texImage2D(GL_TEXTURE_2D,0,coastImage,0)
        coastImage.recycle()
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR)
        glGenerateMipmap(GL_TEXTURE_2D)
        dusk=glGetUniformLocation(copy,"night")
        sky=glGetUniformLocation(copy,"sky")
        inverse=glGetUniformLocation(copy,"inverseView")
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        textures.fill(0);cache.fill(0)
    }
    override fun onSurfaceChanged(gl:GL10?,w:Int,h:Int){
        width=w;height=h
        glViewport(0,0,w,h)
        if(exhibit!=null)return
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
    private val dressing=Dressing(art.catalog){name->art.context.assets.open(name).use{it.readBytes()}}
    private fun load(index:Int):List<Batch>{
        val f=floors.getOrNull(index)?:Floor("Street",emptyList(),emptyList())
        val owners=f.items.mapIndexed{i,o->i+1 to o}.toMap()
        return dressing.build(index,f).map{(key,data)->
            Batch(key.mesh,key.shadow,key.stairs,data.remaining()/20,data,owners)
        }
    }
    private fun rebuild(index:Int){
        pieces.remove(index)?.forEach{it.dispose()}
        dirty=true
    }
    private fun furnitureChanged(){
        dirty=true
        pieces[level]?.forEach{it.changed=true}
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
    private fun room(i:Int,at:Int=i){
        val list=pieces.getOrPut(i){load(i)}
        var shadows=false
        origin(at)
        for(p in list){
            if(p.stairs && !stack)continue
            if(p.shadow && !shadows){glEnable(GL_BLEND);glDepthMask(false);shadows=true}
            glUniform1i(loc("mode"),if(shadows)2 else 3)
            p.draw(acquire(p.mesh))
        }
        glDisable(GL_BLEND);glDepthMask(true)
        if(i<8)harbor.station(i)
    }
    private fun landscape(visible:IntRange,frame:Lens){
        val hw=width/frame.scale*.5f
        val hh=height/frame.scale*.5f
        for(wing in 0..1){
            val base=if(wing==0)0 else 5
            val start=max(base,visible.first)
            val end=min(if(wing==0)4 else 7,visible.last)
            val fullEdge=stack && frame.at.x+hw>41f && frame.at.x-hw<75f
            if(start>end && !fullEdge)continue
            if(frame.height-hh<9f){
                room(8+wing,base)
                room(14+wing,base)
            }
            if(start>end)continue
            if(frame.at.x-hw>Campus.offset(base)+44f || frame.at.x+hw<Campus.offset(base)-36f)continue
            if(frame.height-hh<Campus.local(start)*rise+5f){
                for(i in base until start){
                    if((Campus.local(i)+1)*rise>frame.height-hh-6f)room(10+wing,i)
                }
            }
            if(stack)for(i in start until end)room(12+wing,i)
        }
    }
    private fun traffic(frame:Lens){
        if(frame.height-height/frame.scale*.5f>7f)return
        for(i in 0..1){
            val t=(time*.026f+i*.52f)%1f
            val x=if(i==0)-44f+t*216f else 172f-t*216f
            val z=if(i==0)32.81f else 28.27f
            val yaw=if(i==0)0f else PI.toFloat()
            val limit=width/frame.scale*.5f+17f
            if(abs(x-frame.at.x)<limit){
                glEnable(GL_BLEND);glDepthMask(false)
                setIdentityM(mat,0);translateM(mat,0,x,-6.501f,z)
                rotateM(mat,0,-90f,1f,0f,0f);scaleM(mat,0,10f,4.62f,1f);draw(shadow,white,4)
                glDepthMask(true);glDisable(GL_BLEND)
                paintPart(mailVan,0xffffff,x,-6.55f,z,.9f,.9f,.9f,0f,yaw,0f)
            }
        }
        val t=sin(.039f*time)
        paintPart(sailboat,0xffffff,53f+38f*t,-13.12f+.197f*sin(time*1.82f),61f,
            1.06f,1.06f,1.06f,.029f*sin(time*1.312f),if(cos(time*.039f)<0)PI.toFloat() else 0f,.061f*sin(time))
    }
    private fun arm(rgb:FloatArray,ax:Float,ay:Float,az:Float,x:Float,y:Float,z:Float,diameter:Float=.18f){
        val dx=x-ax;val dy=y-ay;val dz=z-az
        val span=sqrt(dx*dx+dy*dy+dz*dz).coerceAtLeast(.001f)
        setIdentityM(mat,0)
        translateM(mat,0,(ax+x)*.5f,(ay+y)*.5f,(az+z)*.5f)
        if(abs(dx)+abs(dz)>.0001f)rotateM(mat,0,acos((dy/span).coerceIn(-1f,1f))*57.29578f,dz,0f,-dx)
        scaleM(mat,0,diameter,span+.12f,diameter)
        draw(ball,rgb)
    }
    private fun actor(m:Monster,p:Point,y:Float,angle:Float,scale:Float,walking:Boolean,desk:Boolean,state:String="idle",role:Int=-1,breakPose:Break?=null,fall:FallPose?=null){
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
        val base=y+hop*.75f+reaction*.22f+if(walking) (if(glider).4f+step*.15f else .11f+.17f*abs(step)) else 0f
        glUniform4f(loc("spine"),sway+offset(0)+rhythm,.025f*cos(t*2f)+offset(1)+if(state=="reading").13f else 0f,.13f*sin(t*1.7f)+wave*.42f+offset(2), .13f*cos(beat*.5f)+sway+offset(3))
        glUniform4f(loc("facePose"),m.eye,.021f*sin(t*1.3f)+offset(4),.013f*cos(t*1.43f)+offset(5),.35f*sin(4*t)+wave+offset(6)+mood)
        glUniform4f(loc("proportions"),m.base,m.h,m.w,m.cx)
        glUniform1f(loc("blink"),if(live && m.trick=="flash" && abs(time-cue-2.6f)<.17f).05f else if(reduced)1f else (abs((t+60)%4.1f-2f)*11).coerceIn(.055f,1f))
        setIdentityM(mat,0);translateM(mat,0,p.x,base,p.z);rotateM(mat,0,angle*57.29578f,0f,1f,0f)
        if(fall!=null){
            rotateM(mat,0,fall.roll*57.29578f,0f,0f,1f)
            scaleM(mat,0,1f+fall.squash*.62f,1f-fall.squash,1f+fall.squash*.62f)
        }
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
        val stretch=(1+.025f*sin(2*t)+hop*.12f-wave*.1f+reaction*.12f)*(clip?.get(11)?:1f)
        scaleM(mat,0,scale,scale*stretch,scale)
        translateM(mat,0,0f,-m.base,0f)
        draw(if(exhibit!=null || pixels*scale>69f)m.mesh else m.compact,white,1)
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
        if(walking){
            glEnable(GL_BLEND);glDepthMask(false)
            setIdentityM(mat,0)
            translateM(mat,0,p.x,y+.045f,p.z)
            rotateM(mat,0,-90f,1f,0f,0f)
            scaleM(mat,0,2.25f,1.85f,1f)
            draw(shadow,white,4)
            glDepthMask(true);glDisable(GL_BLEND)
        }
        for(s in -1..1 step 2){
            fun paw(u:Float,v:Float,l:Float,size:Float){
                part(ball,m.rgb,p.x+cos(angle)*u+sin(angle)*l,v,p.z+cos(angle)*l-sin(angle)*u,size,.245f,.31f)
            }
            if(walking && !glider)paw(s*.32f,y+.128f+max(0f,step*s)*.23f,.12f+.27f*cos(beat)*s,.39f)
            if((desk || walking && !glider || wave>0f) && (breakPose?.hands?:0)==0)paw(s*(if(desk).44f else .73f),base+(if(desk).38f else .63f)+.06f*s*sin(12*t)+wave*.60f,(if(desk).77f else .25f)+step*s*.23f,.35f)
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
    private fun show(message:String=""){ report(who,level,message,tracking) }

    // A tour is a temporary reservation. Follow the actual passenger in
    // building coordinates, through the cab or along both stair flights.
    fun tour(destination:Int?=null){
        if(tracking){stopTracking();show();return}
        if(level<0 || who.isEmpty())return
        if(ride!=null && !visiting){show("Wait for the current passenger to arrive");return}
        val dest=destination?:when(level){
            4,7->level-1
            else->level+1
        }
        val trip=plan(floors,level,dest,who,stairsNext)?:run{show("No open route");return}
        if(!trip.tram)stairsNext=!stairsNext
        startRide(trip,true,true)
    }
    private fun startRide(trip:Trip,visit:Boolean,follow:Boolean){
        if(follow){
            onStage=emptyMap();ensemble=emptyList();performer="";outing=null
            glide()
            paused=false
            who=trip.seat.who
            center=trip.point(0f);focusHeight=Campus.local(trip.start)*rise+1.6f;zoom=4.18f
            dirty=true;onEffect("lift")
        }
        ride=trip;visiting=visit;returning=false;tracking=follow;departure=time
        midFlight=false;followThrough=follow;travelSpeed=1;lastJourney=null
        if(trip.tram)harbor.car.start(time)
        if(follow){
            val service=when{trip.tram->" by sky tram";trip.stairs->" by stairs";else->" by elevator"}
            show("Following "+art.cast[who]?.name+" to "+floors[trip.end].name+service)
        }
    }
    private fun stopTracking(){
        if(!tracking)return
        glide()
        ride?.let{center=it.seat.at}
        if(visiting){
            if(ride?.tram==true)harbor.car.start(time)
            ride=null
        }
        tracking=false;focusHeight=0f;dirty=true;next=time+10f
    }
    fun floor(index:Int){
        if(index !in Campus.LANTERN..floors.lastIndex)return
        if(edit)editing(false)
        falling=null
        stopTracking()
        glide(if(level==index).41f else .69f)
        dragging=null;carried=null
        level=index;zoom=1f
        center=when(index){
            Campus.BOTH->Point(58.28f,0f)
            Campus.HEADQUARTERS->Point(8.55f,0f)
            Campus.LANTERN->Point(108.25f,0f)
            2->Point(10.46f,1.2f)
            6->Point(-2.3f,1.2f)
            5,7->Point(.24f,0f)
            else->Point(6f,0f)
        }
        outing=null;nextBreak=time+3f
        who=floors.getOrNull(index)?.seats?.firstOrNull{it.who!=""}?.who.orEmpty()
        dirty=true;show()
    }
    fun select(id:String,close:Boolean=true){
        stopTracking()
        val i=floors.indexOfFirst{ f-> f.seats.any{it.who==id} }
        if(i<0)return
        if(outing?.seat?.who==id)outing=null
        glide()
        who=id;level=i
        if(close){center=floors[i].seats.first{it.who==id}.at;zoom=5f}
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
        s.who=id;s.state="idle";decorator.invalidate(level);art.save();select(id)
    }
    fun activity(value:String){
        floors.getOrNull(level)?.seats?.firstOrNull{it.who==who}?.let{
            it.state=value;decorator.invalidate(level);art.save();show(value.replaceFirstChar{c->c.uppercase()})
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
                "sorter"->{
                    val phase=t*.581f
                    val press=sin((phase%1)*PI.toFloat()).pow(12)
                    val base=2.98f-.283f*press
                    paint(box,brass,0f,base+.302f,1.913f,.236f,.578f,.241f)
                    paint(box,pine,0f,base,1.913f,.783f,.173f,.593f)
                    for(j in 0..4){
                        val u=(phase+.5f+j)%5f
                        val x=(u-2.5f)*2.18f
                        val k=(min(u,5f-u)*2.96f).coerceIn(.01f,1f)
                        paint(box,cream,x,2.54f,1.797f,1.28f*k,.179f,.918f*k)
                        paint(box,if(j%2==0)brass else tint(0xec7868),x,2.641f,1.797f,.123f*k,.036f,.941f*k)
                        if(x>.31f)paint(ball,tint(0xd54637),x-.296f,2.653f,2.012f,.264f*k,.063f,.253f*k)
                    }
                }
                "gardenreef","nautilus"->{
                    val reef=o.type=="gardenreef"
                    for(j in 0..if(stack && !tracking)1 else 5){
                        val u=(t*.391f+j*.381f)%1
                        val x=(if(reef).93f*cos(j*1.8f) else -2.37f)+.31f*sin(u*7.11f+j)
                        val b=.025f+.216f*sin(u*PI.toFloat())
                        val v=(if(reef)1.572f else 6.377f)+u*2.42f
                        val z=if(reef).58f else -.092f
                        paint(ball,tint(0x8ce2d5),x,v,z,b)
                        if(pixels>20)paint(ball,white,x-.14f*b,v+.18f*b,z+.43f*b,b*.34f)
                    }
                    if(reef){
                        val phi=t*1.321f
                        val x=2.18f*sin(phi)
                        val a=atan2(2.18f*cos(phi),-.71f*sin(phi))
                        val z=.71f*cos(phi)
                        paint(ball,brass,x,2.53f,z,.292f,.39f,.767f,a)
                        paint(ball,cream,x-.394f*sin(a),2.52f,z-.394f*cos(a),.15f,.373f,.267f,a+sin(t*8)*.55f)
                    }
                }
                "lanternhouse"->{
                    val phi=t*.79f
                    for(s in -1..1 step 2){
                        val dx=.926f*s*sin(phi);val dz=.926f*s*cos(phi)
                        paint(ball,tint(0xfff9a6),-1.479f+dx,8.491f,-.57f+dz,.7f,1.174f,.35f,phi)
                        paint(ball,white,-1.479f+dx*1.11f,8.479f,-.57f+dz*1.11f,.391f,.852f,.259f,phi)
                    }
                }
                "console"->{
                    val a=t*3.31f
                    paint(ball,cream,-.16f+.291f*cos(a),1.387f,.291f*sin(a),.079f,.022f,.167f,-a)
                }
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
        if(!automatic)stopTracking()
        if(!automatic && visiting)ride=null
        if(!automatic)outing=null
        if(!automatic){onStage=emptyMap();ensemble=emptyList()}
        if(!automatic)paused=false
        if(ride!=null){if(!automatic){queued=who to end;show("Next in line for "+floors[end].name)};return}
        val start=if(automatic) (floors.indices).random() else level
        if(start !in floors.indices)return
        val id=if(automatic)floors[start].seats.filter { it.who!="" && it.who!=who && it.who!=performer && it !in ensemble }.randomOrNull()?.who ?:return else who
        val journey=plan(floors,start,end,id,automatic && abs(start-end)==1 && time.toInt()%2==0)
        if(journey==null){if(!automatic)show("No open route");return}
        startRide(journey,automatic,!automatic)
    }
    private fun ground(x:Float,y:Float,h:Float=0f):Point {
        val u=(x-width/2)/pixels
        val v=((y-height/2)/pixels+(h-1.8f)*cos(pitch))/sin(pitch)
        return Point(center.x+u*cos(yaw)+v*sin(yaw),center.z-u*sin(yaw)+v*cos(yaw))
    }
    fun tap(x:Float,y:Float){
        if(tracking){stopTracking();show();return}
        if(level<0){
            floor((camera.last?:targetLens()).pick(level,x-width/2f,y-height/2f))
            return
        }
        val s=floors[level].seats.filter{it.who!=""}.minByOrNull { it.at.distance(ground(x,y,it.y+.72f)) } ?:return
        if(s.at.distance(ground(x,y,s.y+.72f))<2.2f)select(s.who)
    }
    private fun original(i:Int):Boolean{
        val ref=art.originals[i]
        val room=floors[i]
        return ref.items.size==room.items.size && ref.seats.size<=room.seats.size &&
            ref.items.indices.all{k->
                val a=ref.items[k];val b=room.items[k]
                a.id==b.id && a.type==b.type && a.at==b.at && a.turn==b.turn
            }
    }
    private fun clearActors(){
        stopTracking()
        if(visiting)ride=null
        onStage=emptyMap();ensemble=emptyList();performer="";outing=null;falling=null
        carried=null;dragging=null;held=null;next=time+9f;nextBreak=time+4f;nextShow=time+8f
    }
    private fun floorShadow(at:Point,y:Float){
        glEnable(GL_BLEND);glDepthMask(false)
        setIdentityM(mat,0)
        translateM(mat,0,at.x,y+.042f,at.z)
        rotateM(mat,0,-90f,1f,0f,0f)
        scaleM(mat,0,2.25f,1.81f,1f)
        draw(shadow,white,4)
        glDepthMask(true);glDisable(GL_BLEND)
    }
    private fun outline(){
        if(decorator.people){
            if(carried!=null){
                for(s in floors[level].seats)if(s.who=="")part(ball,tint(0x94e9bd),s.at.x,s.y+.035f,s.at.z,1.15f,.09f,1.15f)
            }
            return
        }
        val o=decorator.piece?:return
        val w=o.w+.13f;val d=o.d+.13f
        for(i in -1..1 step 2){
            for(j in 0..1){
                val pt=if(j==0)o.local(w*.5f*i,0f) else o.local(0f,d*.5f*i)
                setIdentityM(mat,0);translateM(mat,0,pt.x,.081f,pt.z)
                rotateM(mat,0,o.angle*57.29578f,0f,1f,0f)
                if(j==0)scaleM(mat,0,.085f,.083f,d) else scaleM(mat,0,w,.083f,.085f)
                draw(box,tint(0xffed93))
            }
            for(j in -1..1 step 2){
                val pt=o.local(w*.5f*i,d*.5f*j)
                part(ball,tint(0x39e3bd),pt.x,.094f,pt.z,.29f,.17f,.29f)
            }
        }
    }
    fun editing(value:Boolean){
        if(value)camera.cancel()
        if(value && (level !in floors.indices || ride!=null && !visiting)){
            onEdit(false);show("Wait for the elevator to arrive");return
        }
        if(!value)cancelGesture()
        clearActors()
        edit=value
        if(edit)decorator.open(level)
        onEdit(edit);onSelection(decorator.state());show()
    }
    fun targetPeople(value:Boolean){
        if(!edit)return
        decorator.people=value;decorator.pick(null)
        onSelection(decorator.state());show()
    }
    fun focusPiece(id:Int){
        if(!edit)return
        val item=floors[level].items.find{it.id==id}?:return
        decorator.pick(item);center=item.at;zoom=max(1.85f,zoom).coerceAtMost(4f)
        dirty=true;onSelection(decorator.state());show()
    }
    fun decorate(action:Decorator.()->Boolean){
        if(!edit || level<0)return
        val count=floors[level].items.size
        val changed=decorator.action()
        if(changed){
            val f=floors[level]
            clearActors()
            if(f.seats.none{it.who==who})who=f.seats.firstOrNull{it.who!=""}?.who.orEmpty()
            if(f.items.size>count){
                onEffect("decor")
                decorator.piece?.let{center=it.at;zoom=zoom.coerceIn(1.65f,3.8f)}
            }
            art.save();rebuild(level);onEffect("wood")
        }
        onSelection(decorator.state());show(decorator.message)
    }
    fun addPiece(type:String){
        val at=center
        decorate{add(type,at)}
    }
    fun importRooms(raw:String,done:(String)->Unit){
        if(ride!=null && !visiting){done("Let the current passenger arrive first.");return}
        val parsed=runCatching{art.catalog.decode(raw,floors)}.getOrElse{
            done("This isn’t a valid Monster Office layout. Your rooms are unchanged.");return
        }
        clearActors()
        for(i in floors.indices){floors[i]=parsed[i];rebuild(i);decorator.invalidate(i)}
        floor(1);art.save();done("Rooms imported. Your game progress is unchanged.")
    }
    fun begin(x:Float,y:Float){
        if(!edit || level<0)return
        falling=null
        val f=floors[level]
        originX=x;originY=y
        originTouch=ground(x,y)
        if(decorator.people){
            carried=f.seats.filter{it.who!=""}.minByOrNull{it.at.distance(ground(x,y,it.y+.77f))}
                ?.takeIf{it.at.distance(ground(x,y,it.y+.77f))<1.32f}
            carried?.let{who=it.who;decorator.beginDrag();show()}
        }else{
            dragging=f.support(art.catalog){ground(x,y,it)}.support
                ?:f.items.firstOrNull{it.blocks(ground(x,y,.75f),.05f)}
                ?:f.items.firstOrNull{it.type=="rug" && fitsRug(it,originTouch)}
            decorator.pick(dragging)
            dragging?.let{
                originPoint=it.at
                decorator.beginDrag()
            }
            onSelection(decorator.state());show()
        }
    }
    private fun fitsRug(o:Item,p:Point):Boolean{
        val x=p.x-o.at.x;val z=p.z-o.at.z
        return abs(x*cos(o.angle)-z*sin(o.angle))<o.w*.5f && abs(z*cos(o.angle)+x*sin(o.angle))<o.d*.5f
    }
    fun move(x:Float,y:Float,dx:Float,dy:Float,factor:Float){
        if(tracking){
            if(factor!=1f){zoom=(zoom*factor).coerceIn(2f,9f);dirty=true}
            return
        }
        camera.cancel()
        if(factor!=1f && (dragging!=null || carried!=null))cancelGesture()
        if(dragging!=null){
            val p=ground(x,y)
            val at=Point(round((originPoint.x+p.x-originTouch.x)*8)/8,round((originPoint.z+p.z-originTouch.z)*8)/8)
            if(floors[level].move(dragging!!,at))furnitureChanged()
        }else if(carried!=null){
            held=ground(x,y,2.92f)
        }else{
            val p=ground(width/2f-dx,height/2f-dy,1.8f)
            center=if(level>=0)Point(p.x.coerceIn(-35f,44f),p.z.coerceIn(-15f,18f))
                else Point(p.x.coerceIn(-23f,142f),p.z.coerceIn(-109f,109f))
            zoom=(zoom*factor).coerceIn(.75f,10f);dirty=true
        }
    }
    fun cancelGesture(){
        if(edit && decorator.cancelDrag())rebuild(level)
        carried=null;dragging=null;held=null
        if(edit)onSelection(decorator.state())
    }
    fun release(x:Float,y:Float){
        if(!edit || level<0)return
        var message=""
        val f=floors[level]
        carried?.let { from->
            val dest=f.seats.minByOrNull{it.at.distance(ground(x,y,it.y+.21f))}
            if(dest!=null && dest.at.distance(ground(x,y,dest.y+.21f))<1.28f){
                if(decorator.swap(from,dest))onEffect("drop")
            }else if(hypot(originX-x,originY-y)>10){
                val top=f.support(art.catalog){ground(x,y,it)}
                val spot=f.aisle(top.at,from)
                if(spot!=null && top.at.distance(spot)<9f){
                    if(!reduced && !paused)falling=Drop(from.who,time,top,spot)
                    decorator.drop(from,spot);onEffect("drop")
                }else message="Drop closer to the room"
            }
        }
        if(decorator.finishDrag()){
            art.save()
            if(dragging!=null)onEffect("wood")
        }
        carried=null;dragging=null;held=null
        onSelection(decorator.state());show(message)
    }
    private val colored=mutableMapOf<Int,FloatArray>()
    private fun tint(hex:Int)=colored.getOrPut(hex){
        FloatArray(3){i->(((hex ushr ((2-i)*8)) and 255)/255f).pow(2.1f)}
    }
    private val counter=Counter(ball,box,::paintPart)
    private val harbor=Harbor(ball,box,art.data.getInt("dock"),art.data.getInt("skycar"),::paintPart)
    private fun paintPart(mesh:Int,c:Int,x:Float,y:Float,z:Float,w:Float,h:Float,d:Float,tilt:Float,yaw:Float,pitch:Float){
        setIdentityM(mat,0)
        translateM(mat,0,x,y,z)
        if(tilt!=0f)rotateM(mat,0,tilt*57.2958f,0f,0f,1f)
        if(yaw!=0f)rotateM(mat,0,yaw*57.2958f,0f,1f,0f)
        if(pitch!=0f)rotateM(mat,0,pitch*57.2958f,1f,0f,0f)
        scaleM(mat,0,w,h,d)
        draw(mesh,tint(c))
    }
    private fun drawStudio(scene:Exhibit){
        glBindFramebuffer(GL_FRAMEBUFFER,0)
        glClearColor(0f,0f,0f,0f)
        glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT)
        glUseProgram(shader)
        val group=scene.ids.size>1
        val finish=scene.reaction=="win"
        val aspect=width.toFloat()/max(1,height)
        val half=max(if(group)1.56f else 1.51f,(if(group)3.29f else 1.55f)/aspect)
        val hw=half*aspect
        orthoM(vp,0,-hw,hw,-half,half,-15f,15f)
        rotateM(vp,0,if(group)14f else 9f,1f,0f,0f)
        translateM(vp,0,0f,if(group)-1.09f else -1.12f,0f)
        glUniformMatrix4fv(loc("vp"),1,false,vp,0)
        if(lastExhibit?.let{it.step!=scene.step || it.reaction!=scene.reaction || it.ids!=scene.ids}!=false)shownAt=time
        lastExhibit=scene
        val age=time-shownAt
        val t=if(reduced)0f else time
        val pulse=if(reduced)0f else sin(min(1f,age*2.2f)*PI.toFloat())
        val space=min(hw*.51f,2.22f)
        glEnable(GL_BLEND);glDepthMask(false)
        for(i in scene.ids.indices){
            val x=if(group)(i*2-1)*space else 0f
            setIdentityM(mat,0)
            translateM(mat,0,x,-.015f,.02f)
            rotateM(mat,0,-90f,1f,0f,0f)
            scaleM(mat,0,2.61f,2.64f,1f)
            draw(shadow,white,4)
        }
        glDepthMask(true);glDisable(GL_BLEND)
        for((i,id) in scene.ids.withIndex()){
            val m=art.cast[id]?:continue
            val sign=i*2-1
            val x=if(group)sign*space else 0f
            val u=(if(finish)t%1.48f else age)-i*.124f
            val f=if(reduced || u<0f || u>1.07f || !finish && scene.step==0)0f else u
            reaction=when{
                scene.reaction=="oops"->-.67f*sin(f*2.92f)
                f<.14f->-.54f*sin(f*22f)
                else->max(0f,sin((f-.14f)*6.1f))*(if(finish)1.44f else .79f)
            }
            mood=if(finish).94f else if(scene.reaction=="oops")-.91f else pulse
            val a=scene.angle+if(group)-sign*(.33f+.24f*sin(t*1.78f+i)+.22f*pulse) else .11f*sin(t*1.7f)
            val measure=min((if(group)1.81f else 2.0f)/m.h,(if(group).93f else 1.16f)/m.w)
            val hover=if(id in gliders).14f+sin(t*3+i)*.1f else 0f
            actor(m,Point(x,0f),hover,a,measure,false,false,if(finish)"celebrating" else if(group)"listening" else "idle")
            if(group){
                for(side in listOf(-1,1)){
                    val lift=if(finish).55f else .17f*max(0f,pulse)
                    val u=side*min(m.w*measure*.85f,.64f)
                    val v=.48f+lift+.12f*sin(5*t+side+i)+.23f*reaction
                    val l=min(m.w*measure,.72f)*.68f
                    val hx=x+cos(a)*u+sin(a)*l
                    val hz=cos(a)*l-sin(a)*u
                    val shoulder=(m.eye-m.base)*measure*.84f+reaction*.22f
                    arm(m.rgb,x+cos(a)*u*.49f,hover+shoulder,-sin(a)*u*.49f,hx,hover+v,hz,.22f)
                    part(ball,m.rgb,hx,hover+v,hz,.31f,.31f,.37f)
                }
            }
        }
        reaction=0f;mood=0f
        if(group && scene.station!=null)counter.paint(scene.station,t,pulse,scene.step,finish)
    }

    override fun onDrawFrame(gl:GL10?){
        val now=System.nanoTime()
        if(!paused && (!edit || ride!=null || falling!=null) && (!reduced || ride!=null)){
            val dt=min(.06f,(now-last)*1e-9f)
            time+=dt
            if(tracking)departure-=dt*(travelSpeed-1)
        }
        last=now
        exhibit?.let{drawStudio(it);return}
        falling?.let{if(reduced || time>=it.start+it.duration)falling=null}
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
            if(it.tram && elapsed>=it.sail && !midFlight){
                midFlight=true
                if(followThrough)onEffect("tram-bell")
            }
            if(visiting && elapsed>=it.finish && elapsed<it.finish*2+4f){
                if(!returning){
                    returning=true;performer=it.seat.who;cue=time;nextShow=time+7f
                    celebrateArrival(it)
                }
                elapsed=min(it.finish,it.finish*2+4f-elapsed)
            }else if(elapsed>=it.finish){
                val id=it.seat.who
                if(tracking)stopTracking()
                if(!visiting){celebrateArrival(it);it.arrive();decorator.invalidate(it.start,it.end);art.save()}
                if(it.tram)harbor.car.start(time)
                ride=null
                if(!visiting && id==who){select(id);cue=time;performer=id;nextShow=time+9f;onEffect("lift")}else show()
                next=time+10f
                queued?.let{(waiting,dest)->queued=null;select(waiting);send(dest)}
            }
        }
        harbor.car.tick(time,ride,elapsed,returning)
        if(time>=finale && onStage.isNotEmpty())onStage=emptyMap()
        if(time-cue>5.6f && ensemble.isNotEmpty() && onStage.isEmpty())ensemble=emptyList()
        val tour=ride?.takeIf{tracking}
        if(tour!=null && !paused){
            val status=tour.status(elapsed,visiting,returning,travelSpeed)
            if(status!=lastJourney){lastJourney=status;onJourney(status)}
            val p=tour.point(elapsed)
            val h=tour.level(elapsed)*rise+1.4f
            val delta=p.distance(center)
            if(delta>.015f || abs(focusHeight-h)>.015f || tour.tram && elapsed in tour.sail-1.3f..tour.sail-.94f){
                center=if(reduced)p else center.mix(p,.23f)
                focusHeight+= (h-focusHeight)*(if(reduced)1f else .23f)
                dirty=true
            }
        }
        if(paused || reduced)camera.cancel()
        if(camera.moving)dirty=true
        val frame=camera.resolve(targetLens(),time)
        val visible=when{
            tour!=null->{
                val p=tour.point(elapsed)
                val h=tour.level(elapsed)
                val west=p.x<Campus.WEST_STATION+10f
                val east=p.x>Campus.EAST_STATION-10f
                when{
                    west->kotlin.math.floor(h).toInt().coerceIn(0,4)..ceil(h).toInt().coerceIn(0,4)
                    east->5+kotlin.math.floor(h).toInt().coerceIn(0,2)..5+ceil(h).toInt().coerceIn(0,2)
                    else->IntRange.EMPTY
                }
            }
            camera.moving && level>=0 && prior!=level &&
                (abs(frame.height-targetLens().height)>8f || abs(frame.at.x-targetLens().at.x)>37f)->{
                if(prior<0)Campus.floors(prior) else min(prior,level)..max(prior,level)
            }
            else->Campus.floors(level)
        }
        if(time>nextShow && !edit && !reduced && !tracking){
            val star=visible.flatMap{floors[it].seats}.filter{it!==ride?.seat && it!==outing?.seat && !art.cast[it.who]?.trick.isNullOrEmpty()}.randomOrNull()
            cue=time;nextShow=time+8.3f
            if(star==null || eventRound%2==1)perform(eventRound/2%2,true,visible.random())
            else performer=star.who
            eventRound++
        }
        night=when(light){1->0f;2->1f;else->(.5f-.69f*cos(time*.038f)).coerceIn(0f,1f)}
        if(dirty){
            val hw=width/frame.scale*.5f;val hh=height/frame.scale*.5f
            orthoM(vp,0,-hw,hw,-hh,hh,-150f,150f)
            rotateM(vp,0,frame.pitch*57.29578f,1f,0f,0f)
            rotateM(vp,0,-frame.yaw*57.29578f,0f,1f,0f)
            translateM(vp,0,-frame.at.x,-frame.height,-frame.at.z)
            invertM(inverseView,0,vp,0)
            glBindFramebuffer(GL_FRAMEBUFFER,cache[0])
            glClearColor(.92f,.89f,.81f,1f)
            glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT)
            glUseProgram(shader)
            glUniformMatrix4fv(loc("vp"),1,false,vp,0)
            glUniform2f(loc("surfaceSize"),width.toFloat(),height.toFloat())
            if(tour!=null && !tour.aboard(elapsed)){
                val point=tour.point(elapsed)
                glUniform4f(loc("focus"),point.x,tour.level(elapsed)*rise+tour.height(elapsed)+.85f,point.z,pixels)
            }else glUniform4f(loc("focus"),0f,0f,0f,0f)
            landscape(visible,frame)
            for(i in visible)room(i)
            origin(0)
            if(tour?.tram==true || Campus.LAB in visible || Campus.TIDE in visible){
                harbor.rail()
            }
            dirty=false
        }
        glBindFramebuffer(GL_FRAMEBUFFER,0)
        glClear(GL_DEPTH_BUFFER_BIT)
        glUseProgram(copy)
        glUniform1f(dusk,night)
        glUniform1f(storm,weather.toFloat())
        glUniform4f(lookout,frame.at.x,frame.height,width.toFloat()/max(1,height),if(stack)1f else .13f)
        glActiveTexture(GL_TEXTURE2)
        glBindTexture(GL_TEXTURE_2D,coast[0])
        glUniform2f(sky,if(stack)-1f else level.toFloat(),time)
        glUniformMatrix4fv(inverse,1,false,inverseView,0)
        for(i in 0..1){
            glActiveTexture(GL_TEXTURE0+i)
            glBindTexture(GL_TEXTURE_2D,textures[i])
        }
        glBindVertexArray(0)
        glDrawArrays(GL_TRIANGLES,0,3)
        glUseProgram(shader)
        for(i in visible){
            origin(i)
            val h=0f
            fixtures(floors[i],h)
            harbor.wildlife(i,time,!stack || tracking)
            if(edit && !stack)outline()
            for(s in floors[i].seats){
                val m=art.cast[s.who] ?:continue
                if(s===ride?.seat)continue
                val drop=falling
                val hand=held
                if(s===carried && hand!=null){
                    actor(m,hand,h+2.3f,.27f,m.scale,false,false,"waiting");continue
                }
                if(drop?.id==m.id){
                    val pose=drop.at(time)
                    actor(m,pose.at,h+pose.y,pose.yaw,m.scale,false,false,"idle",fall=pose);continue
                }
                if(s.standing)floorShadow(s.at,h)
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
            val cab=Campus.cab(i)
            for(side in -1..1 step 2){
                part(box,pine,cab+side*(1f+gap*.87f),h+2.29f,12.27f,1.97f-gap*1.74f,4.58f,.15f)
                part(box,brass,cab+side*(.1f+gap*1.7f),h+2.29f,12.37f,.06f,4.17f,.04f)
                if(stack && i!=4 && i!=7)part(box,pine,cab+side*2.21f,h+9.1f,7.81f,.28f,8.4f,.31f)
            }
            if(!stack)part(box,brass,cab,h-.11f,10f,4.16f,.21f,4.1f)
            val last=if(Campus.port(i))2 else 4
            for(j in 0..last)part(ball,if(Campus.local(i)==j)brass else cream,cab+(j-last*.5f)*.31f,h+5.1f,12.66f,.16f,.16f,.05f)
        }
        origin(0)
        traffic(frame)
        if(tour?.tram==true || (if(harbor.car.position<.5f)Campus.LAB else Campus.TIDE) in visible){
            // Do not cut through the roof while the rider crosses the gate.
            if(tour?.tram==true)glUniform4f(loc("focus"),0f,0f,0f,0f)
            harbor.coach(ride?.gate(elapsed)?:0f)
        }
        ride?.let{
            val l=it.level(elapsed)
            val p=it.point(elapsed)
            val near=if(p.x>58.5f)5 else 0
            val routeVisible=tracking || it.atFloor(elapsed) in visible ||
                level==Campus.BOTH || level<0 && Campus.port(level)==(near==5)
            if(routeVisible){
                val m=art.cast.getValue(it.seat.who)
                val q=it.point(elapsed+if(returning)-.04f else .04f)
                val y=l*rise
                if(it.lift(elapsed)){
                    val cab=Campus.offset(near)+Campus.cab(near)
                    part(box,brass,cab,y-.1f,10f,4.12f,.2f,4f)
                    part(box,pine,cab,y+1.55f,8.17f,4.12f,3.35f,.23f)
                    part(box,brass,cab,y+3.22f,10f,4.12f,.2f,4f)
                }
                val stop=elapsed>=it.finish
                val angle=when{
                    stop->it.dest.yaw
                    it.aboard(elapsed)->.18f+.34f*sin(time*1.25f)
                    p.distance(q)<.0001f->.21f
                    else->atan2(q.x-p.x,q.z-p.z)
                }
                actor(m,p,y+it.height(elapsed),angle,m.scale*(if(stop&&it.dest.meeting).7f else 1f),it.walking(elapsed),false)
            }
        }
        if(weather>0){
            val ceiling=if(stack)68f else 13.1f
            if(level>=0 && !tracking)origin(level)
            val rain=weather==1
            for(j in 0..89){
                val y=ceiling-(j*17.2f+time*(if(rain)12 else 2))%ceiling
                val x=if(stack)-27+(j*29.19f)%170+.63f*sin(time+j) else -24+(j*29.19f)%63+.63f*sin(time+j)
                val r=if(rain).047f else .15f
                part(ball,white,x,y,if(level==4 || level==7)-13+(j*8.35f)%27 else if(j%3==0)17f else -16f,r,if(rain).64f else r,r)
            }
        }
    }
}
