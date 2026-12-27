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

import android.graphics.BitmapFactory
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.foundation.border

private val thumbs=android.util.LruCache<String,ImageBitmap>(36)
private val seatTypes=setOf("desk","meeting","sofa","ottoman")
private val utilityTypes=setOf("board","shelf","table","cart","console","printer","booth","patisserie")
private val greenTypes=setOf("lamp","rug","plant","planter","grove","plumtree")

@Composable
private fun Sample(type:String,modifier:Modifier){
    val assets=LocalContext.current.assets
    val image=remember(type){
        thumbs.get(type)?:assets.open("catalog-$type.webp").use{BitmapFactory.decodeStream(it).asImageBitmap()}.also{thumbs.put(type,it)}
    }
    Image(image,null,modifier)
}

@Composable
private fun Catalog(d:Desk,chooseExisting:Boolean,close:()->Unit){
    val f=d.art.floors[d.level]
    val catalog=d.art.catalog
    val count=d.selection.count
    val groups=listOf("All","Seating","Work","Decor","Landmarks")
    var group by remember{mutableIntStateOf(0)}
    val specs=catalog.types.values.sortedBy{it.label}.filter{spec->when(group){
        1->spec.type in seatTypes
        2->spec.type in utilityTypes
        3->spec.type in greenTypes
        4->spec.type !in seatTypes+greenTypes+utilityTypes
        else->true
    }}
    Dialog(onDismissRequest=close,properties=DialogProperties(usePlatformDefaultWidth=false)){
        Box(Modifier.fillMaxSize().padding(14.dp),contentAlignment=Alignment.Center){
            Surface(Modifier.widthIn(max=572.dp).fillMaxWidth().fillMaxHeight(.88f),shape=RoundedCornerShape(32.dp)){
                Column(Modifier.padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                    Row(verticalAlignment=Alignment.CenterVertically){
                        Column(Modifier.weight(1f)){
                            Marker("${f.name}    /    $count pieces")
                            Text(if(chooseExisting)"Find a piece" else "Add furniture",style=Head,color=Ink)
                        }
                        Tool(Mark.CLOSE,"Close",click=close)
                    }
                    Switcher(groups,group){group=it}
                    if(chooseExisting){
                        val items=f.items.filter{item->specs.any{item.type==it.type}}
                        if(items.isEmpty())Text("This room has no pieces in this category.",style=Caption,color=Muted)
                        LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(7.dp)){
                            items(items,key={it.id}){o->
                                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(Sheet)
                                    .clickable(role=Role.Button){close();d.command{targetPeople(false);focusPiece(o.id)}}.padding(8.dp),
                                    verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(11.dp)){
                                    Sample(o.type,Modifier.size(64.dp))
                                    Column(Modifier.weight(1f)){
                                        Text(catalog.types.getValue(o.type).label+"  #"+o.key,style=Label)
                                        Text(o.finish.replaceFirstChar{it.uppercase()}+"    ·    ${o.turn*45}°",style=Tag,color=Muted)
                                    }
                                    Stamp(Mark.NEXT,20.dp)
                                }
                            }
                        }
                    }else LazyVerticalGrid(GridCells.Adaptive(114.dp),modifier=Modifier.weight(1f),
                        horizontalArrangement=Arrangement.spacedBy(8.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                        items(specs,key={it.type}){s->
                            Column(Modifier.clip(RoundedCornerShape(21.dp)).background(Sheet)
                                .clickable(role=Role.Button,onClickLabel="Add ${s.label}"){
                                    close();d.command{targetPeople(false);addPiece(s.type)}
                                }.padding(8.dp),
                                horizontalAlignment=Alignment.CenterHorizontally){
                                Sample(s.type,Modifier.fillMaxWidth().aspectRatio(1.29f))
                                Text(s.label,style=Tag,color=Ink,textAlign=TextAlign.Center)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun EditTools(d:Desk,full:Boolean){
    val active=d.selection
    val item=active.item
    val catalog=d.art.catalog
    val spec=item?.let{catalog.types.getValue(it.type)}
    var browse by remember{mutableStateOf(false)}
    var find by remember{mutableStateOf(false)}
    var reset by remember{mutableStateOf(false)}
    var more by remember{mutableStateOf(false)}
    var nudge by remember{mutableStateOf(false)}
    if(browse || find)Catalog(d,find){browse=false;find=false}
    if(reset)AlertDialog(onDismissRequest={reset=false},title={Text("Restore this room?")},
        text={Text("Return to the original furnishings on this floor and find seats for your friends. You can undo this change.")},
        confirmButton={TextButton(onClick={reset=false;d.arrange{layout(3)}}){Text("Restore")}},
        dismissButton={TextButton(onClick={reset=false}){Text("Cancel")}})
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
        Text("Arrange",style=Subhead,modifier=Modifier.weight(1f))
        Tool(Mark.UNDO,"Undo",enabled=active.canUndo,bg=Sheet){d.arrange{undo(false)}}
        Tool(Mark.UNDO,"Redo",Modifier.graphicsLayer{scaleX=-1f},enabled=active.canRedo,bg=Sheet){d.arrange{undo(true)}}
        Box{
            Tool(Mark.MORE,"Room options",bg=Sheet){more=true}
            DropdownMenu(expanded=more,onDismissRequest={more=false}){
                DropdownMenuItem(text={Text("Find a piece")},onClick={more=false;find=true})
                listOf("Focus time","Stand-up meeting","Wrap-up").forEachIndexed{i,name->
                    DropdownMenuItem(text={Text(name)},onClick={more=false;d.arrange{layout(i)}})
                }
                DropdownMenuItem(text={Text("Restore furniture")},onClick={more=false;reset=true})
            }
        }
        FilledTonalButton(onClick={d.edit(false)},contentPadding=PaddingValues(horizontal=14.dp)){Text("Done",style=Tag)}
    }
    Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)){
        Chip("Furniture",!active.people){d.command{targetPeople(false)}}
        Chip("Friends",active.people){d.command{targetPeople(true)}}
        Spacer(Modifier.weight(1f))
        if(item!=null || active.people){
            Tool(Mark.SEARCH,"Find furniture",bg=Sheet){find=true}
            Tool(Mark.PLUS,"Add furniture",bg=Moss,ink=Color.White){browse=true}
        }
    }
    if(active.people){
        Text(d.note.ifEmpty{"Drag a friend to any seat to swap places or drop them in a clear aisle."},style=Caption,color=Muted)
        if(d.selected.isNotBlank())Pill(d.name(d.selected),Mark.PIN,Mint)
    }else if(item!=null && spec!=null){
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
            Sample(item.type,Modifier.size(51.dp))
            Column(Modifier.weight(1f)){
                Text(spec.label,style=Label,color=Ink)
                Text(item.finish.replaceFirstChar{it.uppercase()}+"   ·   ${item.turn*45}°",style=Tag,color=Muted)
            }
            Tool(Mark.RESET,"Rotate 45 degrees",bg=Sheet){d.arrange{change(turn=1)}}
            TextButton(onClick={d.arrange{add(item.type,item.at,true)}},contentPadding=PaddingValues(horizontal=7.dp)){Text("Copy",style=Tag)}
            Tool(Mark.MINUS,"Remove piece",bg=Rose,ink=Brick){d.arrange{remove()}}
        }
        Row(Modifier.horizontalScroll(rememberScrollState())){
            catalog.finishes.forEach{(key,tint)->
                val chosen=key==item.finish
                Box(Modifier.size(48.dp).semantics{contentDescription=key;selected=chosen}.clip(CircleShape)
                    .clickable(role=Role.RadioButton){d.arrange{change(finish=key)}}.padding(4.dp)
                    .border(if(chosen)2.dp else 0.dp,if(chosen)Ink else Color.Transparent,CircleShape)
                    .padding(if(chosen)5.dp else 3.dp).background(Color(0xff000000L+tint.hex),CircleShape))
            }
        }
        if(spec.styles.isNotEmpty())Switcher(spec.styles,item.style){selected->d.arrange{change(style=selected)}}
        if(full || d.note!="")Text(d.note.ifBlank{"Drag the piece to move it. Floor mats can slide under furniture."},style=Caption,color=Muted)
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
            TextButton(onClick={nudge=!nudge}){Text(if(nudge)"Hide arrows" else "Nudge",style=Tag)}
            if(nudge)for(i in 0..3){
                val by=listOf(Point(-.25f,0f),Point(0f,-.25f),Point(.25f,0f),Point(0f,.25f))[i]
                Tool(Mark.BACK,listOf("Left","Up","Right","Down")[i],Modifier.rotate(i*90f),bg=Sheet){d.arrange{change(nudge=by)}}
            }
        }
    }else{
        Text(d.note.ifBlank{"Tap a piece to style it, or drag it across the room. Use the magnifier to reach anything hidden."},style=Caption,color=Muted)
        FoldButton("Add furniture",mark=Mark.PLUS){browse=true}
        FoldButton("Find a piece",mark=Mark.SEARCH,background=Sand){find=true}
    }
}

@Composable
fun Transfer(d:Desk){
    var importing by remember{mutableStateOf(false)}
    Paper{
        Text("Room layouts",style=Subhead)
        Text("Save all eight floors with furniture and friends. A web export includes only the five headquarters floors and skips Android-exclusive decorations. Career progress stays on this device.",style=Caption,color=Muted)
        FoldButton("Save all rooms",background=Mint,small=true){d.export(false)}
        Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
            FoldButton("Web export",Modifier.weight(1f),background=Sand,small=true){d.export(true)}
            FoldButton("Import layout",Modifier.weight(1f),background=Sand,small=true){importing=true}
        }
    }
    if(importing)AlertDialog(onDismissRequest={importing=false},title={Text("Import a layout?")},
        text={Text("A valid file replaces the rooms it contains. A single room replaces the loft. Save a copy of your current layout first if you’d like to keep it.")},
        confirmButton={TextButton(onClick={importing=false;d.importRooms()}){Text("Choose file")}},
        dismissButton={TextButton(onClick={importing=false}){Text("Cancel")}})
}
