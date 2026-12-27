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

import androidx.compose.ui.window.Dialog

fun floorName(d:Desk,index:Int)=when(index){
    Campus.BOTH->"Campus"
    Campus.LANTERN->"Lantern House"
    Campus.HEADQUARTERS->"Headquarters"
    else->d.art.floors[index].name
}
enum class Ticket{ VIEW, ROUND_TRIP, TRANSFER }

@Composable
fun Atlas(d:Desk,ticket:Ticket,close:()->Unit){
    val source=d.level
    val id=d.selected
    val camera=ticket==Ticket.VIEW
    var single by remember{mutableStateOf(ticket==Ticket.TRANSFER)}
    fun choose(index:Int){
        close()
        if(camera)d.changeFloor(index)
        else d.action{if(single)send(index) else tour(index)}
    }
    Dialog(onDismissRequest=close){
        Surface(shape=RoundedCornerShape(32.dp),color=Cream){
            Column(Modifier.padding(15.dp),verticalArrangement=Arrangement.spacedBy(7.dp)){
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(9.dp)){
                    if(camera)Stamp(Mark.MAP,41.dp,painted=true) else Face(id,49.dp,Lime)
                    Text(if(camera)"Lantern Line" else "${d.name(id)}’s ticket",style=Head,modifier=Modifier.weight(1f))
                    Tool(Mark.BACK,"Close map",click=close)
                }
                if(camera)FoldButton("Whole campus",mark=Mark.TRAIN,background=Mint,small=true){choose(Campus.BOTH)}
                else{
                    Switcher(listOf("Round trip","Move seat"),if(single)1 else 0){single=it==1}
                    Text(if(single)"Travel to an open seat and stay there." else "Follow a visit and return to this seat.",style=Caption,color=Muted)
                }
                Column(Modifier.weight(1f,fill=false).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(7.dp)){
                    val first=if(!camera && Campus.port(source))Campus.HEADQUARTERS else Campus.LANTERN
                    for(wing in listOf(first,if(first==Campus.LANTERN)Campus.HEADQUARTERS else Campus.LANTERN)){
                        val train=!camera && Campus.port(wing)!=Campus.port(source)
                        val accent=if(Campus.port(wing))Rose else Mint
                        Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(17.dp)).background(accent)
                            .then(if(camera)Modifier.clickable(role=Role.Button){choose(wing)}else Modifier)
                            .heightIn(min=48.dp).padding(horizontal=12.dp,vertical=5.dp),
                            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(7.dp)){
                            Stamp(when{camera->Mark.BUILDING;train->Mark.TRAIN;else->Mark.LIFT},24.dp,painted=true)
                            Text(floorName(d,wing),style=Subhead,modifier=Modifier.weight(1f))
                            if(camera)Stamp(Mark.NEXT,18.dp) else Text(if(train)"Sky tram" else "Local",style=Tag)
                        }
                        Column(Modifier.clip(RoundedCornerShape(17.dp)).background(Sheet)){
                            for(i in Campus.floors(wing)){
                                val f=d.art.floors[i]
                                val available=camera || i!=source && f.seats.any{it.who=="" && !it.standing}
                                val count=f.seats.count{it.who!=""}
                                Row(Modifier.fillMaxWidth().background(if(i==source)Sand else Sheet)
                                    .clickable(enabled=available,role=Role.Button){choose(i)}
                                    .heightIn(min=48.dp).padding(horizontal=12.dp,vertical=7.dp),
                                    horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically){
                                    Stamp(Trade.entries[i].mark,26.dp,painted=true)
                                    Text(f.name,style=Label,color=if(available)Ink else Muted,modifier=Modifier.weight(1f))
                                    if(i==source)Text("Here",style=Tag,color=Muted)
                                    else if(!available)Text("Full",style=Tag,color=Muted)
                                    else{
                                        Text("$count",style=Tag,color=Muted,modifier=Modifier.clearAndSetSemantics{
                                            contentDescription="$count friends"
                                        })
                                        Stamp(Mark.NEXT,15.dp)
                                    }
                                }
                                if(i!=Campus.floors(wing).last)HorizontalDivider(color=Sand)
                            }
                        }
                    }
                }
            }
        }
    }
}
