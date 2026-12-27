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

import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

private val Job.kicker get()=when(kind){
    JobKind.STORY->"Chapter ${index/6+1}   /   Letter ${index+1}"
    JobKind.FAVOR->"Personal request"
    JobKind.WORKSHOP->"Station shift ${serial+1}"
    JobKind.DAILY->"Daily round   /   ${index+1} of 3"
}

@Composable
fun Mission(d:Desk,full:Boolean){
    val b=d.book
    val job=b.round?.job?:b.next?:b.workshop(Trade.BEAM)
    val letter=job.letter
    val active=b.round!=null
    val done=b.next==null
    val name=d.name(letter.sender)
    val action=when{active->"Resume delivery";done->"Choose a shift";else->"Open letter"}
    Column(Modifier.fillMaxWidth().padding(horizontal=16.dp,vertical=8.dp)
        .clip(RoundedCornerShape(24.dp)).background(Sheet)){
        AirMail()
        Column(Modifier.padding(horizontal=15.dp,vertical=13.dp),verticalArrangement=Arrangement.spacedBy(11.dp)){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(14.dp)){
                if(done && !active)Stamp(Mark.BEACON,59.dp,painted=true)
                else Face(letter.sender,if(full)74.dp else 63.dp,letter.trade.paper,Modifier.rotate(-5f))
                Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(3.dp)){
                    Marker(when{active->"In progress";done->"Lantern Line";else->"New mail from $name"},Moss)
                    Text(if(done && !active)"The line is open!" else letter.title,style=if(full)Head else Subhead,color=Ink)
                    if(full && !done)Text("${b.letters+1} of 48   ·   ${letter.trade.title}",style=Tag,color=Muted)
                }
            }
            if(full && !done)Text(letter.note,style=Reading,color=Muted)
            FoldButton(action,mark=if(active)Mark.PLAY else Mark.MAIL){
                if(done && !active)d.mail(Inbox.STATIONS) else d.read(job)
            }
        }
    }
}

@Composable
fun StopIcon(t:Trade,size:Dp=49.dp,modifier:Modifier=Modifier){
    Box(modifier.size(size).background(t.paper,RoundedCornerShape(34)),contentAlignment=Alignment.Center){
        Stamp(t.mark,size*.69f,t.ink,painted=true)
    }
}

@Composable
fun Dispatch(d:Desk){
    val b=d.book
    val j=d.job
    val letter=j.letter
    val team=d.team
    val sender=d.name(letter.sender)
    val crew=Round(j,team)
    val pay=team.count{Letters.specialty(it)==j.trade}*3
    val isStory=j.kind==JobKind.STORY
    val canReplay=j.key in b.scores
    val bonus=b.allowance(crew)
    val spec=when{
        bonus==0->"Match a specialty for an extra move and 3 buttons."
        pay==0->"+$bonus moves for close friends."
        else->"+$bonus ${if(bonus==1)"move" else "moves"} toward three stars and $pay extra buttons."
    }
    PageSheet(d,"Delivery",dock={
        FoldButton(if(canReplay)"Play again" else "Start delivery",mark=Mark.PLAY){d.begin()}
    }){
        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(26.dp)).background(Sheet)){
            AirMail()
            Column(Modifier.padding(19.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(14.dp)){
                    Face(letter.sender,74.dp,letter.trade.paper,Modifier.rotate(-5f))
                    Column(Modifier.weight(1f)){
                        Marker(j.kicker)
                        Text(letter.title,style=Head,color=Ink)
                    }
                }
                Text("Dear crew,",style=Reading,color=Ink)
                Text(letter.note,style=Reading,color=Ink)
                Row(verticalAlignment=Alignment.CenterVertically){
                    Text("— $sender",style=Subhead,color=letter.trade.ink,modifier=Modifier.weight(1f))
                    if(canReplay)Rating(b.scores[j.key]!!)
                    else Stamp(Mark.MAIL,29.dp,painted=true,modifier=Modifier.rotate(-12f))
                }
            }
            if(isStory && j.index==0 && !b.welcomed)Box(Modifier.padding(start=12.dp,end=12.dp,bottom=12.dp)){
                Bay(0)
            }
        }
        Row(Modifier.fillMaxWidth().padding(horizontal=4.dp),horizontalArrangement=Arrangement.spacedBy(12.dp),verticalAlignment=Alignment.CenterVertically){
            StopIcon(j.trade)
            Column(Modifier.weight(1f)){
                Marker(j.trade.title,j.trade.ink)
                Text(j.trade.task,style=Subhead,color=Ink)
            }
            TextButton(onClick={d.station(j.trade)}){Text("Station",style=Tag)}
        }
        Paper(fill=Mint,onClick={d.chooseCrew()}){
            Row(verticalAlignment=Alignment.CenterVertically){
                Column(Modifier.weight(1f)){
                    Marker("Your crew",Moss)
                    Text(team.joinToString(" & "){d.name(it)},style=Subhead,color=Ink)
                }
                team.forEach{Face(it,43.dp,Cream,Modifier.padding(start=3.dp))}
                Stamp(Mark.NEXT,20.dp,modifier=Modifier.padding(start=5.dp))
            }
            Text(spec,style=Caption,color=Ink)
        }
        if(isStory && j.index==0)Text("This is the first of 48 letters. Help the monsters reopen the old mail route to Lantern House. Your deliveries save automatically.",style=Caption,color=Muted)
        if(canReplay)Text(letter.reply,style=Reading,color=Muted)
    }
}

@Composable
fun PayDay(d:Desk,r:Receipt){
    val b=r.after
    val j=r.run.job
    val mode=j.trade
    val sender=d.name(j.letter.sender)
    val story=j.kind==JobKind.STORY
    val finale=story && r.keepsake && b.chapters==8
    val next=when(j.kind){
        JobKind.STORY->b.next
        JobKind.DAILY->(0..2).map{Job(JobKind.DAILY,it,d.today)}.firstOrNull{b.available(it,d.today)}
        JobKind.FAVOR->null
        JobKind.WORKSHOP->b.workshop(mode)
    }
    val promotion=b.rank>r.oldRank
    val title=when{finale->"Welcome home!";r.keepsake->"Chapter complete";r.dailyBonus->"Round complete";else->"Delivered!"}
    val cta=when(j.kind){
        JobKind.STORY->if(next==null)"Visit the office" else "Next letter"
        JobKind.FAVOR->"More requests"
        JobKind.WORKSHOP->"Another shift"
        JobKind.DAILY->if(next==null)"Daily board" else "Next round"
    }
    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(mode.paper,Cream)))){
        Column(Modifier.fillMaxSize()){
            Row(Modifier.fillMaxWidth().padding(11.dp),verticalAlignment=Alignment.CenterVertically){
                Tool(Mark.CLOSE,"Return home",bg=Sheet){d.home()}
                Spacer(Modifier.weight(1f))
                Wallet(d)
            }
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal=19.dp),
                horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(12.dp)){
                Text(title,style=Poster,color=Ink,textAlign=TextAlign.Center,modifier=Modifier.semantics{heading();liveRegion=LiveRegionMode.Polite})
                Row(Modifier.clearAndSetSemantics{contentDescription="${r.stars} of 3 stars"},horizontalArrangement=Arrangement.spacedBy(4.dp)){
                    for(i in 0..2){
                        val scale=remember{Animatable(0f)}
                        val instant=LocalQuiet.current
                        LaunchedEffect(Unit){
                            if(instant)scale.snapTo(1f) else{
                                kotlinx.coroutines.delay(90L+i*135)
                                scale.animateTo(1f,spring(.57f,480f))
                            }
                        }
                        Stamp(Mark.STAR,if(i==1)63.dp else 49.dp,Color(0xffd3cbb8),
                            Modifier.offset(y=if(i==1)(-6).dp else 8.dp).rotate((i-1)*12f).graphicsLayer{scaleX=scale.value;scaleY=scale.value},i<r.stars)
                    }
                }
                Miniatures(d,Exhibit(r.run.crew,mode,r.run.actions.size,"win"),Modifier.fillMaxWidth().height(123.dp))
                if(r.previous>r.stars)Text("Best score saved · ${r.previous} stars",style=Tag,color=Muted)
                Paper{
                    Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(13.dp)){
                        Face(j.letter.sender,66.dp,mode.paper)
                        Column(Modifier.weight(1f)){
                            Marker("Reply from $sender",mode.ink)
                            Text(j.letter.reply,style=Reading,color=Ink)
                        }
                    }
                }
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceEvenly){
                    for((icon,value,label) in listOf(Triple(Mark.COIN,r.buttons,"Buttons"),Triple(Mark.BADGE,r.xp,"XP"),Triple(mode.mark,r.units,mode.unit.replaceFirstChar{it.uppercase()}))){
                        Column(horizontalAlignment=Alignment.CenterHorizontally){
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
                                Stamp(icon,29.dp,painted=true);Text("+$value",style=Subhead,color=Ink)
                            }
                            Text(label,style=Tag,color=Muted)
                        }
                    }
                }
                if(r.keepsake){
                    val hat=Wardrobe.hats.first{it.chapter==b.chapters}
                    Paper(fill=Ink){
                        Bay(b.chapters,animate=false)
                        Marker("Keepsake ${b.chapters} of 8",Lime)
                        Text(Letters.keepsakes[b.chapters-1],style=Head,color=Cream)
                        Text("You earned the ${hat.name} hat and 65 bonus buttons.",style=Caption,color=Cream)
                    }
                }
                if(promotion)Paper(fill=Lime){
                    Text("Rank ${b.rank}   ·   ${b.title}",style=Subhead,color=Ink)
                    val pigment=Wardrobe.dyes.filter{it.rank>r.oldRank && it.rank<=b.rank}
                    Text("You earned ${(b.rank-r.oldRank)*20} bonus buttons."+
                        if(pigment.isEmpty())"" else " New color unlocked — "+pigment.joinToString{it.name}+".",style=Caption,color=Ink)
                }
                if(r.dailyBonus)Pill("All three rounds! 80 bonus buttons",Mark.COIN,Mint,painted=true)
                if(r.closer.isNotEmpty())Paper(fill=Rose){
                    for(id in r.closer){
                        Row(verticalAlignment=Alignment.CenterVertically){
                            Text(d.name(id),style=Label,modifier=Modifier.weight(1f));FiveHearts(d,id)
                        }
                    }
                }
                if(r.stars<3)Text("Replay a letter to improve your stamp. You’ll keep your best score.",style=Caption,color=Muted)
                Spacer(Modifier.height(6.dp))
            }
            Column(Modifier.padding(16.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                FoldButton(cta,mark=Mark.NEXT){
                    if(next!=null)d.read(next)
                    else when(j.kind){JobKind.DAILY->d.mail(Inbox.DAILY);JobKind.FAVOR->d.mail(Inbox.REQUESTS);else->d.home()}
                }
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    FoldButton("Office",Modifier.weight(1f),Mark.BUILDING,Mint,small=true){d.go(Page.OFFICE,true)}
                    FoldButton(if(r.stars<3 && j.kind in setOf(JobKind.STORY,JobKind.FAVOR))"Retry" else "Journal",
                        Modifier.weight(1f),background=Sand,small=true){
                        if(r.stars<3 && j.kind in setOf(JobKind.STORY,JobKind.FAVOR))d.read(j) else d.go(Page.ALBUM,true)
                    }
                }
            }
        }
        Celebrate()
    }
}


@Composable private fun MailRow(d:Desk,j:Job){
    val available=d.book.available(j,d.today)
    val complete=d.book.scores[j.key]?:0
    val running=d.book.round?.job==j
    val current=j==d.book.next || running
    val daily=j.kind==JobKind.DAILY
    val t=j.trade
    val label=when{
        running->"Resume"
        !available && daily->"Done"
        current->"New"
        else->d.name(j.letter.sender)
    }
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(22.dp)).background(if(current)Mint else Sheet)
        .clickable(role=Role.Button,enabled=available || running){d.read(j)}.padding(13.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)){
        if(available || running)Face(j.letter.sender,52.dp,t.paper) else StopIcon(t,52.dp)
        Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(3.dp)){
            if(available || running || daily){
                Text(j.letter.title,style=Label,color=Ink)
                Text("$label   ·   ${t.title}",style=Tag,color=Muted)
            }else{
                Text(d.name(j.letter.sender),style=Label,color=Muted)
                Text("Finish letter ${if(j.kind==JobKind.FAVOR)j.index*3+1 else j.index}",style=Tag,color=Muted)
            }
        }
        when{
            complete>0->Rating(complete,17.dp)
            !available && daily->Stamp(Mark.CHECK,23.dp,Moss)
            else->Stamp(if(available || running)Mark.NEXT else Mark.LOCK,21.dp,if(available)Ink else Muted)
        }
    }
}

@Composable fun PostOffice(d:Desk){
    val b=d.book
    val tab=d.tab
    val chapter=d.chapter
    val state=androidx.compose.foundation.lazy.rememberLazyListState()
    LaunchedEffect(tab,chapter){state.scrollToItem(0)}
    Column(Modifier.fillMaxSize().background(Cream)){
        PageTop(d,"Mailroom")
        Box(Modifier.padding(horizontal=14.dp)){
            Switcher(listOf("Story","Requests","Daily","Stations"),tab.ordinal){d.tab=Inbox.entries[it]}
        }
        LazyColumn(state=state,verticalArrangement=Arrangement.spacedBy(9.dp),
            contentPadding=PaddingValues(start=16.dp,end=16.dp,bottom=18.dp,top=11.dp)){
            if(b.round!=null)item{
                FoldButton("Resume · "+b.round.job.letter.title,mark=Mark.PLAY,background=Ink){d.read(b.round.job)}
            }
            when(tab){
                Inbox.STORY->{
                    item{
                        Box{
                            Bay(chapter)
                            Box(Modifier.align(Alignment.BottomStart).padding(12.dp)){Pill("${b.letters} / 48 letters",Mark.MAIL,Cream)}
                        }
                    }
                    item{
                        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)){
                            Tool(Mark.BACK,"Previous chapter",enabled=chapter>0){d.chapter--}
                            Column(Modifier.weight(1f),horizontalAlignment=Alignment.CenterHorizontally){
                                Marker("Chapter ${chapter+1} of 8")
                                Text(Letters.chapters[chapter],style=Subhead,textAlign=TextAlign.Center,color=Ink)
                            }
                            Tool(Mark.NEXT,"Next chapter",enabled=chapter<7){d.chapter++}
                        }
                    }
                    items(6){i-> MailRow(d,Job(JobKind.STORY,i+chapter*6)) }
                }
                Inbox.REQUESTS->{
                    item{Paper(fill=Rose){Text("For a friend",style=Head,color=Ink)
                        Text("A new favor arrives every three story letters. Help each friend to earn a special stamp.",style=Caption,color=Ink)}}
                    items(Letters.errands.size){i->MailRow(d,Job(JobKind.FAVOR,i))}
                }
                Inbox.DAILY->{
                    item{
                        Paper(fill=Mint){
                            Marker(LocalDate.ofEpochDay(d.today).format(DateTimeFormatter.ofPattern("EEEE, MMMM d",Locale.US)),Moss)
                            Text("The daily round",style=Head,color=Ink)
                            Text("Finish all three for 80 extra buttons and 50 XP. New rounds arrive at local midnight. Take a day off whenever you like.",style=Caption,color=Ink)
                            Bar(if(b.daily==d.today)b.dailyCleared.countOneBits() else 0,3,base=Sheet)
                        }
                    }
                    items(3){i->MailRow(d,Job(JobKind.DAILY,i,d.today))}
                    item{Pill("${b.days} complete days",Mark.CHECK,Mint)}
                }
                Inbox.STATIONS->{
                    item{Text("Pick a station to play a fresh puzzle. Collect materials to upgrade the station or make a hat.",style=Reading,color=Muted)}
                    items(Trade.entries){t->
                        Paper(onClick={d.station(t)}){
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(13.dp)){
                                StopIcon(t,58.dp)
                                Column(Modifier.weight(1f)){
                                    Text(t.title,style=Subhead,color=Ink)
                                    Text("Level ${b.level(t)+1}  ·  ${b.stock(t)} ${t.unit}",style=Tag,color=t.ink)
                                    Text(t.task,style=Caption,color=Muted)
                                }
                                Stamp(Mark.NEXT,19.dp)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable fun Station(d:Desk){
    val b=d.book
    val t=d.trade
    val (cost,units)=b.renovation(t)
    val level=b.level(t)
    var upgrade by remember{mutableStateOf(false)}
    if(upgrade)AlertDialog(onDismissRequest={upgrade=false},title={Text("Upgrade ${t.title}?")},
        text={Text("Spend $cost buttons and $units ${t.unit} to reach level ${level+2}. The improved rewards apply to every delivery at this station.")},
        confirmButton={TextButton(onClick={upgrade=false;d.commit(d.book.renovate(t));d.fx("upgrade")}){Text("Upgrade")}},
        dismissButton={TextButton(onClick={upgrade=false}){Text("Cancel")}})
    PageSheet(d,"Station",dock={
        FoldButton("Start shift ${b.playCount(t)+1}",mark=Mark.PLAY){d.read(b.workshop(t))}
    }){
        Paper(fill=t.paper){
            StopIcon(t,72.dp)
            Marker("Level ${level+1}   ·   ${b.playCount(t)} shifts",t.ink)
            Text(t.title,style=Poster,color=Ink)
            Text(t.instruction,style=Reading,color=Ink)
            Pill("${b.stock(t)} ${t.unit} in stock",t.mark,Sheet)
        }
        Paper{
            Text("Station upgrades",style=Subhead,color=Ink)
            for(i in 1..3){
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(10.dp)){
                    Stamp(if(i<=level)Mark.CHECK else Mark.LOCK,18.dp,if(i<=level)Moss else Muted)
                    Text("${i+1}   "+listOf("4 extra buttons","8 extra buttons and 1 material","12 extra buttons and 1 material")[i-1],style=Caption,color=Ink)
                }
            }
            if(level<3){
                Text("Next level costs $cost buttons and $units ${t.unit}.",style=Tag,color=Muted)
                Bar(b.stock(t),units,fill=t.ink,base=t.paper)
                FoldButton("Upgrade station",mark=Mark.WRENCH,background=Honey,enabled=b.buttons>=cost && b.stock(t)>=units){upgrade=true}
            }else Pill("Fully upgraded",Mark.CHECK,Mint)
        }
        Text("Station specialists",style=Subhead,color=Ink)
        FlowRow(horizontalArrangement=Arrangement.spacedBy(7.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
            d.art.cast.keys.filter{Letters.specialty(it)==t}.forEach{id->
                Face(id,58.dp,t.paper,Modifier.clip(RoundedCornerShape(21.dp)).clickable(role=Role.Button){d.teammate(id)},d.name(id))
            }
        }
    }
}
