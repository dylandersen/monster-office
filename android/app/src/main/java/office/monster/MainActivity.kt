package office.monster

import android.animation.ValueAnimator
import androidx.activity.result.contract.ActivityResultContracts
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.*
import android.view.ViewConfiguration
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
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.SystemBarStyle
import androidx.compose.runtime.*
import androidx.window.layout.*
import kotlin.math.*

private class OfficeSurface(context:android.content.Context):GLSurfaceView(context){
    override fun performClick():Boolean=super.performClick()
}

class MainActivity:ComponentActivity() {
    private lateinit var view:OfficeSurface
    private lateinit var stage:Stage
    private lateinit var desk:Desk
    private val saveFile=registerForActivityResult(ActivityResultContracts.CreateDocument("application/json")){uri->
        if(uri!=null && ::desk.isInitialized){
            val simple=getSharedPreferences("exports",MODE_PRIVATE).getBoolean("simple",false)
            play{
                val json=art.catalog.encode(floors,simple)
                runOnUiThread{
                    lifecycleScope.launch{
                        val ok=withContext(Dispatchers.IO){
                            runCatching{
                                checkNotNull(contentResolver.openOutputStream(uri,"wt")).bufferedWriter().use{it.write(json)}
                            }.isSuccess
                        }
                        desk.toast=if(ok)"Room layout saved." else "Unable to write this file."
                    }
                }
            }
        }
    }
    private val loadFile=registerForActivityResult(ActivityResultContracts.OpenDocument()){uri->
        if(uri!=null && ::desk.isInitialized){
            lifecycleScope.launch{
                val raw=withContext(Dispatchers.IO){
                    runCatching{
                        checkNotNull(contentResolver.openInputStream(uri)).bufferedReader().use{input->
                            val value=StringBuilder()
                            val part=CharArray(4096)
                            while(true){
                                val n=input.read(part)
                                if(n<0)break
                                value.append(part,0,n)
                                require(value.length<=MAX_ROOM_BYTES)
                            }
                            value.toString()
                        }
                    }.getOrNull()
                }
                if(raw==null)desk.toast="Couldn’t read this layout. Your rooms are unchanged."
                else play{importRooms(raw){message->runOnUiThread{desk.toast=message}}}
            }
        }
    }
    private val tones=lazy{ToneGenerator(AudioManager.STREAM_MUSIC,22)}
    private fun sound(event:String){
        if(desk.sound && desk.active)tones.value.startTone(if(event=="lift")ToneGenerator.TONE_PROP_BEEP else ToneGenerator.TONE_PROP_ACK,95)
    }
    private fun photo(){
        if(view.width<=0 || view.height<=0)return
        val image=createBitmap(view.width,view.height)
        fun result(ok:Boolean)=runOnUiThread{
            if(ok)desk.mark("photo")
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
    private fun play(f:Stage.()->Unit){view.queueEvent{stage.f()};view.requestRender()}
    override fun onKeyDown(keyCode:Int,event:KeyEvent):Boolean{
        if(!::desk.isInitialized || !desk.scene)return super.onKeyDown(keyCode,event)
        if(desk.editing && event.isCtrlPressed && keyCode==KeyEvent.KEYCODE_Z){
            val forward=event.isShiftPressed
            desk.arrange{undo(forward)}
            return true
        }
        if(desk.editing && keyCode==KeyEvent.KEYCODE_R){desk.arrange{change(turn=1)};return true}
        if(event.hasNoModifiers() && keyCode in KeyEvent.KEYCODE_0..KeyEvent.KEYCODE_0+desk.art.floors.size){
            desk.changeFloor(keyCode-KeyEvent.KEYCODE_0-1)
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
        desk=Desk(art,::play,::photo,::sound)
        stage=Stage(art){who,index,message,follow->runOnUiThread{desk.report(who,index,message,follow)}}
        stage.who=desk.selected
        stage.onJourney={value->runOnUiThread{if(desk.tracking)desk.journey=value}}
        stage.onArrival={id,from,to->runOnUiThread{desk.arrive(id,from,to)}}
        stage.onEdit={value->runOnUiThread{desk.syncEdit(value)}}
        stage.onSelection={selection->runOnUiThread{desk.selection=selection}}
        desk.export={web->
            getSharedPreferences("exports",MODE_PRIVATE).edit().putBoolean("simple",web).apply()
            saveFile.launch(if(web)"monster-office-layout.json" else "lantern-campus.json")
        }
        desk.importRooms={loadFile.launch(arrayOf("application/json","text/plain","application/octet-stream"))}
        stage.onEffect={event->runOnUiThread{
            when {
                event.startsWith("show-") || event in setOf("elevator","tram","decor")->desk.mark(event)
                else->sound(event)
            }
        }}
        stage.reduced=desk.reduced
        stage.weather=desk.weather
        stage.light=desk.light
        view=OfficeSurface(this).apply {
            setEGLContextClientVersion(3)
            setEGLConfigChooser(8,8,8,8,24,0)
            preserveEGLContextOnPause=true
            setRenderer(stage)
            contentDescription="Office. Tap a monster to follow. Drag to pan and pinch to zoom."
        }
        val slop=ViewConfiguration.get(this).scaledTouchSlop.toFloat()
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
            if(!desk.scene)return@setOnTouchListener false
            detector.onTouchEvent(e)
            val a=e.x;val b=e.y
            val dx=a-x;val dy=b-y
            when(e.actionMasked){
                MotionEvent.ACTION_DOWN->{delta=0f;play{begin(a,b)}}
                MotionEvent.ACTION_MOVE->{
                    delta+=hypot(dx,dy)
                    if(!detector.isInProgress && e.pointerCount==1 && delta>slop)play{move(a,b,dx,dy,1f)}
                }
                MotionEvent.ACTION_POINTER_DOWN->{delta=1000f;play{cancelGesture()}}
                MotionEvent.ACTION_UP,MotionEvent.ACTION_CANCEL->{
                    val cancelled=e.actionMasked==MotionEvent.ACTION_CANCEL
                    val tap=delta<=slop && !desk.editing && !cancelled
                    play{if(cancelled)cancelGesture() else release(a,b)}
                    if(tap){tapPoint=Point(a,b);view.performClick()}
                }
            }
            x=a;y=b;true
        }
        setContent {
            PostTheme(desk.reduced){
                val info by remember { WindowInfoTracker.getOrCreate(this).windowLayoutInfo(this) }.collectAsState(null)
                val hinge=info?.displayFeatures?.filterIsInstance<FoldingFeature>()?.firstOrNull{it.isSeparating}
                GameRoot(desk,view,hinge)
            }
        }
    }
    override fun onDestroy(){if(tones.isInitialized())tones.value.release();super.onDestroy()}
    override fun onPause(){desk.active=false;view.onPause();super.onPause()}
    override fun onResume(){
        super.onResume()
        view.onResume()
        desk.systemReduced=!ValueAnimator.areAnimatorsEnabled()
        desk.settings()
        desk.active=true
    }
}
