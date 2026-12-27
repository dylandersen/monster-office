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

import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.foundation.interaction.MutableInteractionSource

private val Brass=Color(0xfff5ae4c)
private val BrassDark=Color(0xff9c582e)
private val Lacquer=Color(0xff254f49)
private val Chalk=Color(0xfff4f2da)
private val Night=Color(0xff352e60)
private val Shell=Color(0xffffcd9a)
private val Marsh=Color(0xff85ae62)
private val Deep=Color(0xff134e63)
private val Mineral=Color(0xff695781)
private val flavors=listOf("cream","strawberry","lemon","mint","violet","blueberry","caramel","pistachio")
private val frosting=listOf(Cream,Color(0xfff68a9c),Color(0xffffce49),Color(0xff55c8b4),Color(0xffb492f1),
    Color(0xff8abbe9),Color(0xffbc7045),Color(0xff99c855))
private val tones=listOf("Do","Re","Mi","Fa","Sol","La","Ti","High do","High re")

private fun DrawScope.plate(color:Color,x:Float,y:Float,w:Float,h:Float,r:Float=13f){
    drawRoundRect(color,Offset(x,y),Size(w,h),CornerRadius(r))
}
private fun DrawScope.rim(color:Color,x:Float,y:Float,w:Float,h:Float,r:Float,line:Float){
    drawRoundRect(color,Offset(x,y),Size(w,h),CornerRadius(r),style=Stroke(line))
}
private fun DrawScope.spot(c:Color,r:Float,x:Float=50f,y:Float=50f)=drawCircle(c,r,Offset(x,y))
private fun DrawScope.bar(c:Color,u:Float,v:Float,x:Float,y:Float,w:Float){
    drawLine(c,Offset(u,v),Offset(x,y),w,StrokeCap.Round)
}
private fun DrawScope.disc(c:Color,r:Float,shadow:Float,x:Float=50f,y:Float=50f){
    spot(lerp(c,Ink,.48f),r,x,y+shadow)
    spot(c,r,x,y)
    drawArc(White.copy(.5f),199f,61f,false,Offset(x-r*.84f,y-r*.84f),Size(r*1.68f,r*1.68f),style=Stroke(r*.085f,cap=StrokeCap.Round))
}
private val White=Color.White
private fun DrawScope.mark(m:Mark,x:Float=50f,y:Float=50f,size:Float=50f,c:Color=Ink,paint:Boolean=true){
    translate(x-size*.5f,y-size*.5f){drawMark(m,c,paint,size/40f)}
}
private fun corner(d:Int)=when(d){1->Offset(50f,0f);2->Offset(100f,50f);4->Offset(50f,100f);else->Offset(0f,50f)}
private fun DrawScope.pipe(tile:Int,fed:Boolean,fixed:Boolean,flow:Float) {
    val a=tile and -tile
    val b=tile xor a
    val start=corner(a);val finish=corner(b)
    val track=Path().apply{
        moveTo(start.x,start.y)
        if(start.x==finish.x || start.y==finish.y)lineTo(finish.x,finish.y)
        else{
            lineTo(50f+(start.x-50f)*.63f,50f+(start.y-50f)*.63f)
            quadraticTo(50f,50f,50f+(finish.x-50f)*.63f,50f+(finish.y-50f)*.63f)
            lineTo(finish.x,finish.y)
        }
    }
    translate(0f,4f){drawPath(track,Color(0xff233c35),style=Stroke(34f))}
    drawPath(track,BrassDark,style=Stroke(34f))
    drawPath(track,Brass,style=Stroke(28f))
    drawPath(track,if(fed)Moss else Color(0xffc0773c),style=Stroke(18f))
    if(fed){
        drawPath(track,Sea,style=Stroke(12f))
        drawPath(track,Color(0xffdbffbd),style=Stroke(4f,cap=StrokeCap.Round,
            pathEffect=PathEffect.dashPathEffect(floatArrayOf(9f,20f),flow*29f)))
    }else{
        translate(0f,-6f){drawPath(track,Color(0xffffd574),style=Stroke(4f))}
    }
    for(d in listOf(a,b))rotate((Integer.numberOfTrailingZeros(d)*90).toFloat(),Offset(50f,50f)){
        plate(BrassDark,29f,1.5f,42f,12f,3f)
        plate(Brass,30f,1f,40f,10f,3f);plate(Cream,34f,2f,6f,7f,2f)
    }
    if(fixed){
        spot(Ink,12f,17f,16f)
        mark(Mark.LOCK,17f,16f,19f,Honey,false)
    }else{
        for(x in listOf(13f,87f))for(y in listOf(13f,87f))spot(Color.White.copy(.24f),2.6f,x,y)
    }
}

private fun DrawScope.cake(v:Int,selected:Boolean){
    drawOval(Ink.copy(.23f),Offset(5f,72f),Size(90f,21f))
    plate(if(selected)Brass else Sea,5f,74f,90f,15f,9f)
    plate(Cream,5f,70f,90f,14f,9f)
    if(v==0){
        drawOval(Color(0xffd0cfba),Offset(18f,73f),Size(64f,7f))
        mark(Mark.PLUS,50f,52f,27f,Ink.copy(.35f),false)
    }else{
        val layers=v.toString()
        layers.forEachIndexed{i,digit->
            val flavor=digit.digitToInt()
            val c=frosting[flavor]
            val y=61f-16f*i-if(selected && i==layers.lastIndex)9f else 0f
            plate(lerp(c,Toffee,.35f),15f,y+1f,70f,18f,7f)
            plate(c,15f,y-1f,70f,16f,6f)
            plate(Cream,16f,y-1f,68f,4f,2f)
            plate(Cream,25f,y,7f,7f,3f)
            val icing=lerp(c,Ink,.46f)
            // The motif differentiates a flavor even in grayscale.
            for(j in 0 until flavor){
                spot(icing,2.15f,51f+(j-(flavor-1)*.5f)*5.65f,y+8.8f)
            }
        }
        if(selected)drawStar(87f,19f,10f,Honey,points=4)
    }
}

private fun DrawScope.lamp(on:Boolean){
    val glow=if(on)Honey else Color(0xff466769)
    if(on)spot(Brass.copy(.31f),44f)
    disc(if(on)Toffee else Ink,34f,4f)
    disc(glow,29f,2f)
    if(on){
        spot(Color(0xffffec9f),17f)
        spot(White,9f)
        repeat(8){i->rotate(i*45f,Offset(50f,50f)){bar(Chalk,50f,7f,50f,11f,3f)}}
    }else{
        drawCircle(Color(0xffb1c5be),11f,Offset(50f,50f),style=Stroke(3.6f))
    }
}

private fun DrawScope.garden(v:Int,bee:Boolean,target:Boolean,possible:Boolean,turn:Int){
    if(target){
        for(i in 0..3){
            val rad=19f+min(i,2)*5f
            plate(Toffee,50f-rad,21f+i*12f,rad*2f,16f,7f)
            plate(Honey,50f-rad,19f+i*12f,rad*2f,14f,7f)
        }
        plate(Ink,41f,51f,18f,20f,11f)
    }else if(bee){
        rotate((turn%2*2-1)*9f,Offset(50f,50f)){
            spot(White,13f,36f,28f);spot(White,13f,64f,28f)
            drawOval(Ink,Offset(14f,32f),Size(72f,51f))
            drawOval(Honey,Offset(16f,31f),Size(68f,48f))
            plate(Ink,29f,36f,8f,38f,5f);plate(Ink,44f,32f,8f,46f,5f)
            spot(Ink,4.1f,67f,51f);spot(Rose,4.5f,62f,62f)
            bar(Ink,64f,37f,71f,27f,3f);spot(Ink,4f,72f,26f)
        }
    }else if(v==1){
        val c=listOf(White,Rose,Color(0xffff9f98),Color(0xffc4c3fe))[turn%4]
        if(possible)drawCircle(White.copy(.86f),41f,Offset(50f,50f),style=Stroke(3f,
            pathEffect=PathEffect.dashPathEffect(floatArrayOf(5f,5f))))
        rotate(turn*45f,Offset(50f,50f)){
            repeat(5){i->rotate(72f*i,Offset(50f,50f)){
                spot(Ink.copy(.14f),15f,50f,34f);spot(c,15f,50f,31f)
            }}
        }
        disc(Honey,13f,2f)
    }else if(v==2){
        disc(Chalk,12f,2f)
    }else{
        for(i in 0..2)rotate((i-1)*53f,Offset(50f,62f)){
            drawOval(Color(0xff578052),Offset(44f,34f),Size(13f,32f))
        }
    }
}

private fun DrawScope.starKey(i:Int,lit:Boolean,done:Boolean){
    val c=frosting[(i+3)%frosting.size]
    if(lit){
        spot(Honey.copy(.24f),46f);spot(Honey.copy(.49f),39f)
    }
    val r=if(lit)34f else 27f
    drawStar(50f,53f,r,lerp(c,Night,.41f))
    drawStar(50f,49f,r,if(lit)Color(0xffffefa7) else c)
    if(lit){
        drawStar(84f,17f,8f,Chalk,points=4)
        drawStar(14f,71f,5f,Chalk,points=4)
    }
    if(done && !lit)spot(Lime,4f,50f,89f)
}

private fun DrawScope.dock(v:Int,cart:Boolean,target:Boolean,reachable:Boolean){
    if(v==-1){
        plate(Color(0xff555f64),9f,10f,82f,82f,13f);plate(Color(0xff7a8982),9f,6f,82f,78f,12f)
        plate(Color(0xff89978c),13f,7f,74f,16f,9f)
        for(x in listOf(24f,76f))for(y in listOf(20f,70f))disc(Color(0xff475e5a),5f,2f,x,y)
        return
    }
    if(target){
        plate(Honey,4f,4f,92f,92f,17f)
        rim(Toffee,8f,8f,84f,84f,13f,3f)
        drawStar(50f,50f,26f,Toffee)
    }
    if(v==2){
        mark(Mark.BOX,50f,49f,85f)
        if(target){disc(Moss,17f,3f,74f,73f);mark(Mark.CHECK,74f,74f,22f,White,false)}
    }
    if(cart){
        for(x in listOf(27f,73f))disc(Ink,10f,1f,x,77f)
        plate(Moss,13f,42f,74f,32f,9f);plate(Sea,13f,36f,74f,30f,9f)
        plate(Ink,26f,14f,48f,36f,12f);plate(Cream,31f,18f,38f,26f,8f)
        spot(Ink,4f,42f,30f);spot(Ink,4f,58f,30f)
        spot(Chalk,5f,24f,57f);spot(Chalk,5f,76f,57f)
        plate(Coral,39f,8f,22f,8f,4f)
    }else if(reachable)rim(Ink.copy(.5f),5f,5f,90f,90f,15f,3f)
}

private fun DrawScope.water(v:Int,fixed:Boolean,i:Int){
    if(v==1){
        if(i%2==0)scale(-1f,1f,Offset(50f,50f)){mark(Mark.FISH,50f,50f,76f)}
        else mark(Mark.FISH,50f,50f,76f)
        if(fixed)mark(Mark.LOCK,83f,17f,25f,White,false)
    }else if(v==2)mark(Mark.CLOSE,50f,50f,65f,Color(0xffa6d5db),false)
    else{
        drawCircle(White.copy(.28f),6f,Offset(35f,58f),style=Stroke(2.5f))
        drawCircle(White.copy(.28f),4f,Offset(56f,37f),style=Stroke(2.5f))
    }
}


private fun DrawScope.optics(v:Int,lens:Boolean,light:List<Int>,flow:Float){
    when{
        v<0->{
            disc(Color(0xff405468),31f,5f)
            disc(Color(0xff50677a),15f,4f,27f,68f)
            spot(Color(0xff324c5d),5f,54f,38f)
        }
        v>0->{
            disc(Color(0xff615e8e),38f,4f)
            drawCircle(Color(0xffbaadf6),34f,Offset(50f,50f),style=Stroke(2.7f))
        }
        !lens->for(i in 0..2)spot(White.copy(.26f),2.5f,25f*i+25f,50f)
    }
    for(dir in light){
        val end=corner(dir)
        drawLine(Honey.copy(.26f),Offset(50f,50f),end,22f)
        drawLine(Honey,Offset(50f,50f),end,10f)
        drawLine(Color(0xfffffcd6),Offset(50f,50f),end,4f)
    }
    if(lens){
        if(light.isNotEmpty())spot(Honey.copy(.25f),37f)
        disc(Brass,26f,3f)
        spot(if(light.isEmpty())BrassDark else Chalk,17f)
        drawStar(50f,50f,14f,Honey,points=4)
    }
    if(v>0)rotate(if(v==1)45f else -45f,Offset(50f,50f)){
        plate(Ink,39f,9f,22f,82f,6f)
        plate(Color(0xffb8edea),41f,11f,18f,76f,5f)
        bar(White,46f,18f,46f,78f,4f)
        for(y in listOf(10f,89f))disc(Honey,6f,1f,50f,y)
        if(light.isNotEmpty())drawStar(50f,50f,12f+flow*4f,White,points=4)
    }
}

private fun Puzzle.exits(trace:BeamTrace):Map<Int,List<Int>>{
    val light=mutableMapOf<Int,MutableList<Int>>()
    trace.cells.forEachIndexed{i,pos->
        val incoming=if(i==0)Compass.W else Compass.dir(pos,trace.cells[i-1],n)
        val outgoing=if(i==trace.cells.lastIndex)trace.endDirection else Compass.dir(pos,trace.cells[i+1],n)
        light.getOrPut(pos){mutableListOf()}.apply{add(incoming);add(outgoing)}
    }
    return light
}

private fun Puzzle.description(b:Board,i:Int,flash:Int):String {
    val v=b.tiles[i]
    val noun=when(mode){
        Trade.ROUTE->Compass.dirs.filter{v and it!=0}.joinToString(" to "){listOf("up","right","down","left")[Compass.dirs.indexOf(it)]}+
            if(i in marks)", fixed pipe" else ", turn pipe"
        Trade.BAKERY->if(v==0)"Empty tray" else v.toString().reversed().map{flavors[it.digitToInt()]}.joinToString(", ",prefix="Top to bottom, ")+
            if(i==b.token)", selected" else ""
        Trade.GROW->when{b.token==i->"Bee";i==target->"Hive";v==0->"Grass";v==1->"Flower";else->"Visited"}
        Trade.STARS->tones[i]+if(flash==i)", lit" else ""
        Trade.BEAM->when{v<0->"Rock";v==1->"Rising mirror";v==2->"Falling mirror";i in marks->"Lens";else->"Air"}
        Trade.REEF->(if(v==1)"Fish" else if(v==2)"Cross" else "Water")+
            ", row needs "+rows[i/n].joinToString(", ")+", column needs "+columns[i%n].joinToString(", ")
        Trade.CHARGE->if(v>0)"On" else "Off"
        Trade.FREIGHT->(when{b.token==i->"Cart";v==2->"Parcel";v<0->"Barrier";else->"Empty"})+if(i in marks)", dock" else ""
    }
    return (if(mode==Trade.BAKERY)"Tray ${i+1}" else "Row ${i/n+1}, column ${i%n+1}")+", "+noun
}

private fun Puzzle.usable(b:Board,i:Int)=when(mode){
    Trade.BEAM->b.tiles[i]>0
    Trade.ROUTE,Trade.REEF->i !in marks
    Trade.GROW->b.tiles[i]==1
    Trade.FREIGHT->b.tiles[i]>=0 && b.token!=i
    else->true
}

@Composable
private fun Clue(value:String,done:Boolean,mod:Modifier){
    Box(mod,contentAlignment=Alignment.Center){
        Text(value,style=Tag,color=if(done)Lime else White,textAlign=TextAlign.Center)
    }
}

/** Logical coordinates keep the board square through a resize, including a fold.
 * Touch cells are separate accessible buttons over the painted board. */
@Composable
fun Bench(p:Puzzle,b:Board,flash:Int,hint:Int,locked:Boolean,modifier:Modifier=Modifier,input:(Int)->Unit){
    val mode=p.mode
    val count=b.tiles.size
    val n=if(mode==Trade.BAKERY)ceil(sqrt(count.toFloat())).toInt() else p.n
    val rows=(count+n-1)/n
    val edge=when(mode){Trade.ROUTE,Trade.BEAM->.27f;else->.115f}
    val top=if(mode==Trade.REEF).99f else edge
    val ratio=(n+top+edge)/(rows+top+edge)
    val dark=when(mode){
        Trade.GROW->Color(0xff38634e);Trade.BAKERY->Color(0xffa66045);Trade.STARS,Trade.BEAM->Night
        Trade.REEF->Color(0xff103d57);Trade.FREIGHT->Color(0xff925938);else->Ink
    }
    val cell=when(mode){
        Trade.ROUTE->Color(0xff477369);Trade.BAKERY->Color(0xffffd496);Trade.CHARGE->Color(0xff2e5956)
        Trade.GROW->Marsh;Trade.STARS->Color(0xff524887);Trade.FREIGHT->Color(0xffecb77e)
        Trade.REEF->Color(0xff256981);Trade.BEAM->Color(0xff514c7c)
    }
    val trace=remember(p,b){
        if(mode==Trade.BEAM || mode==Trade.ROUTE)p.trace(b) else BeamTrace(emptyList(),0,false)
    }
    val light=remember(p,trace){if(mode==Trade.BEAM)p.exits(trace) else emptyMap()}
    val neighbors=remember(b.token,n){Compass.neighbors(b.token,n)}
    val quiet=LocalQuiet.current
    val moving=(!quiet && (mode==Trade.ROUTE || mode==Trade.BEAM))
    val flow=if(moving)rememberInfiniteTransition().animateFloat(0f,1f,
        infiniteRepeatable(tween(1360,easing=LinearEasing))) else remember{mutableFloatStateOf(.5f)}
    var focused by remember{mutableIntStateOf(-1)}
    BoxWithConstraints(modifier.aspectRatio(ratio).background(dark,RoundedCornerShape(24.dp))
        .border(2.dp,lerp(dark,White,.2f),RoundedCornerShape(24.dp))){
        val step=maxWidth/(n+edge+top)
        val inset=step*top
        val header=if(mode==Trade.REEF)step*(top-edge) else 0.dp
        Canvas(Modifier.matchParentSize()){
            val span=step.toPx()
            translate(inset.toPx(),inset.toPx()){
                scale(span/100f,span/100f,Offset.Zero){
                    for(i in b.tiles.indices){
                        val x=(i%n)*100f;val y=(i/n)*100f
                        translate(x,y){
                            val fed=i in trace.cells
                            val c=when{
                                mode==Trade.GROW && b.tiles[i]==2->Color(0xff9fca72)
                                mode==Trade.REEF && b.tiles[i]==1->Color(0xff238ca3)
                                mode==Trade.STARS && flash==i->Color(0xff8269be)
                                mode==Trade.ROUTE && fed->Color(0xff327b69)
                                mode==Trade.CHARGE && b.tiles[i]==1->Color(0xff91623a)
                                else->if((i/n+i%n)%2==1)lerp(cell,White,.046f) else cell
                            }
                            plate(lerp(c,dark,.62f),1.6f,3f,96.8f,96f,14f)
                            plate(c,1.6f,1.5f,96.8f,93f,14f)
                            rim(White.copy(.13f),3.3f,3.2f,93.4f,89.5f,12f,1.8f)
                        }
                    }
                    if(mode==Trade.GROW)for(j in 1 until b.trail.size){
                        val a=b.trail[j-1];val z=b.trail[j]
                        bar(Chalk,(a%n)*100f+50f,(a/n)*100f+50f,(z%n)*100f+50f,(z/n)*100f+50f,8f)
                    }
                }
            }
        }
        if(mode==Trade.REEF)repeat(n){i->
            Clue(p.rows[i].joinToString(" "),p.row(b,i)==p.rows[i],Modifier.offset(step*edge,inset+step*i).width(header).height(step))
            Clue(p.columns[i].joinToString("\n"),p.column(b,i)==p.columns[i],Modifier.offset(inset+step*i,step*edge).width(step).height(header))
        }
        b.tiles.forEachIndexed{i,v->
            val previous=remember{intArrayOf(v)}
            val turn=remember{Animatable(0f)}
            val bump=remember{Animatable(1f)}
            val selected=mode==Trade.BAKERY && b.token==i
            val fed=i in trace.cells
            val lit=mode==Trade.STARS && flash==i
            LaunchedEffect(v,selected,lit,quiet){
                val old=previous[0]
                previous[0]=v
                if(!quiet && (old!=v || selected || lit)){
                    if(mode==Trade.ROUTE || mode==Trade.BEAM){
                        turn.snapTo(if(mode==Trade.BEAM || Compass.right(old)==v)-90f else 90f)
                        turn.animateTo(0f,spring(.76f,690f))
                    }else{
                        bump.snapTo(if(lit)1.12f else .88f)
                        bump.animateTo(1f,spring(.55f,690f))
                    }
                }else{bump.snapTo(1f);turn.snapTo(0f)}
            }
            val outline=when(i){hint->Honey;focused->White;else->if(selected)Moss else null}
            val feedback=remember{MutableInteractionSource()}
            Box(Modifier.offset(inset+step*(i%n),inset+step*(i/n)).size(step)
                .semantics{contentDescription=p.description(b,i,flash)+(if(i==hint)", hint" else "")}
                .onFocusChanged{if(it.isFocused)focused=i else if(focused==i)focused=-1}
                .clickable(enabled=!locked && p.usable(b,i),role=Role.Button,interactionSource=feedback,indication=ripple(color=Cream)){input(i)},
                contentAlignment=Alignment.Center){
                Canvas(Modifier.fillMaxSize()){
                    val s=step.toPx()/100f
                    scale(s,s,Offset.Zero){
                        scale(bump.value,bump.value,Offset(50f,50f)){
                            rotate(turn.value,Offset(50f,50f)){
                                when(mode){
                                    Trade.ROUTE->pipe(v,fed,i in p.marks,flow.value)
                                    Trade.BAKERY->cake(v,selected)
                                    Trade.GROW->garden(v,i==b.token,i==p.target,i in neighbors,i)
                                    Trade.CHARGE->lamp(v==1)
                                    Trade.STARS->starKey(i,lit,i in b.trail)
                                    Trade.FREIGHT->dock(v,i==b.token,i in p.marks,i in neighbors)
                                    Trade.BEAM->optics(v,i in p.marks,light[i].orEmpty(),flow.value)
                                    Trade.REEF->water(v,i in p.marks,i)
                                }
                            }
                        }
                        if(outline!=null)rim(outline,4.5f,4.5f,91f,91f,13f,7f)
                    }
                }
                if(mode==Trade.STARS)Text("${i+1}",style=Label,color=Ink,modifier=Modifier.clearAndSetSemantics{})
            }
        }
        if(mode==Trade.ROUTE || mode==Trade.BEAM)Canvas(Modifier.matchParentSize()){
            val s=step.toPx()/100f
            translate(inset.toPx(),inset.toPx()){
                scale(s,s,Offset.Zero){
                    for(side in 0..1){
                        val x=if(side==0)-8f else n*100f+8f
                        val y=if(side==0)50f else (p.target/n)*100f+50f
                        val tint=if(side==0 || trace.connected)Lime else Honey
                        disc(tint,18f,3f,x,y)
                        mark(if(trace.connected && side==1)Mark.CHECK else Mark.NEXT,x,y,28f,Ink,false)
                    }
                }
            }
        }
    }
}
