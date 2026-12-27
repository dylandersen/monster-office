package office.monster

import android.animation.ValueAnimator
import android.view.KeyEvent
import androidx.core.graphics.createBitmap
import android.graphics.Bitmap
import android.content.ContentValues
import android.os.Handler
import android.os.Looper
import android.provider.MediaStore
import android.view.PixelCopy
import android.media.AudioManager
import android.media.ToneGenerator
import android.widget.Toast
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.*
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.SystemBarStyle
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.window.layout.*
import java.nio.ByteBuffer
import kotlin.math.*

private class OfficeSurface(context:android.content.Context):GLSurfaceView(context){
    override fun performClick():Boolean=super.performClick()
}

class MainActivity:ComponentActivity() {
    private lateinit var view:OfficeSurface
    private lateinit var stage:Stage
    private val color=lightColorScheme(
        primary=Color(0xff155743),onPrimary=Color.White,
        primaryContainer=Color(0xffcceaa8),onPrimaryContainer=Color(0xff143722),
        secondaryContainer=Color(0xffe1ead8),onSecondaryContainer=Color(0xff284438),
        tertiaryContainer=Color(0xffffdbbd),onTertiaryContainer=Color(0xff633009),
        surface=Color(0xfffffbef),surfaceContainer=Color(0xfff4f1e5),onSurface=Color(0xff203b31))
    private val tones=lazy{ToneGenerator(AudioManager.STREAM_MUSIC,28)}
    private var sound by mutableStateOf(false)
    private fun photo(){
        if(view.width<=0 || view.height<=0)return
        val image=createBitmap(view.width,view.height)
        fun result(ok:Boolean)=runOnUiThread{
            Toast.makeText(this,if(ok)"Saved to Pictures / Monster Office" else "Couldn’t save this photo",Toast.LENGTH_SHORT).show()
        }
        PixelCopy.request(view,image,{status->
            if(status!=PixelCopy.SUCCESS){result(false);return@request}
            Thread {
                val collection=MediaStore.Images.Media.EXTERNAL_CONTENT_URI
                val info=ContentValues().apply{
                    put(MediaStore.Images.Media.MIME_TYPE,"image/png")
                    put(MediaStore.Images.Media.DISPLAY_NAME,"Monster-Office-${System.currentTimeMillis()}.png")
                    put(MediaStore.Images.Media.RELATIVE_PATH,"Pictures/Monster Office")
                    put(MediaStore.Images.Media.IS_PENDING,1)
                }
                result(runCatching{
                    val uri=checkNotNull(contentResolver.insert(collection,info))
                    try{
                        contentResolver.openOutputStream(uri).use { check(image.compress(Bitmap.CompressFormat.PNG,100,checkNotNull(it))) }
                        info.clear();info.put(MediaStore.Images.Media.IS_PENDING,0)
                        contentResolver.update(uri,info,null,null)>0
                    }catch(e:Exception){contentResolver.delete(uri,null,null);false}
                }.getOrDefault(false))
                image.recycle()
            }.start()
        },Handler(Looper.getMainLooper()))
    }
    private var selected by mutableStateOf("moss")
    private var level by mutableIntStateOf(1)
    private var note by mutableStateOf("")
    private var tracking by mutableStateOf(false)
    private var editing by mutableStateOf(false)
    private var paused by mutableStateOf(false)
    private var revision by mutableIntStateOf(0)
    private fun play(f:Stage.()->Unit){view.queueEvent{stage.f()};view.requestRender()}
    override fun onKeyDown(keyCode:Int,event:KeyEvent):Boolean{
        if(event.hasNoModifiers() && keyCode in KeyEvent.KEYCODE_0..KeyEvent.KEYCODE_5){
            play{floor(keyCode-KeyEvent.KEYCODE_0-1)}
            return true
        }
        if(keyCode in listOf(KeyEvent.KEYCODE_PLUS,KeyEvent.KEYCODE_EQUALS,KeyEvent.KEYCODE_MINUS)){
            play{move(0f,0f,0f,0f,if(keyCode==KeyEvent.KEYCODE_MINUS).82f else 1.22f)}
            return true
        }
        return super.onKeyDown(keyCode,event)
    }
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        // The stage uses a light cream surface in both system themes.
        val bars=SystemBarStyle.light(android.graphics.Color.TRANSPARENT,android.graphics.Color.TRANSPARENT)
        enableEdgeToEdge(statusBarStyle=bars,navigationBarStyle=bars)
        val art=Art(this)
        selected=art.floors[1].seats.firstOrNull{it.who!=""}?.who.orEmpty()
        stage=Stage(art){who,index,message,follow->runOnUiThread{selected=who;level=index;note=message;tracking=follow;revision++}}
        stage.who=selected
        stage.onEffect={event->runOnUiThread{
            if(sound)tones.value.startTone(if(event=="lift")ToneGenerator.TONE_PROP_BEEP else ToneGenerator.TONE_PROP_ACK,140)
        }}
        stage.reduced=!ValueAnimator.areAnimatorsEnabled()
        view=OfficeSurface(this).apply {
            setEGLContextClientVersion(3)
            setEGLConfigChooser(8,8,8,8,24,0)
            preserveEGLContextOnPause=true
            setRenderer(stage)
            contentDescription="Office. Tap a monster to follow. Drag to pan and pinch to zoom."
        }
        var x=0f;var y=0f;var delta=0f
        val detector=ScaleGestureDetector(this,object:ScaleGestureDetector.SimpleOnScaleGestureListener(){
            override fun onScale(d:ScaleGestureDetector):Boolean {
                val f=d.scaleFactor
                play { move(0f,0f,0f,0f,f) }
                return true
            }
        })
        var tapPoint:Point?=null
        view.setOnClickListener {
            val point=tapPoint
            tapPoint=null
            play{if(point!=null)tap(point.x,point.z) else if(level<0)floor(1) else if(who!="")select(who)}
        }
        view.setOnGenericMotionListener{_,event->
            if(event.action!=MotionEvent.ACTION_SCROLL)false
            else {
                val factor=1.14f.pow(event.getAxisValue(MotionEvent.AXIS_VSCROLL))
                play{move(0f,0f,0f,0f,factor)}
                true
            }
        }
        view.setOnTouchListener { _,e->
            detector.onTouchEvent(e)
            val a=e.x;val b=e.y
            val dx=a-x;val dy=b-y
            when(e.actionMasked){
                MotionEvent.ACTION_DOWN->{delta=0f;play{begin(a,b)}}
                MotionEvent.ACTION_MOVE->{
                    delta+=hypot(dx,dy)
                    if(!detector.isInProgress && delta>8)play{move(a,b,dx,dy,1f)}
                }
                MotionEvent.ACTION_POINTER_DOWN->delta=100f
                MotionEvent.ACTION_UP,MotionEvent.ACTION_CANCEL->{
                    val tap=delta<10 && !editing && e.actionMasked==MotionEvent.ACTION_UP
                    play{release(a,b)}
                    if(tap){tapPoint=Point(a,b);view.performClick()}
                }
            }
            x=a;y=b;true
        }
        setContent {
            val frozen=paused
            SideEffect{
                val mode=if(frozen)GLSurfaceView.RENDERMODE_WHEN_DIRTY else GLSurfaceView.RENDERMODE_CONTINUOUSLY
                if(view.renderMode!=mode)view.renderMode=mode
            }
            MaterialTheme(colorScheme=color,motionScheme=MotionScheme.expressive()){
                val info by remember { WindowInfoTracker.getOrCreate(this).windowLayoutInfo(this) }.collectAsState(null)
                val hinge=info?.displayFeatures?.filterIsInstance<FoldingFeature>()?.firstOrNull{it.isSeparating}
                Surface(Modifier.fillMaxSize()) {
                    BoxWithConstraints(Modifier.safeDrawingPadding()){
                        var reset by remember{mutableStateOf(false)}
                        if(reset)AlertDialog(onDismissRequest={reset=false},title={Text("Restore furniture?")},
                            text={Text("Return all pieces on this floor to their starting positions. Everyone keeps their seat.")},
                            confirmButton={TextButton(onClick={reset=false;play{restorePositions()}}){Text("Restore")}},
                            dismissButton={TextButton(onClick={reset=false}){Text("Cancel")}})
                        var menu by remember{mutableStateOf(false)}
                        var casting by remember{mutableStateOf(false)}
                        var activities by remember{mutableStateOf(false)}
                        var sky by remember{mutableIntStateOf(0)}
                        var clock by remember{mutableIntStateOf(0)}
                        val book=hinge?.orientation==FoldingFeature.Orientation.VERTICAL
                        val table=hinge?.orientation==FoldingFeature.Orientation.HORIZONTAL
                        val wide=book || (!table && (maxWidth>=840.dp || (maxHeight<480.dp && maxWidth>=640.dp)))
                        val size=if(book)maxWidth/2-12.dp else if(maxWidth>=1200.dp)412.dp else if(maxWidth<840.dp)310.dp else 360.dp
                        val foldHeight=maxHeight/2-12.dp
                        val pane=when{
                            wide-> Modifier.width(size).fillMaxHeight().align(Alignment.CenterEnd)
                            table->Modifier.fillMaxWidth().height(foldHeight).align(Alignment.BottomCenter)
                            else->Modifier.fillMaxWidth().heightIn(max=maxHeight*.44f).align(Alignment.BottomCenter)
                        }
                        val pad=if(wide)18.dp else 12.dp
                        var panelHeight by remember { mutableStateOf(0.dp) }
                        val density=androidx.compose.ui.platform.LocalDensity.current
                        Column(Modifier.fillMaxSize().padding(end=if(wide)size+24.dp else 0.dp,
                            bottom=if(wide)0.dp else if(table)foldHeight+24.dp else panelHeight)){
                            Row(Modifier.fillMaxWidth().padding(horizontal=pad,vertical=8.dp),verticalAlignment=Alignment.CenterVertically){
                                Text(if(this@BoxWithConstraints.maxWidth<480.dp)"Office" else "Monster Office",maxLines=1,
                                    style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.Black,modifier=Modifier.weight(1f))
                                TextButton(onClick={play{floor(-1)}}){Text("All floors")}
                                FilledTonalButton(onClick={paused=!paused;val p=paused;play{this.paused=p}},contentPadding=PaddingValues(horizontal=14.dp)){Text(if(paused)"Play" else "Pause")}
                                Box {
                                    TextButton(onClick={menu=true}){Text("More")}
                                    DropdownMenu(expanded=menu,onDismissRequest={menu=false}){
                                        DropdownMenuItem(text={Text("Save photo")},onClick={menu=false;photo()})
                                        DropdownMenuItem(text={Text("Light · "+listOf("Day cycle","Day","Night")[clock])},onClick={clock=(clock+1)%3;val v=clock;play{light=v}})
                                        DropdownMenuItem(text={Text("Weather · "+listOf("Clear","Rain","Snow")[sky])},onClick={sky=(sky+1)%3;val v=sky;play{weather=v}})
                                        DropdownMenuItem(text={Text(if(sound)"Sound on" else "Sound off")},onClick={sound=!sound;if(sound)tones.value.startTone(ToneGenerator.TONE_PROP_BEEP,80)})
                                    }
                                }
                            }
                            AndroidView({view},Modifier.fillMaxSize())
                        }
                        val measure=Modifier.onSizeChanged { panelHeight=with(density){it.height.toDp()} }
                        Column(pane.then(measure).verticalScroll(rememberScrollState()).padding(horizontal=pad,vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                            if(wide) Text("Headquarters",style=MaterialTheme.typography.headlineMedium,fontWeight=FontWeight.Bold)
                            FlowRow(horizontalArrangement=Arrangement.spacedBy(3.dp)){
                                art.floors.forEachIndexed { i,f->
                                    val chosen=level==i
                                    val fill by animateColorAsState(if(chosen)color.primary else color.secondaryContainer)
                                    val radius by animateDpAsState(if(chosen)24.dp else 11.dp)
                                    Button(onClick={play{floor(i)}},shape=RoundedCornerShape(radius),
                                        modifier=Modifier.semantics { this.selected=chosen },
                                        contentPadding=PaddingValues(horizontal=7.dp),
                                        colors=ButtonDefaults.buttonColors(containerColor=fill,contentColor=if(chosen)color.onPrimary else color.onSecondaryContainer)){Text(f.name)}
                                }
                            }
                            val team=remember(level,revision){art.floors.flatMapIndexed { i,f-> if(i==level||level<0)f.seats.mapNotNull{art.cast[it.who]} else emptyList() }}
                            @Composable fun tile(m:Monster,invite:Boolean=false){
                                    val bitmap=remember(m.id){
                                        createBitmap(168,168).apply{
                                            copyPixelsFromBuffer(ByteBuffer.wrap(assets.open(m.id+".rgba").use{it.readBytes()}))
                                        }.asImageBitmap()
                                    }
                                    val round by animateDpAsState(if(selected==m.id)16.dp else 32.dp)
                                    Image(bitmap,m.name,Modifier.size(if(wide)59.dp else 52.dp)
                                        .clip(RoundedCornerShape(round))
                                        .background(if(selected==m.id)color.primaryContainer else color.surfaceContainer)
                                        .clickable{if(invite){casting=false;play{invite(m.id)}}else play{select(m.id)}}.padding(4.dp))
                            }
                            if(wide && this@BoxWithConstraints.maxHeight>=480.dp && level>=0){
                                FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
                                    team.forEach { tile(it) }
                                }
                            } else LazyRow(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                items(team,key={it.id}){tile(it)}
                            }
                            val m=art.cast[selected]
                            Row(verticalAlignment=Alignment.CenterVertically){
                                Text(if(editing)"Move furniture" else m?.name?:"Choose a teammate",style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.Bold,modifier=Modifier.weight(1f))
                                if(level>=0 && !editing && !tracking){
                                    Box{
                                        if(m!=null)TextButton(onClick={activities=true}){Text("Activity")}
                                        DropdownMenu(expanded=activities,onDismissRequest={activities=false}){
                                            for(state in listOf("idle","listening","thinking","working","reading","waiting","celebrating")){
                                                DropdownMenuItem(text={Text(state.replaceFirstChar{it.uppercase()})},onClick={activities=false;play{activity(state)}})
                                            }
                                        }
                                    }
                                    FilledTonalButton(onClick={casting=true},contentPadding=PaddingValues(horizontal=12.dp)){Text("Invite")}
                                }
                            }
                            if(casting) AlertDialog(onDismissRequest={casting=false},confirmButton={TextButton(onClick={casting=false}){Text("Done")}},
                                title={Text("Meet the team")},text={
                                    Column(Modifier.verticalScroll(rememberScrollState())){
                                        Text("Choose someone to invite or visit at their seat.",style=MaterialTheme.typography.bodyMedium)
                                        for((family,group) in art.cast.values.groupBy{it.family}){
                                            Text(family,fontWeight=FontWeight.Bold,modifier=Modifier.padding(vertical=10.dp))
                                            FlowRow(horizontalArrangement=Arrangement.spacedBy(5.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){ group.forEach{tile(it,true)} }
                                        }
                                    }
                                })
                            Text(when{editing->"Drag a piece or move a monster to another seat."
                                note!=""->note
                                else->m?.line?:"Tap a floor to visit."},style=MaterialTheme.typography.bodyMedium)
                            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                if(tracking)Button(onClick={play{tour()}}){Text("Stop following")}
                                else if(editing)FilledTonalButton(onClick={reset=true}){Text("Restore furniture")}
                                else {
                                Button(enabled=m!=null && !editing,onClick={paused=false;play{cheer()}},contentPadding=PaddingValues(horizontal=14.dp)){Text(if(m?.trick.isNullOrEmpty())"Cheer" else "Perform")}
                                FilledTonalButton(enabled=m!=null && level>=0 && !editing,onClick={
                                    val dest=(level+1)%art.floors.size;paused=false;play{send(dest)}
                                }){Text("Elevator")}
                                }
                                if(!editing && !tracking && level>=0 && m!=null)
                                    FilledTonalButton(onClick={paused=false;play{tour()}},contentPadding=PaddingValues(horizontal=11.dp)){Text("Follow")}
                                if(!tracking)TextButton(enabled=level>=0,onClick={editing=!editing;val e=editing;play{edit=e}}){Text(if(editing)"Done" else "Edit")}
                            }
                            if(level>=0 && !editing && !tracking){
                                if(wide) Text("Team scenes",style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.Bold)
                                FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                    art.floors[level].events.forEachIndexed{i,event->
                                        FilledTonalButton(onClick={paused=false;play{perform(i)}},
                                            contentPadding=PaddingValues(horizontal=13.dp),
                                            colors=ButtonDefaults.filledTonalButtonColors(containerColor=color.tertiaryContainer,contentColor=color.onTertiaryContainer)){
                                            Text(event.name)
                                        }
                                    }
                                }
                            }
                            if(wide)Text(if(tracking)"Pinch to zoom. Tap the room to stop following." else "Pinch to zoom. Tap a teammate for a close-up.",style=MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
            }
        }
    }
    override fun onDestroy(){if(tones.isInitialized())tones.value.release();super.onDestroy()}
    override fun onPause(){view.onPause();super.onPause()}
    override fun onResume(){super.onResume();view.onResume()}
}
