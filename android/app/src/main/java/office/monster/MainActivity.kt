package office.monster

import android.animation.ValueAnimator
import android.graphics.Bitmap
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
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

class MainActivity:ComponentActivity() {
    private lateinit var view:GLSurfaceView
    private lateinit var stage:Stage
    private val color=lightColorScheme(
        primary=Color(0xff155743),onPrimary=Color.White,
        primaryContainer=Color(0xffcceaa8),onPrimaryContainer=Color(0xff143722),
        secondaryContainer=Color(0xffe1ead8),onSecondaryContainer=Color(0xff284438),
        tertiaryContainer=Color(0xffffdbbd),onTertiaryContainer=Color(0xff633009),
        surface=Color(0xfffffbef),surfaceContainer=Color(0xfff4f1e5),onSurface=Color(0xff203b31))
    private var selected by mutableStateOf("moss")
    private var level by mutableIntStateOf(1)
    private var note by mutableStateOf("")
    private var editing by mutableStateOf(false)
    private var paused by mutableStateOf(false)
    private var revision by mutableIntStateOf(0)
    private fun play(f:Stage.()->Unit){view.queueEvent{stage.f()}}
    override fun onCreate(state:Bundle?){
        super.onCreate(state)
        enableEdgeToEdge()
        val art=Art(this)
        selected=art.floors[1].seats.firstOrNull{it.who!=""}?.who.orEmpty()
        stage=Stage(art){who,index,message->runOnUiThread{selected=who;level=index;note=message;revision++}}
        stage.who=selected
        stage.reduced=!ValueAnimator.areAnimatorsEnabled()
        view=GLSurfaceView(this).apply {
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
                    play{release(a,b);if(tap)tap(a,b)}
                }
            }
            x=a;y=b;true
        }
        setContent {
            MaterialTheme(colorScheme=color,motionScheme=MotionScheme.expressive()){
                val info by remember { WindowInfoTracker.getOrCreate(this).windowLayoutInfo(this) }.collectAsState(null)
                val hinge=info?.displayFeatures?.filterIsInstance<FoldingFeature>()?.firstOrNull{it.isSeparating}
                Surface(Modifier.fillMaxSize()) {
                    BoxWithConstraints(Modifier.safeDrawingPadding()){
                        val book=hinge?.orientation==FoldingFeature.Orientation.VERTICAL
                        val table=hinge?.orientation==FoldingFeature.Orientation.HORIZONTAL
                        val wide=book || (!table && (maxWidth>=840.dp || maxHeight<480.dp))
                        val size=if(book)maxWidth/2-12.dp else if(maxWidth>=1200.dp)412.dp else if(maxWidth<840.dp)284.dp else 360.dp
                        val foldHeight=maxHeight/2-12.dp
                        val pane=when{
                            wide-> Modifier.width(size).fillMaxHeight().align(Alignment.CenterEnd)
                            table->Modifier.fillMaxWidth().height(foldHeight).align(Alignment.BottomCenter)
                            else->Modifier.fillMaxWidth().heightIn(max=maxHeight*.44f).align(Alignment.BottomCenter)
                        }
                        val pad=if(wide)24.dp else 16.dp
                        var panelHeight by remember { mutableStateOf(0.dp) }
                        val density=androidx.compose.ui.platform.LocalDensity.current
                        Column(Modifier.fillMaxSize().padding(end=if(wide)size+24.dp else 0.dp,
                            bottom=if(wide)0.dp else if(table)foldHeight+24.dp else panelHeight)){
                            Row(Modifier.fillMaxWidth().padding(horizontal=pad,vertical=8.dp),verticalAlignment=Alignment.CenterVertically){
                                Text("Monster Office",style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.Black,modifier=Modifier.weight(1f))
                                TextButton(onClick={play{floor(-1)}}){Text("All floors")}
                                FilledTonalButton(onClick={paused=!paused;val p=paused;play{this.paused=p}}){Text(if(paused)"Play" else "Pause")}
                            }
                            AndroidView({view},Modifier.fillMaxSize())
                        }
                        val measure=Modifier.onSizeChanged { panelHeight=with(density){it.height.toDp()} }
                        Column(pane.then(measure).verticalScroll(rememberScrollState()).padding(horizontal=pad,vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                            if(wide) Text("Headquarters",style=MaterialTheme.typography.headlineMedium,fontWeight=FontWeight.Bold)
                            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(4.dp)){
                                art.floors.forEachIndexed { i,f->
                                    if(level==i)Button(onClick={play{floor(i)}}){Text(f.name)}
                                    else FilledTonalButton(onClick={play{floor(i)}}){Text(f.name)}
                                }
                            }
                            val team=remember(level,revision){art.floors.flatMapIndexed { i,f-> if(i==level||level<0)f.seats.mapNotNull{art.cast[it.who]} else emptyList() }}
                            @Composable fun tile(m:Monster){
                                    val bitmap=remember(m.id){
                                        Bitmap.createBitmap(168,168,Bitmap.Config.ARGB_8888).apply{
                                            copyPixelsFromBuffer(ByteBuffer.wrap(assets.open(m.id+".rgba").use{it.readBytes()}))
                                        }.asImageBitmap()
                                    }
                                    Image(bitmap,m.name,Modifier.size(if(wide)61.dp else 52.dp)
                                        .background(if(selected==m.id)color.primaryContainer else color.surfaceContainer,RoundedCornerShape(if(selected==m.id)20.dp else 32.dp))
                                        .clickable{play{select(m.id)}}.padding(4.dp))
                            }
                            if(wide && this@BoxWithConstraints.maxHeight>=480.dp){
                                FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){
                                    team.forEach { tile(it) }
                                }
                            } else LazyRow(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                items(team,key={it.id}){tile(it)}
                            }
                            val m=art.cast[selected]
                            Text(if(editing)"Move furniture" else m?.name?:"Choose a teammate",style=MaterialTheme.typography.titleLarge,fontWeight=FontWeight.Bold)
                            Text(when{editing->"Drag a piece or move a monster to another seat."
                                note!=""->note
                                else->m?.line?:"Tap a floor to visit."},style=MaterialTheme.typography.bodyMedium)
                            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                                Button(enabled=m!=null && !editing,onClick={paused=false;play{cheer()}}){Text("Cheer")}
                                FilledTonalButton(enabled=m!=null && level>=0 && !editing,onClick={
                                    val dest=(level+1)%art.floors.size;paused=false;play{send(dest)}
                                }){Text("Elevator")}
                                TextButton(onClick={editing=!editing;val e=editing;play{edit=e}}){Text(if(editing)"Done" else "Edit")}
                            }
                            if(wide)Text("Pinch to zoom. Tap a teammate for a close-up.",style=MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
            }
        }
    }
    override fun onPause(){view.onPause();super.onPause()}
    override fun onResume(){super.onResume();view.onResume()}
}
