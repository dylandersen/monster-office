package office.monster

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.*
import androidx.compose.ui.geometry.*
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.*
import androidx.compose.ui.platform.*
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.*
import androidx.compose.ui.text.font.*
import androidx.compose.ui.text.style.*
import androidx.compose.ui.unit.*
import kotlin.math.*

import androidx.compose.ui.graphics.Color.Companion.White

/** A tiny cut-paper harbor. The post car travels the same line as the 3D cabin. */
@Composable
fun Bay(chapter:Int,modifier:Modifier=Modifier,animate:Boolean=true,train:Float?=null){
    val motion=animate && !LocalQuiet.current
    val clock=if(motion)rememberInfiniteTransition().animateFloat(0f,1f,
        infiniteRepeatable(tween(19800,easing=LinearEasing),RepeatMode.Reverse)) else remember{mutableFloatStateOf(.36f)}
    val evening=chapter>=5
    val dusk=listOf(Color(0xff593f76),Color(0xffee8993),Color(0xffffc68e))
    val sky=listOf(Color(0xff7bd4ce),Color(0xfff5e7b9),Color(0xffffc18d))
    Canvas(modifier.fillMaxWidth().aspectRatio(2.29f).clip(RoundedCornerShape(20.dp))){
        drawRect(Brush.verticalGradient(if(evening)dusk else sky))
        val factor=size.width/360f
        scale(factor,factor,Offset.Zero){
            val t=clock.value
            fun box(c:Color,x:Float,y:Float,w:Float,h:Float,r:Float=0f)=drawRoundRect(c,Offset(x,y),Size(w,h),CornerRadius(r))
            fun circle(c:Color,x:Float,y:Float,r:Float)=drawCircle(c,r,Offset(x,y))
            fun line(c:Color,x:Float,y:Float,u:Float,v:Float,w:Float)=drawLine(c,Offset(x,y),Offset(u,v),w,StrokeCap.Round)
            fun path(c:Color,fn:Path.()->Unit){drawPath(Path().apply(fn),c)}
            fun cloud(x:Float,y:Float,u:Float){
                val c=if(evening)Color(0xfff4bcc1) else Sheet
                box(c,x-25*u,y,55*u,8*u,5*u)
                circle(c,x-8*u,y,8*u);circle(c,x+3*u,y-2*u,10*u);circle(c,x+15*u,y+1*u,6*u)
            }
            fun gull(x:Float,y:Float){
                drawPath(Path().apply{moveTo(x-6,y-2);quadraticTo(x-2,y-3,x,y+2);quadraticTo(x+2,y-3,x+6,y-2)},Ink.copy(.65f),
                    style=Stroke(1.6f,cap=StrokeCap.Round))
            }
            val sun=if(evening)ChalkLight else Honey
            circle(sun.copy(.26f),230f,49f,34f);circle(sun,230f,49f,26f)
            if(evening){
                circle(Color(0xffc16e94),221f,42f,23f)
                repeat(15){drawStar(15f+(it*63%350),8f+it*7%43,if(it%2==0)1.8f else 3f,Cream,points=4)}
            }
            cloud(161f-t*31,30f,.83f);cloud(312f+t*20,28f,1.37f);cloud(34f+t*20,16f,.78f)
            cloud(228f+t*19,67f,.67f)
            gull(166f+t*34,53f+4*cos(7f*t));gull(151f+t*34,41f+6*sin(7f*t));gull(103f+t*22,24f+2*sin(7f*t))
            val shore=if(evening)Color(0xff625579) else Color(0xff82b897)
            path(shore){
                moveTo(0f,123f);lineTo(0f,83f)
                quadraticTo(66f,55f,128f,97f)
                quadraticTo(163f,82f,209f,113f)
                quadraticTo(300f,53f,362f,91f)
                lineTo(365f,123f);close()
            }
            box(if(evening)Color(0xff3a6a84) else Color(0xff36a8a3),0f,114f,360f,50f)
            repeat(44){i->
                val y=116f+(i*7%42)
                val x=(i*23%352)+cos(y+t*10)*5f
                val c=if(abs(x-225)<28f)ChalkLight else Sea
                line(c.copy(.52f),x,y,x+2f+i*7%16,y,if(i%2==0)1f else 2.3f)
            }
            fun pine(x:Float,y:Float,h:Float,c:Color){
                line(Ink,x,y,x,y-h*.48f,h*.1f)
                box(c,x-h*.24f,y-h,h*.48f,h*.82f,h*.25f)
                line(Ink.copy(.38f),x,y-h*.16f,x,y-h*.56f,h*.05f)
            }
            for(i in 0..5)pine(260f+i*21f,122f-i%2*7,28f+i*3f,if(i%2==1)Moss else Color(0xff548a69))
            path(Ink){moveTo(218f,144f);quadraticTo(255f,97f,360f,105f);lineTo(360f,150f);close()}
            path(Color(0xff7caa6c)){moveTo(222f,139f);quadraticTo(265f,97f,362f,108f);lineTo(362f,132f);close()}
            // Lantern House, keeper's quarters and rotating light.
            val red=Color(0xffce5348)
            val dark=Color(0xff1f504d)
            if(chapter>0){
                rotate(6f*sin(t*8),Offset(294f,48f)){
                    path(Color(0xffffefa1).copy(.6f)){moveTo(300f,48f);lineTo(383f,8f);lineTo(383f,65f);close()}
                }
            }
            path(Cream){moveTo(276f,116f);lineTo(285f,54f);lineTo(303f,54f);lineTo(312f,116f);close()}
            path(red){moveTo(280f,88f);lineTo(282f,74f);lineTo(305f,68f);lineTo(307f,83f);close()}
            box(dark,288f,95f,12f,21f,6f);box(dark,282f,38f,24f,19f,2f);box(Honey,286f,41f,16f,12f,2f)
            box(dark,277f,54f,34f,5f,2f);box(dark,293f,40f,2f,13f)
            path(red){moveTo(277f,39f);lineTo(294f,26f);lineTo(311f,39f);close()}
            circle(Honey,294f,26f,3f);circle(dark,295f,65f,3f)
            box(Cream,245f,94f,31f,27f,2f);box(red,241f,87f,38f,12f,3f);box(Moss,257f,105f,8f,16f,3f)
            pine(318f,118f,42f,Color(0xff419578));pine(330f,123f,26f,Sea)
            path(Ink){moveTo(0f,111f);quadraticTo(92f,105f,142f,142f);lineTo(0f,168f);close()}
            box(Ink,10f,43f,82f,85f,6f)
            for(j in 0..3){
                val y=42f+j*20
                box(if(j%2==1)ShellLight else Cream,8f,y,86f,19f)
                for(i in 0..4){
                    box(if(evening && (i+j)%3==0)Honey else Moss,14f+i*16,y+5,11f,14f,3f)
                    box(Sea.copy(.63f),15f+i*16,y+6,7f,2f,1f)
                }
                box(dark,4f,y-2,94f,5f,2f)
            }
            box(Coral,24f,31f,53f,10f,4f);box(dark,50f,21f,2f,10f)
            path(Coral){moveTo(52f,20f);lineTo(67f,24f);lineTo(52f,28f);close()}
            for(i in 0..3)pine(i*24f,130f+i*3,29f+(3-i)*8,if(i%2==0)Moss else Color(0xff9fbd62))
            line(dark,89f,63f,89f,27f,4f);line(dark,264f,90f,264f,51f,4f)
            val par=train?.let{.08f+it*.84f}?:if(motion).08f+t*.84f else .36f
            drawPath(Path().apply{moveTo(89f,29f);quadraticTo(181f,66f,264f,52f)},dark,style=Stroke(2f))
            val x=(1-par).pow(2)*89+2*par*(1-par)*181+par*par*264
            val y=(1-par).pow(2)*29+2*par*(1-par)*66+par*par*52
            rotate(sin(t*10)*3,Offset(x,y)){
                line(Ink,x,y,x,y+11,3f)
                box(Ink,x-18,y+9,36f,28f,9f);box(Coral,x-17,y+8,34f,27f,8f)
                box(Cream,x-14,y+11,28f,14f,4f);box(Ink,x-1,y+11,2f,14f)
                box(Honey,x-12,y+28,24f,3f,2f)
                circle(Moss,x-7,y+21,4f);circle(Color(0xffb584bf),x+7,y+21,4f)
                for(u in listOf(-8f,-5f,6f,9f))circle(Ink,x+u,y+21,.8f)
            }
            val boat=138f+t*62
            box(Ink,boat,135f,24f,6f,4f)
            line(Toffee,boat+12f,134f,boat+12f,113f,1.5f)
            path(ChalkLight){moveTo(boat+10,114f);lineTo(boat+10,132f);lineTo(boat,132f);close()}
            path(Coral){moveTo(boat+14,119f);lineTo(boat+14,132f);lineTo(boat+24,132f);close()}
        }
    }
}
private val ChalkLight=Color(0xfffff0b6)
private val ShellLight=Color(0xffffcfa4)

@Composable
fun Celebrate(tint:Color=Honey){
    if(LocalQuiet.current)return
    val p=remember{Animatable(0f)}
    LaunchedEffect(Unit){p.animateTo(1f,tween(1750,easing=LinearEasing))}
    Canvas(Modifier.fillMaxSize()){
        val f=p.value
        if(f>=1f)return@Canvas
        for(i in 0..61){
            val wing=if(i%2==0)1 else -1
            val t=(f-i%7*.033f).coerceIn(0f,1f)
            val x=size.width*(.5f+wing*(.5f-t*(.4f+(i*7%13)*.045f)))
            val y=size.height*(.66f-t*(2.22f+i%5*.15f)+t*t*3.3f)
            val c=listOf(tint,Coral,Sea,Lime,Color(0xff9a80ca))[i%5].copy(alpha=(1f-t.pow(4)))
            val r=(3+i%4).dp.toPx()
            rotate(t*580f+i*20f,Offset(x,y)){
                if(i%3==0)drawStar(x,y,r*1.5f,c,points=4)
                else drawRoundRect(c,Offset(x-r*.5f,y-r),Size(r,2*r),CornerRadius(r*.22f))
            }
        }
    }
}
