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

import androidx.activity.compose.BackHandler
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.layout.onSizeChanged
import androidx.window.layout.FoldingFeature
import android.opengl.GLSurfaceView
import kotlinx.coroutines.delay
import java.time.LocalDate

@Composable private fun Masthead(d:Desk,compact:Boolean){
    val b=d.book
    Row(Modifier.fillMaxWidth().padding(start=13.dp,end=8.dp,top=6.dp,bottom=6.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)){
        Row(Modifier.weight(1f).heightIn(min=48.dp).clip(RoundedCornerShape(16.dp))
            .clickable(role=Role.Button){d.go(Page.ALBUM)},verticalAlignment=Alignment.CenterVertically,
            horizontalArrangement=Arrangement.spacedBy(8.dp)){
            Box(Modifier.size(39.dp).background(Honey,RoundedCornerShape(14.dp))
                .border(2.dp,Color(0xffe5a147),RoundedCornerShape(14.dp)),contentAlignment=Alignment.Center){
                Text(b.rank.toString(),style=Subhead,color=Ink,modifier=Modifier.clearAndSetSemantics{contentDescription="Rank ${b.rank}"})
            }
            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)){
                Text(if(compact)b.title else "Monster Office",style=if(compact)Label else Subhead,
                    color=Ink,maxLines=1,overflow=TextOverflow.Ellipsis)
                val a=Book.threshold(b.rank)
                Box(Modifier.widthIn(max=145.dp)){
                    Bar(if(b.maxRank)1 else b.xp-a,if(b.maxRank)1 else Book.threshold(b.rank+1)-a,fill=Sea,height=6.dp)
                }
            }
        }
        Wallet(d)
        Tool(Mark.GEAR,"Settings",bg=Sand){d.go(Page.SETTINGS)}
    }
}

@Composable private fun Dock(d:Desk){
    val claims=d.book.unclaimed().size
    Row(Modifier.fillMaxWidth().background(Cream).padding(horizontal=8.dp,vertical=4.dp),
        horizontalArrangement=Arrangement.spacedBy(4.dp)){
        @Composable fun tile(label:String,mark:Mark,active:Boolean=false,notify:Boolean=false,go:()->Unit){
            val width by animateDpAsState(if(active)58.dp else 41.dp,
                if(d.reduced)snap() else MaterialTheme.motionScheme.fastSpatialSpec())
            val radius by animateDpAsState(if(active)21.dp else 12.dp,
                if(d.reduced)snap() else MaterialTheme.motionScheme.fastSpatialSpec())
            Column(Modifier.weight(1f).clip(RoundedCornerShape(22.dp)).semantics{selected=active}
                .clickable(role=Role.Tab,onClick=go).padding(vertical=5.dp),
                horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(3.dp)){
                Box(Modifier.width(width).height(37.dp).background(if(active)Lime else Color.Transparent,RoundedCornerShape(radius)),contentAlignment=Alignment.Center){
                    Stamp(mark,31.dp,Ink,painted=true)
                    if(notify)Box(Modifier.align(Alignment.TopEnd).size(11.dp).background(Coral,CircleShape).border(1.5.dp,Cream,CircleShape))
                }
                Text(label,style=Tag,color=if(active)Ink else Muted,textAlign=TextAlign.Center)
            }
        }
        tile("Home",Mark.HOME,d.page==Page.HOME){d.home()}
        tile("Mail",Mark.MAIL,notify=d.book.round!=null){d.mail()}
        tile("Office",Mark.BUILDING,d.page==Page.OFFICE){d.go(Page.OFFICE,true)}
        tile("Friends",Mark.CREW){d.choosing=false;d.go(Page.CREW)}
        tile("Journal",Mark.JOURNAL,notify=claims>0){d.go(Page.ALBUM)}
    }
}

@Composable private fun Skyline(d:Desk,wide:Boolean,low:Boolean){
    if(wide && !low){
        Column(Modifier.padding(horizontal=19.dp,vertical=14.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
                Stamp(Mark.TRAIN,34.dp,painted=true)
                Text("Lantern Line",style=Head,color=Ink)
            }
            Bay(d.book.chapters)
            if(d.book.next!=null){
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                    Text(Letters.chapters[d.book.chapters],style=Label,color=Ink,modifier=Modifier.weight(1f))
                    Text("${d.book.letters%6} / 6",style=Tag,color=Muted)
                }
                Bar(d.book.letters%6,6)
            }
        }
    }
    Mission(d,wide && !low)
    if(wide && !low)Box(Modifier.padding(horizontal=16.dp,vertical=4.dp)){
        FoldButton("Daily rounds",mark=Mark.SUN,background=Mint,small=true){d.mail(Inbox.DAILY)}
    }
}

@Composable private fun FloorPill(d:Desk){
    var list by remember{mutableStateOf(false)}
    Box{
        Row(Modifier.heightIn(min=48.dp).clip(CircleShape).background(Cream).clickable(role=Role.Button){list=true}
            .padding(start=12.dp,end=16.dp,top=10.dp,bottom=10.dp),
            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(7.dp)){
            val trip=d.journey
            Stamp(if(trip?.through==true)Mark.TRAIN else Mark.LIFT,21.dp,Moss)
            val title=when{
                trip==null->floorName(d,d.level)
                trip.location>=0->floorName(d,trip.location)
                trip.chapter==Journey.Stop.CAR->"Sky tram"
                trip.chapter==Journey.Stop.STEPS->"Stairs"
                else->"Elevator"
            }
            Text(title,style=Label,color=Ink,maxLines=1,overflow=TextOverflow.Ellipsis)
            Canvas(Modifier.size(10.dp)){
                drawPath(Path().apply{moveTo(0f,size.height*.28f);lineTo(size.width,size.height*.28f)
                    lineTo(size.width*.5f,size.height*.85f);close()},Moss)
            }
        }
        if(list)Atlas(d,Ticket.VIEW){list=false}
    }
}

@Composable private fun Scene(d:Desk,view:GLSurfaceView){
    AndroidView({view},Modifier.fillMaxSize())
    if(d.scene){
        Box(Modifier.fillMaxSize().padding(10.dp)){
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                FloorPill(d)
                Spacer(Modifier.weight(1f))
                Tool(if(d.paused)Mark.PLAY else Mark.PAUSE,if(d.paused)"Resume" else "Pause",bg=Cream){d.togglePause()}
                Spacer(Modifier.width(6.dp))
                Tool(Mark.CAMERA,"Save clean photo",bg=Cream){d.photograph()}
            }
            Row(Modifier.align(Alignment.BottomEnd),horizontalArrangement=Arrangement.spacedBy(6.dp)){
                if(!d.editing)Tool(if(d.expanded)Mark.COLLAPSE else Mark.EXPAND,if(d.expanded)"Exit full screen" else "Full screen",bg=Cream){d.expanded=!d.expanded}
                if(d.level>=0 && !d.editing && !d.tracking)Tool(Mark.BUILDING,"Show all floors",bg=Cream){d.changeFloor(-1)}
                if(!d.tracking && !d.editing)Tool(Mark.RESET,"Recenter",bg=Cream){d.changeFloor(d.level)}
            }
            if(d.tracking){
                Row(Modifier.align(Alignment.BottomStart),horizontalArrangement=Arrangement.spacedBy(7.dp)){
                    Box(Modifier.widthIn(max=149.dp)){
                        FoldButton("Stop following",background=Sheet,small=true){d.action{tour()}}
                    }
                    if(d.expanded || d.page==Page.HOME)Chip("${d.journey?.speed?:1}×",true){d.action{cycleSpeed()}}
                }
            }else if(!d.expanded && d.page==Page.HOME && d.selected.isNotEmpty()){
                Row(Modifier.align(Alignment.BottomStart).clip(CircleShape).background(Cream)
                    .clickable(role=Role.Button){d.go(Page.OFFICE,true)}.padding(start=4.dp,end=15.dp,top=4.dp,bottom=4.dp),
                    verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(7.dp)){
                    val id=d.selected
                    Face(id,38.dp,Mint)
                    Text(d.name(id),style=Label,color=Ink)
                    Stamp(Mark.NEXT,18.dp)
                }
            }
        }
    }
}

@Composable
fun GameRoot(d:Desk,view:GLSurfaceView,hinge:FoldingFeature?){
    BackHandler(enabled=d.expanded || d.page!=Page.HOME || d.replacement!=null){
        if(d.replacement!=null)d.replacement=null else d.back()
    }
    if(d.replacement!=null)AlertDialog(onDismissRequest={d.replacement=null},title={Text("Replace your delivery?")},
        text={Text("You have “${d.book.round?.job?.letter?.title}” in progress. Starting a different job replaces that board. All earned rewards stay safe.")},
        confirmButton={TextButton(onClick={d.begin(true)}){Text("Replace")}},
        dismissButton={TextButton(onClick={d.replacement=null}){Text("Keep it")}})
    LaunchedEffect(d.active){
        while(d.active){
            d.today=LocalDate.now().toEpochDay()
            delay(30_000)
        }
    }
    Surface(Modifier.fillMaxSize(),color=Cream){
        BoxWithConstraints(Modifier.fillMaxSize().safeDrawingPadding()){
            val fold=panels(hinge)
            val density=LocalDensity.current
            val small=maxWidth<365.dp
            val short=maxHeight<610.dp
            val visible=d.scene || (fold.double && d.page!=Page.GAME)
            val frozen=d.paused || !visible
            SideEffect{
                val mode=if(frozen)GLSurfaceView.RENDERMODE_WHEN_DIRTY else GLSurfaceView.RENDERMODE_CONTINUOUSLY
                if(view.renderMode!=mode)view.renderMode=mode
            }
            var bottom by remember{mutableStateOf(0.dp)}
            val pane=when{
                fold.wide->Modifier.align(Alignment.CenterEnd).width(fold.side).fillMaxHeight()
                fold.table->Modifier.align(Alignment.BottomCenter).height(fold.below).fillMaxWidth()
                else->Modifier.align(Alignment.BottomCenter).fillMaxWidth().heightIn(max=maxHeight*.48f)
            }
            val full=d.expanded && d.scene && !d.editing
            val low=if(full || fold.wide)0.dp else if(fold.table)fold.below+fold.gutter else bottom
            val right=if(fold.wide && !full)fold.side+fold.gutter else 0.dp
            Column(Modifier.fillMaxSize().padding(end=right,bottom=low)
                .then(if(!visible)Modifier.clearAndSetSemantics{hideFromAccessibility()} else Modifier)){
                if(!full && (!short || !d.scene || !fold.double))Masthead(d,small || this@BoxWithConstraints.maxWidth-right<380.dp)
                Box(Modifier.weight(1f).fillMaxWidth().clipToBounds()){Scene(d,view)}
            }
            if(d.scene && !full){
                Column(pane.onSizeChanged{bottom=with(density){it.height.toDp()}}.background(if(fold.double)Cream else Sand)){
                    if(short && fold.double)Masthead(d,true)
                    Column(Modifier.weight(1f,fill=fold.double).verticalScroll(rememberScrollState())){
                        if(d.page==Page.HOME)Skyline(d,fold.double,short || fold.table) else OfficePanel(d,fold.double)
                    }
                    if(!d.editing)Dock(d)
                }
            }else if(!full){
                val layer=if(fold.double && d.page!=Page.GAME)pane else Modifier.fillMaxSize()
                Box(layer.background(Cream)){
                    key(d.page){
                        when(d.page){
                            Page.MAIL->PostOffice(d)
                            Page.LETTER->Dispatch(d)
                            Page.GAME->Shift(d,fold)
                            Page.RESULT->d.receipt?.let{PayDay(d,it)}
                            Page.CREW->Roster(d)
                            Page.FRIEND->Friend(d)
                            Page.STATION->Station(d)
                            Page.ALBUM->JournalPage(d)
                            Page.SETTINGS->SettingsPage(d)
                            else->Unit
                        }
                    }
                }
            }
            if(d.toast.isNotBlank()){
                val msg=d.toast
                LaunchedEffect(msg){delay(2800);if(d.toast==msg)d.toast=""}
                Text(msg,style=Label,color=Cream,textAlign=TextAlign.Center,
                    modifier=Modifier.align(Alignment.TopCenter).padding(15.dp).clip(RoundedCornerShape(24.dp)).background(Ink)
                        .clickable{d.toast=""}.padding(horizontal=18.dp,vertical=14.dp).semantics{liveRegion=LiveRegionMode.Polite})
            }
        }
    }
}
