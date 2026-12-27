package office.monster

import android.content.Context
import android.graphics.SurfaceTexture
import android.opengl.EGL14.*
import android.os.Handler
import android.os.HandlerThread
import android.view.Choreographer
import android.view.TextureView
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.semantics.*

data class Exhibit(
    val ids:List<String>,
    val station:Trade?=null,
    val step:Int=0,
    val reaction:String="",
    val angle:Float=0f,
    val looks:Map<String,Look> = emptyMap(),
    val reduced:Boolean=false
)

/**
 * A transparent miniature stage for letters and dress-up. A TextureView can be
 * clipped, transformed and placed between Compose layers. The GL thread owns the
 * texture until its last swap. It runs only while the card is on screen.
 */
private class MiniView(context:Context,private val art:Art,private val unavailable:()->Unit):
    TextureView(context), TextureView.SurfaceTextureListener {
    private var worker:Painter?=null
    private var exhibit:Exhibit?=null
    private var live=false
    init {
        isOpaque=false
        surfaceTextureListener=this
    }
    fun display(value:Exhibit,active:Boolean){
        live=active;exhibit=value
        worker?.change(value,live)
    }
    override fun onSurfaceTextureAvailable(image:SurfaceTexture,w:Int,h:Int){
        val painter=Painter(image,art,w,h){post{unavailable()}}
        worker=painter
        exhibit?.let{painter.change(it,live)}
    }
    override fun onSurfaceTextureSizeChanged(image:SurfaceTexture,w:Int,h:Int){worker?.resize(w,h)}
    override fun onSurfaceTextureUpdated(image:SurfaceTexture){}
    override fun onSurfaceTextureDestroyed(image:SurfaceTexture):Boolean{
        val p=worker?:return true
        worker=null
        p.close()
        return false
    }
}

private class Painter(private val image:SurfaceTexture,art:Art,private var width:Int,private var height:Int,
                      val failure:()->Unit):Choreographer.FrameCallback {
    private val thread=HandlerThread("Lantern portrait").apply{start()}
    private val queue=Handler(thread.looper)
    private var display=EGL_NO_DISPLAY
    private var context=EGL_NO_CONTEXT
    private var surface=EGL_NO_SURFACE
    private val stage=Stage(art){_,_,_,_->}
    private var playing=false
    private var scheduled=false
    private var initialized=false
    private var broken=false
    private var layout=true
    private var previous=0L
    private var disposed=false
    private fun setup(){
        display=eglGetDisplay(EGL_DEFAULT_DISPLAY)
        check(display!=EGL_NO_DISPLAY && eglInitialize(display,null,0,null,0))
        val attrs=intArrayOf(EGL_RENDERABLE_TYPE,0x40, EGL_SURFACE_TYPE,EGL_WINDOW_BIT,
            EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_DEPTH_SIZE,24,EGL_NONE)
        val configs=arrayOfNulls<android.opengl.EGLConfig>(1)
        val count=IntArray(1)
        check(eglChooseConfig(display,attrs,0,configs,0,1,count,0) && count[0]>0)
        val config=configs[0]
        context=eglCreateContext(display,config,EGL_NO_CONTEXT,intArrayOf(EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE),0)
        check(context!=EGL_NO_CONTEXT)
        surface=eglCreateWindowSurface(display,config,image,intArrayOf(EGL_NONE),0)
        check(surface!=EGL_NO_SURFACE && eglMakeCurrent(display,surface,surface,context))
        stage.onSurfaceCreated(null,null)
        initialized=true
    }
    private fun request(){
        if(!disposed && !broken && !scheduled && playing && stage.exhibit!=null){
            scheduled=true
            Choreographer.getInstance().postFrameCallback(this)
        }
    }
    fun change(data:Exhibit,active:Boolean){
        queue.post{
            stage.exhibit=data
            stage.reduced=data.reduced
            playing=active
            request()
        }
    }
    fun resize(w:Int,h:Int){
        queue.post{width=w;height=h;layout=true;request()}
    }
    override fun doFrame(frameTimeNanos:Long){
        scheduled=false
        if(!playing || disposed || broken)return
        try{
            if(!initialized)setup()
            if(layout){
                stage.onSurfaceChanged(null,width,height)
                layout=false
            }
            // 30 fps is ample for the idle figures. Promptly redraw manual rotation.
            if(frameTimeNanos-previous>=31_000_000L || stage.reduced || stage.exhibit?.station==null){
                stage.onDrawFrame(null)
                previous=frameTimeNanos
                check(eglSwapBuffers(display,surface))
            }
            if(!stage.reduced)request()
        }catch(e:RuntimeException){
            broken=true
            android.util.Log.e("Lantern","Portrait renderer unavailable",e)
            failure()
        }
    }
    fun close(){
        queue.post{
            disposed=true
            Choreographer.getInstance().removeFrameCallback(this)
            if(display!=EGL_NO_DISPLAY){
                eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT)
                if(surface!=EGL_NO_SURFACE)eglDestroySurface(display,surface)
                if(context!=EGL_NO_CONTEXT)eglDestroyContext(display,context)
                eglReleaseThread()
                eglTerminate(display)
            }
            image.release()
            thread.quitSafely()
        }
    }
}

@Composable
fun Miniatures(d:Desk,value:Exhibit,modifier:Modifier=Modifier){
    var fallback by remember{mutableStateOf(false)}
    val active=d.active
    val data=value.copy(reduced=d.reduced)
    val description=data.ids.joinToString(" and "){d.name(it)}
    if(!fallback)AndroidView(
        factory={MiniView(it,d.art){fallback=true}},
        modifier=modifier.clearAndSetSemantics{contentDescription=description},
        update={it.display(data,active)}
    ) else Face(data.ids.first(),modifier=modifier,description=description)
}
