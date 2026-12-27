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

import androidx.compose.foundation.lazy.grid.*

@Composable
fun Roster(d:Desk){
    val team=d.team
    val special=d.job.trade
    val families=listOf("All","Specialists","Friends")+d.art.cast.values.map{it.family}.distinct()
    var family by remember{mutableStateOf("All")}
    val filtered=when(family){
        "All"->d.art.cast.values.toList()
        "Specialists"->d.art.cast.values.filter{Letters.specialty(it.id)==special}
        "Friends"->d.art.cast.values.sortedByDescending{d.book.bond(it.id)}
        else->d.art.cast.values.filter{it.family==family}
    }
    val choices=d.choosing
    var proposal by remember{mutableStateOf(team)}
    var slot by remember{mutableIntStateOf(1)}
    val scroll=rememberLazyGridState()
    LaunchedEffect(family){if(filtered.isNotEmpty())scroll.scrollToItem(0)}
    Column(Modifier.fillMaxSize().background(Cream)){
        PageTop(d,if(choices)"Choose crew" else "Friends")
        Column(Modifier.padding(horizontal=16.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
            if(choices){
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    repeat(2){i->
                        val id=proposal[i]
                        Row(Modifier.weight(1f).clip(RoundedCornerShape(23.dp)).background(if(i==slot)Mint else Sheet)
                            .border(2.dp,if(i==slot)Moss else Color.Transparent,RoundedCornerShape(23.dp))
                            .clickable(role=Role.Button){slot=i}.padding(9.dp),
                            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
                            Face(id,43.dp,Cream)
                            Text(d.name(id),style=Label,color=Ink)
                        }
                    }
                }
                Text("Tap a slot, then a friend. ${special.title} specialists earn an extra move and 3 buttons.",style=Caption,color=Muted)
            }else Text("${d.book.bonds.count{it.value>0}} of ${d.art.cast.size} friendships started. Pick a friend to visit, send a gift or read their letter.",style=Caption,color=Muted)
            Switcher(families,families.indexOf(family)){family=families[it]}
        }
        LazyVerticalGrid(GridCells.Adaptive(92.dp),state=scroll,modifier=Modifier.weight(1f),
            contentPadding=PaddingValues(14.dp),horizontalArrangement=Arrangement.spacedBy(7.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
            items(filtered,key={it.id}){m->
                val t=Letters.specialty(m.id)
                val selected=choices && m.id in proposal
                Column(Modifier.clip(RoundedCornerShape(24.dp)).background(if(selected)Mint else Sheet)
                    .clickable(role=Role.Button){
                        if(!choices)d.teammate(m.id)
                        else{
                            if(m.id !in proposal){
                                proposal=proposal.toMutableList().apply{set(slot,m.id)}
                                slot=1-slot
                                d.fx("tick")
                            }else slot=proposal.indexOf(m.id)
                        }
                    }.padding(horizontal=3.dp,vertical=10.dp),horizontalAlignment=Alignment.CenterHorizontally,
                    verticalArrangement=Arrangement.spacedBy(5.dp)){
                    Box{
                        Face(m.id,73.dp,t.paper)
                        if(selected)Stamp(Mark.CHECK,22.dp,Cream,Modifier.align(Alignment.TopEnd).background(Moss,CircleShape).padding(3.dp))
                        else if(choices && t==special)Stamp(Mark.STAR,23.dp,modifier=Modifier.align(Alignment.TopEnd),painted=true)
                        else Stamp(t.mark,20.dp,t.ink,modifier=Modifier.align(Alignment.BottomEnd).background(Sheet,CircleShape).padding(3.dp),painted=true)
                    }
                    Text(m.name,color=Ink,style=Label,textAlign=TextAlign.Center)
                    FiveHearts(d,m.id,14.dp)
                }
            }
        }
        if(choices)Box(Modifier.padding(horizontal=16.dp,vertical=9.dp)){
            FoldButton("Bring ${d.name(proposal[0])} & ${d.name(proposal[1])}",mark=Mark.CHECK){
                d.setCrew(proposal);d.back()
            }
        }
    }
}

@Composable
fun Friend(d:Desk){
    val id=d.feature
    val m=d.art.cast.getValue(id)
    val t=Letters.specialty(id)
    val b=d.book
    val heart=b.hearts(id)
    val level=d.art.floors.indexOfFirst{f->f.seats.any{it.who==id}}
    val story=Letters.story.indexOfFirst{it.sender==id}
    val job=if(story>=0)Job(JobKind.STORY,story) else Job(JobKind.FAVOR,Letters.errands.indexOfFirst{it.sender==id})
    var gift by remember{mutableStateOf(false)}
    if(gift)AlertDialog(onDismissRequest={gift=false},title={Text("Send a care package?")},
        text={Text("Spend 35 earned buttons to give ${m.name} two friendship points. Four points fill a heart.")},
        confirmButton={TextButton(onClick={gift=false;d.commit(d.book.gift(id));d.fx("gift");d.toast="${m.name} loved the gift!"}){Text("Send gift")}},
        dismissButton={TextButton(onClick={gift=false}){Text("Cancel")}})
    PageSheet(d,"Friend",dock={
        FoldButton(if(level<0)"Invite ${m.name}" else "Visit ${m.name} · ${d.art.floors[level].name}",mark=Mark.PIN){d.visit(id)}
    }){
        Paper(fill=t.paper){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(17.dp)){
                Miniatures(d,Exhibit(listOf(id)),Modifier.size(136.dp))
                Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)){
                    Marker(m.family,t.ink)
                    Text(m.name,style=Head,color=Ink)
                    FiveHearts(d,id,22.dp)
                }
            }
            Text(m.line,style=Reading,color=Ink)
            if(m.trick.isNotBlank())Text("Signature   ·   ${m.trick}",style=Tag,color=t.ink)
        }
        Paper{
            Text(if(heart==5)"Best friends" else "Friendship   ·   ${b.bond(id)} / 20",style=Subhead,color=Ink)
            Bar(b.bond(id),20,fill=Coral)
            Text(if(heart>=3)"Earn an extra move with ${m.name} on every shift." else "Work together or send gifts. At three hearts, ${m.name} brings an extra move on every shift.",style=Caption,color=Muted)
            if(heart<5)FoldButton("Send gift · 35 buttons",mark=Mark.GIFT,background=Rose,enabled=b.buttons>=35){gift=true}
        }
        Paper(onClick={d.station(t)}){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(14.dp)){
                StopIcon(t)
                Column(Modifier.weight(1f)){
                    Marker("Specialty")
                    Text(t.title,style=Subhead,color=Ink)
                }
                Stamp(Mark.NEXT,22.dp)
            }
        }
        if(b.available(job,d.today))Paper(onClick={d.read(job)}){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)){
                Stamp(Mark.MAIL,33.dp,painted=true)
                Text(job.letter.title,style=Label,color=Ink,modifier=Modifier.weight(1f))
                Rating(b.scores[id]?:0,18.dp)
            }
            if(id in b.scores)Text(job.letter.reply,style=Reading,color=Muted)
        }else Pill("Letter unlocks after delivery ${if(story>=0)story else job.index*3+1}",Mark.LOCK)
    }
}

fun Book.unclaimed()=badges.filter{it.id !in stamps && it.count(this)>=it.goal}

@Composable
fun JournalPage(d:Desk){
    val b=d.book
    val tab=d.journalTab
    val eligible=b.unclaimed()
    PageSheet(d,"Journal"){
        Paper(fill=Ink){
            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(11.dp)){
                Stamp(Mark.BADGE,56.dp,Honey,painted=true)
                Column(Modifier.weight(1f)){
                    Marker("Rank ${b.rank}",Lime)
                    Text(b.title,style=Head,color=Cream)
                }
            }
            if(b.maxRank)Text("Top rank reached",style=Label,color=Cream)
            else{
                val begin=Book.threshold(b.rank)
                val end=Book.threshold(b.rank+1)
                Bar(b.xp-begin,end-begin,fill=Lime,base=Moss)
                Text("${b.xp} XP   ·   ${end-b.xp} until rank ${b.rank+1}",style=Tag,color=Cream)
            }
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(7.dp)){
                for((value,label) in listOf(b.wins to "Jobs",b.stars to "Stars",b.stamps.size to "Stamps")){
                    Column(Modifier.weight(1f).background(Moss,RoundedCornerShape(16.dp)).padding(9.dp),horizontalAlignment=Alignment.CenterHorizontally){
                        Text("$value",style=Subhead,color=Cream);Text(label,style=Tag,color=Cream)
                    }
                }
            }
        }
        Switcher(listOf("Stamps","Routes","Keepsakes","Materials"),tab){d.journalTab=it}
        when(tab){
            1->PostcardAlbum(d)
            0->{
                if(eligible.isNotEmpty())FoldButton("Collect ${eligible.sumOf{it.reward}} buttons",background=Honey,mark=Mark.COIN){
                    d.commit(eligible.fold(d.book){acc,stamp->acc.collect(stamp)});d.fx("coins")
                }
                for(badge in badges.sortedBy{when{it in eligible->0;it.id in b.stamps->2;else->1}}){
                    val collected=badge.id in b.stamps
                    val count=badge.count(b).coerceIn(0,badge.goal)
                    Paper(fill=if(collected)Mint else Sheet,pad=14.dp){
                        Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(11.dp)){
                            Stamp(if(collected)Mark.BADGE else Mark.BOOKMARK,31.dp,
                                if(badge in eligible)Coral else Muted.copy(.44f),painted=collected)
                            Column(Modifier.weight(1f)){
                                Text(badge.title,style=Label,color=Ink)
                                Text(badge.description,style=Caption,color=Muted)
                            }
                            if(!collected)Pill("+${badge.reward}",Mark.COIN,Sand,painted=true)
                        }
                        if(!collected){
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(10.dp)){
                                Bar(count,badge.goal,Modifier.weight(1f),fill=if(badge in eligible)Coral else Moss)
                                Text("$count/${badge.goal}",style=Tag,color=Muted)
                            }
                        }
                    }
                }
            }
            2->for(i in Letters.chapters.indices){
                val unlocked=b.chapters>i
                Paper(fill=if(unlocked)Trade.entries[i].paper else Sheet,onClick={d.mail();d.chapter=i}){
                    if(unlocked)Bay(i+1,animate=false)
                    Marker("Chapter ${i+1}")
                    Text(if(unlocked)Letters.keepsakes[i] else Letters.chapters[i],style=Subhead,color=Ink)
                    if(unlocked)Text("Hat earned · "+Wardrobe.hats[i].name,style=Tag,color=Muted)
                    else Bar((b.letters-i*6).coerceAtLeast(0),6)
                }
            }
            3->for(t in Trade.entries){
                Paper(onClick={d.station(t)}){
                    Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(14.dp)){
                        StopIcon(t)
                        Column(Modifier.weight(1f)){
                            Text("${b.stock(t)} ${t.unit}",style=Subhead,color=Ink)
                            Text(t.title+"   ·   Level ${b.level(t)+1}",style=Tag,color=Muted)
                        }
                        Stamp(Mark.NEXT,23.dp)
                    }
                }
            }
        }
    }
}
