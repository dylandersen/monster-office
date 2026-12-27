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

import kotlinx.coroutines.delay
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.key.*
import androidx.compose.ui.graphics.Color.Companion.White

/** A visible guide always points to a legal move. Some puzzles have irreversible
 * traps, in which case a rewind is offered explicitly before modifying the save. */
data class Advice(val moves:Int,val cell:Int)
fun Round.advice(p:Puzzle):Advice?{
    var board=p.start
    var answer=p.hint(board)?.let{Advice(0,it)}
    for((index,action) in actions.withIndex()){
        board=p.play(board,action)?:break
        val test=p.hint(board)
        if(test!=null)answer=Advice(index+1,test)
    }
    return answer
}

private fun Puzzle.goal(b:Board):String=when(mode){
    Trade.BAKERY->"${b.tiles.count{it>0 && it.toString().length==n && it.toString().toSet().size==1}} of ${b.tiles.size-2} cakes"
    Trade.GROW->"${b.tiles.count{it==1}} stops left"
    Trade.ROUTE->"${trace(b).cells.size} tubes connected"
    Trade.STARS->"${b.token} of ${guide.size} stars"
    Trade.REEF->"${rows.indices.count{row(b,it)==rows[it]}+columns.indices.count{column(b,it)==columns[it]}} of ${2*n} lines"
    Trade.CHARGE->"${b.tiles.count{it==1}} of ${n*n} lit"
    Trade.FREIGHT->"${marks.count{b.tiles[it]==2}} of ${marks.size} on docks"
    Trade.BEAM->if(marks.isEmpty())"Reach the gold arrow" else "${trace(b).cells.toSet().count{it in marks}} of ${marks.size} lenses"
}

private fun Puzzle.cue(b:Board,i:Int):String=when(mode){
    Trade.BAKERY->if(b.token<0)"Choose a tray with cake first." else "Pick an empty tray or a matching layer."
    Trade.GROW->if(i==target)"Save the hive for last." else "Pick a flower next to the bee."
    Trade.FREIGHT->if(i !in Compass.neighbors(b.token,n))"Tap one step away from the cart." else "That box needs room to move."
    else->"Try a different tile."
}

private fun Trade.detail()=when(this){
    Trade.BAKERY->"Each tap lifts the top layer. Tap it again to put it back. The dots in the icing identify each flavor."
    Trade.ROUTE->"Each tap makes a quarter turn clockwise. Mint shows how far the letter can go. Tubes with the small padlock stay put."
    Trade.CHARGE->"Corners change three lights. An edge changes four. Pressing the same switch twice cancels the change."
    Trade.GROW->"Step up, down, left or right. You can’t cross the trail. Try tracing the path backward from the hive."
    Trade.STARS->"Replay the pattern as often as you like. Number mode keeps it on the screen. There is no time limit."
    Trade.FREIGHT->"The cart can push but can’t pull. Get behind a parcel to move it. Don’t park a parcel in a corner unless there’s a dock there."
    Trade.REEF->"For example, 2 1 means a pair of fish, some water, then a single fish. Numbers turn green when their line matches. Locked fish are clues."
    Trade.BEAM->"Light travels in a straight line until it meets a mirror. Mirrors reflect both ways. Tap once to flip the angle."
}

@Composable
fun Shift(d:Desk,fold:Fold){
    val run=d.book.round?:return
    val job=run.job
    val mode=job.trade
    val p=remember(run.id){job.puzzle()}
    val b=remember(run.actions,p){run.replay(p)!!}
    val won=remember(p,b){p.won(b)}
    val allowance=d.book.allowance(run)
    var help by remember{mutableStateOf(false)}
    var confirmReset by remember{mutableStateOf(false)}
    var rewind by remember{mutableStateOf<Advice?>(null)}
    var hint by remember{mutableIntStateOf(-1)}
    var flash by remember{mutableIntStateOf(-1)}
    var replay by remember{mutableIntStateOf(0)}
    var listening by remember{mutableStateOf(mode==Trade.STARS && !d.reduced)}
    var numbers by remember{mutableStateOf(d.reduced)}
    var cross by remember{mutableStateOf(false)}
    var feedback by remember{mutableStateOf("")}
    var strikes by remember{mutableIntStateOf(0)}
    val haptic=LocalHapticFeedback.current
    val name=d.name(job.letter.sender)
    val locked=won || listening
    val quiet=d.reduced
    LaunchedEffect(won){
        if(won){
            d.fx("stamp")
            if(!quiet)delay(710)
            d.deliver(run)
        }
    }
    LaunchedEffect(replay,numbers,d.active,help){
        if(mode!=Trade.STARS || won)return@LaunchedEffect
        if(!numbers && (b.token==0 || replay>0)){
            listening=true
            if(!d.active || help)return@LaunchedEffect
            delay(620)
            for(i in p.guide){
                flash=i
                d.fx("note$i")
                delay(500);flash=-1;delay(210)
            }
        }
        flash=-1
        listening=false
    }
    LaunchedEffect(strikes){
        if(strikes>0){delay(2100);feedback=""}
    }
    fun message(text:String){feedback=text;strikes++}
    fun suggest(a:Advice){
        hint=a.cell
        if(mode==Trade.REEF)cross=false
        rewind=null
        d.fx("hint")
    }
    fun play(i:Int){
        if(locked || run!=d.book.round)return
        val action=if(mode==Trade.REEF && cross)b.tiles.size+i else i
        val step=p.play(b,action)
        if(step==null){
            message(p.cue(b,i));d.fx("blocked");return
        }
        if(mode==Trade.STARS && step.slips>b.slips){
            message("Almost! Start with the first star again.")
            d.fx("blocked")
        }else{
            feedback=""
            d.fx(when(mode){
                Trade.STARS->"note$i"
                Trade.BAKERY->if(step.token<0)"drop" else "lift_cake"
                Trade.ROUTE->"pipe"
                Trade.GROW->"flower"
                Trade.FREIGHT->if(b.tiles[i]==2)"parcel" else "wheel"
                Trade.REEF->if(cross)"tick" else "bubble"
                Trade.CHARGE->"switch"
                Trade.BEAM->"mirror"
            })
        }
        if(!quiet && d.prefs.getBoolean("haptics",true))haptic.performHapticFeedback(HapticFeedbackType.SegmentTick)
        d.update(run.copy(actions=run.actions+action))
        hint=-1
    }
    fun undo(){
        if(locked || run.actions.isEmpty())return
        hint=-1;feedback="";d.fx("back")
        var count=run.actions.size-1
        if(mode==Trade.BAKERY && b.token<0){
            while(count>0 && run.copy(actions=run.actions.take(count)).replay(p)?.token!=-1)count--
        }
        d.update(run.copy(actions=run.actions.take(count)))
    }
    fun guide(){
        if(locked || hint!=-1)return
        val next=p.hint(b)
        val advice=if(next!=null)Advice(run.actions.size,next) else run.advice(p)?:return
        if(advice.moves<run.actions.size)rewind=advice
        else{
            d.update(run.copy(hints=run.hints+1))
            suggest(advice)
        }
    }

    if(help)AlertDialog(onDismissRequest={help=false},title={Text(mode.task)},text={
        Column(Modifier.verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(11.dp)){
            Text(mode.instruction)
            Text(mode.detail())
            Text("For three stars, finish in ${p.par+allowance} moves or fewer without hints or a missed note. Your crew added $allowance moves. Use Undo and Replay freely.")
            Text("Your place is saved after every move. A hint points to one possible solution. You can finish in your own way.")
        }
    },confirmButton={TextButton(onClick={help=false}){Text("Got it")}})
    if(confirmReset || rewind!=null){
        val a=rewind
        val dismiss={confirmReset=false;rewind=null}
        AlertDialog(onDismissRequest=dismiss,
            title={Text(if(a==null)"Start over?" else "Rewind for a hint?")},
            text={Text(if(a==null)"Reset this board and your move count. Your delivery and crew will stay the same."
            else "The guide follows another route. Rewind ${run.actions.size-a.moves} taps and show a move? This counts as one hint.")},
            dismissButton={TextButton(onClick=dismiss){Text("Cancel")}},
            confirmButton={TextButton(onClick={
                dismiss()
                if(a==null){
                    hint=-1;feedback=""
                    d.update(run.copy(actions=emptyList(),resets=run.resets+1));replay++
                }else{
                    d.update(run.copy(actions=run.actions.take(a.moves),hints=run.hints+1))
                    hint=a.cell;cross=false
                }
                d.fx("back")
            }){Text(if(a==null)"Restart" else "Rewind")}})
    }
    @Composable fun header(){
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(9.dp),verticalAlignment=Alignment.CenterVertically){
            Tool(Mark.BACK,"Save and leave",bg=Sheet,enabled=!won){d.home()}
            Column(Modifier.weight(1f)){
                Marker(mode.title,mode.ink)
                Text(mode.task,style=Head,color=Ink,modifier=Modifier.semantics{heading()})
            }
            Tool(Mark.HINT,"How to play",bg=Sheet){help=true}
        }
    }
    @Composable fun prompt(){
        Paper(fill=Sheet,pad=13.dp){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(11.dp)){
                Face(job.letter.sender,55.dp,mode.paper,description=name)
                Text(when{
                    won->"Special delivery! That’s it."
                    feedback.isNotEmpty()->feedback
                    hint!=-1->"Try the highlighted tile. You can still earn up to ${if(run.hints<=2)2 else 1} stars."
                    mode==Trade.STARS && numbers->"Play these numbers in order\n"+p.guide.joinToString("  "){(it+1).toString()}
                    mode==Trade.STARS && listening->"Watch the stars. I’ll wait for you to echo them."
                    mode==Trade.STARS->"Your turn! Tap the stars in the same order."
                    else->mode.instruction
                },style=Caption,color=Ink,modifier=Modifier.weight(1f).semantics{liveRegion=LiveRegionMode.Polite})
            }
        }
    }
    @Composable fun helpers(h:Dp){
        val mood=when{won->"win";feedback.isNotEmpty()->"oops";else->"work"}
        Miniatures(d,Exhibit(run.crew,mode,run.actions.size,mood),
            Modifier.fillMaxWidth().height(h))
    }
    @Composable fun stats(){
        Row(Modifier.fillMaxWidth().padding(horizontal=6.dp),verticalAlignment=Alignment.CenterVertically,
            horizontalArrangement=Arrangement.spacedBy(8.dp)){
            Text(when{won->"Delivered";listening->"Listen…";else->p.goal(b)},style=Tag,color=mode.ink,modifier=Modifier.weight(1f))
            Stamp(Mark.STAR,17.dp,painted=true)
            Text("${b.moves} / ${p.par+allowance} moves",style=Tag,color=Ink)
        }
    }
    @Composable fun actions(){
        Column(verticalArrangement=Arrangement.spacedBy(7.dp)){
            if(mode==Trade.REEF)Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                Chip("Fish",!cross,Mark.FISH){cross=false}
                Chip("Cross",cross,Mark.CLOSE){cross=true}
            }
            if(mode==Trade.STARS)Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                FoldButton("Replay",Modifier.weight(1f),Mark.REPLAY,Moss,small=true,enabled=!listening){numbers=false;replay++}
                FoldButton(if(numbers)"Use flashes" else "Show numbers",Modifier.weight(1.35f),background=Sheet,small=true){numbers=!numbers}
            }
            Row(horizontalArrangement=Arrangement.spacedBy(7.dp)){
                FoldButton("Undo",Modifier.weight(1f),Mark.UNDO,Sheet,enabled=!locked && run.actions.isNotEmpty(),small=true){undo()}
                FoldButton("Restart",Modifier.weight(1.14f),Mark.RESET,Sheet,enabled=!locked && run.actions.isNotEmpty(),small=true){confirmReset=true}
                FoldButton("Hint",Modifier.weight(1f),Mark.HINT,Honey,enabled=!locked && hint<0,small=true){guide()}
            }
        }
    }
    @Composable fun table(){
        BoxWithConstraints(Modifier.fillMaxSize(),contentAlignment=Alignment.Center){
            val m=if(mode==Trade.BAKERY)ceil(sqrt(b.tiles.size.toFloat())).toInt() else p.n
            val e=if(mode==Trade.BAKERY)(m+.23f)/((b.tiles.size+m-1)/m+.23f) else 1f
            val width=minOf(maxWidth,maxHeight*e,610.dp)
            Bench(p,b,flash,hint,locked,Modifier.width(width)){play(it)}
        }
    }
    BoxWithConstraints(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Cream,mode.paper)))
        .onPreviewKeyEvent{event->
            if(event.type!=KeyEventType.KeyDown)false else when(event.key){
                Key.Z->{undo();true};Key.H->{guide();true};else->false
            }
        }){
        if(fold.wide || fold.table){
            Split(fold,{
                Box(Modifier.fillMaxSize().padding(12.dp)){table()}
            },{
                Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(15.dp),verticalArrangement=Arrangement.spacedBy(15.dp)){
                    header();prompt();stats();actions()
                    helpers(if(fold.table)120.dp else 172.dp)
                    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center){
                        Text(run.crew.joinToString(" & "){d.name(it)},style=Label,color=mode.ink)
                        Text("   ·   +$allowance "+if(allowance==1)"move" else "moves",style=Tag,color=Muted)
                    }
                    Text(mode.detail(),style=Caption,color=mode.ink)
                }
            })
        }else{
            val small=maxHeight<670.dp
            val helperHeight=maxHeight-maxWidth-315.dp
            val compact=maxHeight<580.dp || LocalDensity.current.fontScale>1.26f
            Column(Modifier.fillMaxSize().then(if(compact)Modifier.verticalScroll(rememberScrollState()) else Modifier)
                .padding(horizontal=if(small)11.dp else 16.dp,vertical=if(small)6.dp else 13.dp),
                verticalArrangement=Arrangement.spacedBy(if(small)7.dp else 12.dp)){
                header();prompt()
                if(!compact && !small && helperHeight>29.dp){
                    helpers(helperHeight.coerceIn(68.dp,136.dp))
                }
                stats()
                Box(if(compact)Modifier.fillMaxWidth().aspectRatio(1f) else Modifier.weight(1f)){table()}
                actions()
            }
        }
    }
}
