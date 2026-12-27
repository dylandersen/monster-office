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

import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items

@Composable
fun OfficePanel(d:Desk,full:Boolean){
    val level=d.level
    val active=d.art.cast[d.selected]
    val floor=d.art.floors.getOrNull(level)
    val cast=remember(level,d.revision){
        d.art.floors.flatMapIndexed{i,f->if(level<0 || i==level)f.seats.mapNotNull{d.art.cast[it.who]} else emptyList()}
    }
    var send by remember{mutableStateOf(false)}
    var choose by remember{mutableStateOf(false)}
    var restore by remember{mutableStateOf(false)}
    Column(Modifier.fillMaxWidth().padding(horizontal=15.dp,vertical=11.dp),verticalArrangement=Arrangement.spacedBy(9.dp)){
        if(full){
            Text("Office",style=Head,color=Ink)
            Row(Modifier.horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(4.dp)){
                Chip("All",level<0){d.changeFloor(-1)}
                d.art.floors.forEachIndexed{i,f->Chip(f.name,level==i){d.changeFloor(i)}}
            }
        }
        if(d.editing){
            Row(verticalAlignment=Alignment.CenterVertically){
                Text("Arrange the room",style=Subhead,modifier=Modifier.weight(1f))
                TextButton(onClick={d.edit(false)}){Text("Done")}
            }
            Text("Drag furniture or move a monster to another seat. Pinch to zoom.",style=Caption,color=Muted)
            FoldButton("Restore furniture",mark=Mark.RESET,background=Rose,small=true){restore=true}
            if(restore)AlertDialog(onDismissRequest={restore=false},title={Text("Restore positions?")},
                text={Text("Return the pieces on this floor to their starting positions. Everyone keeps their seat.")},
                confirmButton={TextButton(onClick={restore=false;d.command{restorePositions()}}){Text("Restore")}},
                dismissButton={TextButton(onClick={restore=false}){Text("Cancel")}})
        }else if(d.tracking){
            Text(d.note,style=Subhead,color=Ink)
            Text("Pinch to zoom. Tap the scene to stop following.",style=Caption,color=Muted)
        }else{
            LazyRow(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                items(cast,key={it.id}){m->
                    val chosen=d.selected==m.id
                    Face(m.id,if(full)65.dp else 52.dp,if(chosen)Lime else Sheet,
                        Modifier.clip(RoundedCornerShape(37)).border(if(chosen)2.dp else 0.dp,if(chosen)Moss else Color.Transparent,RoundedCornerShape(37))
                            .semantics{selected=chosen}.clickable(role=Role.Button){d.command{select(m.id)}},m.name)
                }
            }
            Row(verticalAlignment=Alignment.CenterVertically){
                if(active!=null)Text(active.name,style=Head,color=Ink,
                    modifier=Modifier.weight(1f).clickable(role=Role.Button){d.teammate(active.id)})
                else Text(if(floor==null)"All floors" else floor.name,style=Subhead,modifier=Modifier.weight(1f))
                if(floor!=null){
                    if(active!=null)Box{
                        TextButton(onClick={choose=true}){Text("Activity",style=Tag)}
                        DropdownMenu(expanded=choose,onDismissRequest={choose=false}){
                            for(state in listOf("idle","listening","thinking","working","reading","waiting","celebrating")){
                                DropdownMenuItem(text={Text(state.replaceFirstChar{it.uppercase()})},onClick={choose=false;d.command{activity(state)}})
                            }
                        }
                    }
                    TextButton(onClick={d.choosing=false;d.go(Page.CREW)}){Text("Invite",style=Tag)}
                    Tool(Mark.WRENCH,"Edit furniture",bg=Mint){d.edit(true)}
                }
            }
            Text(d.note.ifBlank{active?.line?:"Choose a floor or tap a friend to visit."},style=Caption,color=Muted)
            if(active!=null && floor!=null)Row(horizontalArrangement=Arrangement.spacedBy(6.dp)){
                FoldButton(if(active.trick.isEmpty())"Cheer" else "Perform",Modifier.weight(1f),small=true){d.action{cheer()}}
                Box(Modifier.weight(1f)){
                    FoldButton("Travel",mark=Mark.LIFT,background=Mint,small=true){send=true}
                    DropdownMenu(expanded=send,onDismissRequest={send=false}){
                        d.art.floors.forEachIndexed{i,dest->
                            if(i!=level)DropdownMenuItem(text={Text("Move to "+dest.name)},onClick={send=false;d.action{send(i)}})
                        }
                    }
                }
                FoldButton("Follow",Modifier.weight(1f),background=Mint,small=true){d.action{tour()}}
            }
            if(floor!=null){
                if(full)Marker("Team scenes")
                FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp),verticalArrangement=Arrangement.spacedBy(4.dp)){
                    floor.events.forEachIndexed{i,event->
                        FilledTonalButton(onClick={d.action{perform(i)}},
                            colors=ButtonDefaults.filledTonalButtonColors(containerColor=Rose,contentColor=Brick)){
                            Text(event.name,style=Tag)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun SettingRow(title:String,description:String,enabled:Boolean,handler:(Boolean)->Unit){
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(15.dp)).clickable(role=Role.Switch){handler(!enabled)}
        .semantics{stateDescription=if(enabled)"On" else "Off"}.padding(vertical=3.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(15.dp)){
        Column(Modifier.weight(1f)){
            Text(title,style=Label,color=Ink)
            Text(description,style=Caption,color=Muted)
        }
        Switch(checked=enabled,onCheckedChange=null)
    }
}

@Composable
fun SettingsPage(d:Desk){
    var haptics by remember{mutableStateOf(d.prefs.getBoolean("haptics",true))}
    PageSheet(d,"Settings",wallet=false){
        Paper{
            Text("Ambience",style=Subhead)
            Marker("Light")
            Switcher(listOf("Day cycle","Day","Night"),d.light){d.light=it;d.settings()}
            Marker("Weather")
            Switcher(listOf("Clear","Rain","Snow"),d.weather){d.weather=it;d.settings()}
            SettingRow("Sound effects","Office actions and puzzle feedback.",d.sound){d.sound=it;d.settings();d.fx("tick")}
        }
        Paper{
            Text("Comfort",style=Subhead)
            SettingRow("Reduce motion",if(d.systemReduced)"Your device has disabled animation." else "Limits movement and replaces star flashes with numbers.",d.reduced){
                d.gentle=it;d.settings()
            }
            SettingRow("Touch feedback","A small tap on each puzzle move.",haptics){haptics=it;d.prefs.edit().putBoolean("haptics",it).apply()}
        }
        Paper{
            Text("How to play",style=Subhead)
            Text("Open your mail to help a friend. Choose two teammates, play a puzzle and collect buttons. Upgrade a station with materials from its jobs. Three stars reward careful play.",style=Reading)
            Text("In the office, drag to pan and pinch to zoom. Tap a monster for a close-up. Follow a visitor or use Travel to change their seat. You can also use 0 for the tower, number keys for floors and + or − to zoom.",style=Reading)
            Text("Progress and rooms are saved on this device. Photos go to Pictures / Monster Office.",style=Caption,color=Muted)
        }
    }
}
