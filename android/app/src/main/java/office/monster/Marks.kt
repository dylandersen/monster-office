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

/** The same small woodcut marks appear on the stops, puzzle pieces and stamps. */
enum class Mark {
    MAIL, HEART, STAR, BADGE, COIN, BUILDING, CREW, MAP, JOURNAL, STYLE, GEAR, LIFT, GIFT,
    CAKE, PIPE, LIGHT, FLOWER, MOON, BOX, FISH, BEACON,
    HOME, NEXT, BACK, CLOSE, MORE, CHECK, LOCK, PLAY, PAUSE, RESET, UNDO, HINT, CAMERA,
    WRENCH, PIN, NOTE, SOUND, CLOUD, SUN, REPLAY, PLUS, MINUS, EYE, TRAIN, BOOKMARK, SEARCH, EXPAND, COLLAPSE
}
val Trade.mark get()=Mark.entries[Mark.CAKE.ordinal+ordinal]
val Trade.paper get()=Color(listOf(0xffffded2,0xffbdeade,0xffffe3a2,0xffd8edb5,0xffdad6f8,0xffffd3b1,0xffc0e7f4,0xffffdd99)[ordinal])
val Trade.ink get()=Color(listOf(0xff99445c,0xff076450,0xff87470f,0xff316032,0xff543e94,0xff8d4320,0xff195677,0xff86481c)[ordinal])
val Trade.unit get()=listOf("sugar","ink","sparks","petals","stardust","twine","pearls","glass")[ordinal]

@Composable
fun Stamp(mark:Mark, size:Dp=24.dp, color:Color=Ink, modifier:Modifier=Modifier, painted:Boolean=false){
    Canvas(modifier.size(size)){drawMark(mark,color,painted)}
}

fun DrawScope.drawStar(x:Float,y:Float,r:Float,c:Color,inner:Float=.54f,points:Int=5){
    val path=Path()
    for(i in 0 until points*2){
        val a=PI*i/points-PI*.5f
        val d=if(i%2==0)r else r*inner
        val u=x+d*cos(a).toFloat();val v=y+d*sin(a).toFloat()
        if(i==0)path.moveTo(u,v) else path.lineTo(u,v)
    }
    path.close()
    drawPath(path,c)
    drawPath(path,c,style=Stroke(width=r*.13f,join=StrokeJoin.Round))
}
fun DrawScope.drawMark(mark:Mark,ink:Color=Ink,painted:Boolean=true,scale:Float=size.minDimension/40f){
    scale(scale,scale,Offset.Zero){
        val accent=if(painted)Honey else ink
        val blush=if(painted)Coral else ink
        val foam=if(painted)Sea else ink
        val milk=if(painted)Cream else Color.Transparent
        fun line(x:Int,y:Int,u:Int,v:Int,c:Color=ink,w:Float=3.3f){
            drawLine(c,Offset(x.toFloat(),y.toFloat()),Offset(u.toFloat(),v.toFloat()),w,StrokeCap.Round)
        }
        fun dot(x:Int,y:Int,r:Float,c:Color=ink){drawCircle(c,r,Offset(x.toFloat(),y.toFloat()))}
        fun oval(x:Int,y:Int,w:Int,h:Int,c:Color=ink){
            drawOval(c,Offset(x.toFloat(),y.toFloat()),Size(w.toFloat(),h.toFloat()))
        }
        fun circle(x:Int,y:Int,r:Float,c:Color=ink,w:Float=3f){drawCircle(c,r,Offset(x.toFloat(),y.toFloat()),style=Stroke(w))}
        fun rect(x:Int,y:Int,w:Int,h:Int,r:Int,c:Color=ink,stroke:Float=0f){
            drawRoundRect(c,Offset(x.toFloat(),y.toFloat()),Size(w.toFloat(),h.toFloat()),CornerRadius(r.toFloat()),
                style=if(stroke==0f)Fill else Stroke(stroke))
        }
        fun path(c:Color=ink,w:Float=0f,fn:Path.()->Unit){
            drawPath(Path().apply(fn),c,style=if(w==0f)Fill else Stroke(w,cap=StrokeCap.Round,join=StrokeJoin.Round))
        }
        fun arrow(r:Int){
            line(20-13*r,20,20+12*r,20)
            line(20+3*r,10,20+13*r,20)
            line(20+3*r,30,20+13*r,20)
        }
        when(mark){
            Mark.MAIL->{
                rect(4,9,32,23,5,milk);rect(4,9,32,23,5,ink,3f)
                line(6,12,20,23);line(34,12,20,23)
                if(painted){dot(20,22,5f,blush);dot(19,21,1.5f,milk)}
            }
            Mark.COIN->{
                dot(20,22,17.2f,if(painted)Toffee else ink);dot(20,19,17f,accent)
                circle(20,19,12.8f,if(painted)Color(0xffffed9e) else Cream,2f)
                for(x in listOf(16,24))for(y in listOf(15,23))dot(x,y,2.5f,if(painted)Toffee else Cream)
            }
            Mark.HEART->{
                path(blush){
                    moveTo(20f,35f);cubicTo(-7f,18f,8f,-3f,20f,11f)
                    cubicTo(32f,-3f,47f,18f,20f,35f)
                }
                if(painted)oval(10,11,6,4,milk)
            }
            Mark.STAR->{drawStar(20f,21f,17f,if(painted)Toffee else ink);drawStar(20f,19f,17f,accent)}
            Mark.BADGE->{
                line(16,24,13,35,blush,8f);line(24,24,28,35,blush,8f)
                dot(20,17,14f,accent);circle(20,17,13f,ink,2.5f)
                drawStar(20f,17f,8f,if(painted)Toffee else Cream)
            }
            Mark.BUILDING->{
                rect(6,5,21,30,4,foam);rect(6,5,21,30,4,ink,2.8f)
                rect(23,15,12,20,3,accent);rect(23,15,12,20,3,ink,2.8f)
                for(x in listOf(12,19))for(y in listOf(12,20))rect(x-2,y-2,4,4,1,Cream)
                rect(13,26,5,9,2,Cream);line(3,35,37,35)
            }
            Mark.CREW->{
                line(12,13,8,7,ink,4f);line(19,13,22,6,ink,4f)
                rect(3,11,23,22,10,foam);rect(3,11,23,22,10,ink,2.7f)
                for(i in listOf(10,17))dot(i,21,2f,if(painted)ink else Cream)
                dot(30,25,8.5f,if(painted)accent else Cream)
                circle(30,25,8.8f,ink,2.7f);dot(30,24,2.4f)
                dot(30,13,2.8f,blush)
            }
            Mark.MAP->{
                path(milk){moveTo(4f,10f);lineTo(15f,5f);lineTo(26f,10f);lineTo(36f,6f);lineTo(36f,30f)
                    lineTo(26f,35f);lineTo(14f,30f);lineTo(4f,34f);close()}
                path(ink,3f){moveTo(4f,10f);lineTo(15f,5f);lineTo(26f,10f);lineTo(36f,6f);lineTo(36f,30f)
                    lineTo(26f,35f);lineTo(14f,30f);lineTo(4f,34f);close()}
                line(15,5,15,30);line(26,10,26,35);dot(22,16,5f,blush)
            }
            Mark.JOURNAL->{
                rect(7,5,27,30,5,foam);rect(7,5,27,30,5,ink,3f)
                rect(15,10,14,12,3,Cream)
                drawStar(22f,16f,5f,blush)
                for(y in 11..30 step 9)line(4,y,10,y,if(painted)ink else Cream)
                line(17,28,26,28,if(painted)milk else Cream,2.7f)
            }
            Mark.STYLE->{
                path(blush){moveTo(5f,25f);quadraticTo(9f,-3f,27f,10f);lineTo(35f,25f);close()}
                rect(3,22,34,9,4,accent);rect(3,22,34,9,4,ink,2.5f)
                dot(25,10,6f,if(painted)milk else ink);circle(25,10,5.7f,ink,2.5f)
            }
            Mark.GEAR->{
                for(i in 0..7)rotate(45f*i,Offset(20f,20f)){line(20,4,20,9,w=5.5f)}
                circle(20,20,11.5f,ink,5f);dot(20,20,4f)
            }
            Mark.LIFT->{
                rect(5,4,30,32,5,ink,3f)
                line(14,13,14,27);line(10,18,14,13);line(18,18,14,13)
                line(26,13,26,27);line(22,22,26,27);line(30,22,26,27)
            }
            Mark.GIFT->{
                rect(6,16,28,19,3,blush);rect(3,12,34,9,3,accent)
                circle(14,9,5f,blush);circle(26,9,5f,blush)
                line(20,12,20,35,if(painted)milk else Cream,4f)
            }
            Mark.CAKE->{
                rect(4,14,32,19,5,blush);rect(4,13,32,9,4,if(painted)milk else ink)
                line(6,26,34,26,Cream,3f);dot(21,10,6f,blush);line(23,6,27,3,foam)
                line(3,35,37,35)
            }
            Mark.PIPE->{
                path(if(painted)Toffee else ink,10f){moveTo(5f,28f);lineTo(16f,28f);quadraticTo(26f,28f,26f,18f);lineTo(26f,6f)}
                path(if(painted)Honey else Cream,4f){moveTo(5f,28f);lineTo(16f,28f);quadraticTo(26f,28f,26f,18f);lineTo(26f,6f)}
                line(6,21,6,35,w=5f);line(19,5,33,5,w=5f)
            }
            Mark.LIGHT,Mark.HINT->{
                dot(20,15,12f,accent)
                circle(20,15,12f,ink,2.8f);line(15,30,25,30,w=4f);line(17,35,23,35)
                if(painted)line(14,14,17,10,milk,3.5f)
            }
            Mark.FLOWER->{
                for(i in 0..5)rotate(60f*i,Offset(20f,20f)){dot(20,10,7.5f,blush)}
                dot(20,20,7.7f,if(painted)accent else Cream)
            }
            Mark.MOON->{
                path(if(painted)Color(0xff7567c5) else ink){
                    moveTo(25f,4f);cubicTo(-1f,-1f,-2f,37f,21f,36f);quadraticTo(34f,35f,37f,22f)
                    cubicTo(21f,32f,11f,11f,25f,4f)
                }
                drawStar(29f,13f,7f,accent)
            }
            Mark.BOX->{
                rect(4,6,32,29,4,if(painted)Color(0xffd88e57) else ink)
                rect(16,6,8,12,1,if(painted)Honey else Cream)
                rect(9,23,12,7,2,Cream);line(12,26,17,26,ink,1.8f)
                rect(4,6,32,29,4,ink,2.2f)
            }
            Mark.FISH->{
                path(foam){moveTo(13f,20f);lineTo(3f,10f);lineTo(4f,30f);close()}
                oval(9,9,28,22,if(painted)Coral else ink)
                dot(28,18,3f,Cream);dot(29,18,1.6f,ink)
                if(painted)line(17,14,17,25,milk,3f)
            }
            Mark.BEACON->{
                path(blush){moveTo(9f,35f);lineTo(14f,13f);lineTo(26f,13f);lineTo(31f,35f);close()}
                line(14,26,25,21,Cream,4f);rect(12,7,16,9,2,accent);line(9,16,31,16)
                line(11,6,20,3);line(20,3,29,6);line(6,35,34,35)
            }
            Mark.HOME->{line(4,19,20,5);line(20,5,36,19);rect(9,18,22,16,3);rect(17,23,6,12,2,Cream)}
            Mark.NEXT->arrow(1)
            Mark.BACK->arrow(-1)
            Mark.CLOSE->{line(10,10,30,30);line(10,30,30,10)}
            Mark.MORE->for(i in listOf(8,20,32))dot(i,20,3f)
            Mark.CHECK->{line(6,21,16,30,w=4.5f);line(16,30,34,10,w=4.5f)}
            Mark.LOCK->{circle(20,15,8f,ink,4f);rect(7,15,26,20,5);dot(20,24,2.8f,Cream);line(20,24,20,28,Cream)}
            Mark.PLAY->path{moveTo(10f,5f);lineTo(35f,20f);lineTo(10f,35f);close()}
            Mark.PAUSE->{rect(8,6,9,28,3);rect(23,6,9,28,3)}
            Mark.RESET,Mark.REPLAY,Mark.UNDO->{
                if(mark==Mark.UNDO){
                    path(ink,3.5f){moveTo(6f,14f);lineTo(24f,14f);quadraticTo(35f,14f,34f,31f)}
                } else {
                    drawArc(ink,-120f,293f,false,Offset(7f,7f),Size(26f,26f),style=Stroke(3.6f,cap=StrokeCap.Round))
                }
                if(mark==Mark.UNDO){line(6,14,14,6);line(6,14,14,22)}
                else{line(13,9,12,2);line(13,9,20,13)}
            }
            Mark.CAMERA->{rect(3,11,34,23,5,ink,3f);circle(20,22,7f);line(15,6,25,6,w=5f)}
            Mark.WRENCH->{line(8,32,25,15,w=8f);drawArc(ink,-10f,283f,false,Offset(17f,4f),Size(19f,19f),style=Stroke(5f))}
            Mark.PIN->{
                path{moveTo(20f,37f);cubicTo(-23f,-7f,63f,-7f,20f,37f)}
                dot(20,15,5f,Cream)
            }
            Mark.NOTE->{
                dot(10,29,6f);dot(28,25,6f);line(15,29,15,9);line(33,25,33,5);line(15,9,33,5,w=6f)
            }
            Mark.SOUND->{
                path{moveTo(4f,14f);lineTo(11f,14f);lineTo(21f,5f);lineTo(21f,35f);lineTo(11f,26f);lineTo(4f,26f);close()}
                drawArc(ink,-45f,90f,false,Offset(14f,9f),Size(22f,22f),style=Stroke(3.4f,cap=StrokeCap.Round))
            }
            Mark.CLOUD->{dot(11,23,9f,foam);dot(20,17,11f,foam);dot(30,23,9f,foam);rect(10,22,20,10,2,foam)}
            Mark.SUN->{dot(20,20,10f,accent);for(i in 0..7)rotate(i*45f,Offset(20f,20f)){line(20,2,20,6,accent)}}
            Mark.PLUS,Mark.MINUS->{line(7,20,33,20);if(mark==Mark.PLUS)line(20,7,20,33)}
            Mark.EYE->{oval(2,9,36,22);dot(20,20,8f,Cream);dot(20,20,4f)}
            Mark.TRAIN->{
                line(4,5,36,5);line(20,5,20,13)
                rect(4,12,32,22,7,blush);rect(8,15,24,10,3,Cream)
                line(20,15,20,25);dot(10,30,1.8f,accent);dot(30,30,1.8f,accent)
            }
            Mark.BOOKMARK->path{moveTo(9f,5f);lineTo(31f,5f);lineTo(31f,36f);lineTo(20f,28f);lineTo(9f,36f);close()}
            Mark.EXPAND,Mark.COLLAPSE->{
                for(k in 0..3)rotate(k*90f,Offset(20f,20f)){
                    if(mark==Mark.EXPAND){line(6,15,6,6);line(6,6,15,6)}
                    else{line(6,15,15,15);line(15,15,15,6)}
                }
            }
            Mark.SEARCH->{circle(17,17,12f);line(26,26,35,35,w=4.5f)}
        }
    }
}
