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

import android.graphics.Bitmap
import androidx.core.graphics.createBitmap
import java.nio.ByteBuffer
import androidx.compose.ui.graphics.Color.Companion.White
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState

val Ink=Color(0xff183e38)
val Moss=Color(0xff176253)
val Sea=Color(0xff63cbb6)
val Mint=Color(0xffd3efdb)
val Lime=Color(0xffd6ee8e)
val Muted=Color(0xff49655e)
val Cream=Color(0xfffffaeb)
val Sheet=Color(0xfffffdf5)
val Sand=Color(0xfff2ecda)
val Honey=Color(0xffffc757)
val Toffee=Color(0xffa35418)
val Coral=Color(0xfff07861)
val Brick=Color(0xff993c37)
val Rose=Color(0xffffe0d5)

private val displayFont=FontFamily(Font(R.font.bricolage,FontWeight.Bold))
val letterFont=FontFamily(Font(R.font.dm_sans),Font(R.font.dm_bold,FontWeight.Bold))
private fun style(size:Int,height:Int,strong:Boolean=false,display:Boolean=false,tracking:Float=0f)=TextStyle(
    fontFamily=if(display)displayFont else letterFont,fontSize=size.sp,lineHeight=height.sp,
    fontWeight=if(strong||display)FontWeight.Bold else FontWeight.Normal,letterSpacing=tracking.sp
)
val Poster=style(36,39,display=true,tracking=-.85f)
val Head=style(27,30,display=true,tracking=-.55f)
val Subhead=style(21,24,display=true,tracking=-.25f)
val Reading=style(16,23)
val Caption=style(14,19)
val Tag=style(13,17,true)
val Tiny=style(11,14,true,tracking=.85f)
val Label=style(16,20,true)
val Palette=lightColorScheme(
    primary=Moss,onPrimary=White,primaryContainer=Lime,onPrimaryContainer=Ink,
    secondary=Ink,onSecondary=Cream,secondaryContainer=Mint,onSecondaryContainer=Ink,
    tertiary=Brick,tertiaryContainer=Rose,onTertiaryContainer=Brick,
    background=Cream,onBackground=Ink,surface=Cream,surfaceContainer=Sand,
    surfaceContainerHigh=Sheet,surfaceContainerHighest=Sand,surfaceContainerLow=Cream,
    onSurface=Ink,onSurfaceVariant=Muted,outline=Muted,outlineVariant=Color(0xffdfdec9)
)
private val Type=Typography(
    headlineLarge=Poster,headlineMedium=Head,headlineSmall=Subhead,titleLarge=Subhead,titleMedium=Label,titleSmall=Tag,
    labelLarge=Label,labelMedium=Tag,labelSmall=Tiny,bodyLarge=Reading,bodyMedium=Caption,bodySmall=Tag
)
val LocalQuiet=staticCompositionLocalOf{false}

@Composable
fun PostTheme(reduced:Boolean,content:@Composable ()->Unit){
    CompositionLocalProvider(LocalQuiet provides reduced){
        MaterialTheme(colorScheme=Palette,typography=Type,motionScheme=MotionScheme.expressive()){content()}
    }
}

@Composable
fun FoldButton(label:String,modifier:Modifier=Modifier,mark:Mark?=null,background:Color=Moss,
               ink:Color=if(background==Moss||background==Ink)White else Ink,enabled:Boolean=true,small:Boolean=false,
               onClick:()->Unit){
    val interaction=remember{MutableInteractionSource()}
    val pressed by interaction.collectIsPressedAsState()
    val round by animateDpAsState(if(pressed)11.dp else if(small)18.dp else 28.dp,
        if(LocalQuiet.current)snap() else MaterialTheme.motionScheme.fastSpatialSpec())
    val shape=RoundedCornerShape(round)
    val depth=if(!enabled || pressed)0.dp else if(small)2.dp else 3.dp
    val fill=if(enabled)background else Sand
    val text=if(enabled)ink else Muted.copy(.74f)
    val shade=lerp(fill,Ink,if(background==Moss || background==Ink).58f else .21f)
    Box(modifier.heightIn(min=48.dp).clip(shape).background(shade)){
        Row(Modifier.fillMaxWidth().defaultMinSize(minHeight=if(small)48.dp else 55.dp)
            .clickable(interactionSource=interaction,indication=ripple(color=ink),enabled=enabled,role=Role.Button,onClick=onClick)
            .padding(top=if(pressed && enabled)2.dp else 0.dp,bottom=depth)
            .clip(shape).background(fill)
            .padding(horizontal=if(small)9.dp else 15.dp,vertical=if(small)8.dp else 13.dp),
            verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center){
            if(mark!=null){
                Stamp(mark,if(small)18.dp else 22.dp,text)
                Spacer(Modifier.width(6.dp))
            }
            Text(label,style=if(small)Tag else Label,color=text,textAlign=TextAlign.Center)
        }
    }
}

@Composable
fun Tool(mark:Mark,label:String,modifier:Modifier=Modifier,bg:Color=Sand,ink:Color=Ink,enabled:Boolean=true,click:()->Unit){
    IconButton(onClick=click,enabled=enabled,modifier=modifier.size(48.dp).semantics{contentDescription=label},
        colors=IconButtonDefaults.iconButtonColors(containerColor=bg,contentColor=ink)){
        Stamp(mark,23.dp,if(enabled)ink else Muted.copy(.45f))
    }
}

@Composable
fun Marker(text:String,ink:Color=Muted){
    Text(text.uppercase(),style=Tiny,color=ink)
}

@Composable
fun Pill(text:String,mark:Mark?=null,bg:Color=Sand,ink:Color=Ink,painted:Boolean=false){
    Row(Modifier.background(bg,CircleShape).padding(start=if(mark==null)11.dp else 6.dp,end=11.dp,top=6.dp,bottom=6.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(5.dp)){
        if(mark!=null)Stamp(mark,19.dp,ink,painted=painted)
        Text(text,style=Tag,color=ink)
    }
}

@Composable
fun Wallet(d:Desk)=Row(Modifier.background(Sand,CircleShape).padding(start=6.dp,end=11.dp,top=5.dp,bottom=5.dp)
    .clearAndSetSemantics{contentDescription="${d.balance} buttons"},
    verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)){
    Stamp(Mark.COIN,23.dp,painted=true)
    Text("${d.balance}",style=Label,color=Ink)
}

@Composable
fun Bar(value:Int,max:Int,modifier:Modifier=Modifier,fill:Color=Moss,base:Color=Sand,height:Dp=8.dp){
    val fraction=((value.toFloat()/max.coerceAtLeast(1)).coerceIn(0f,1f))
    val shown by animateFloatAsState(fraction,if(LocalQuiet.current)snap() else tween(430))
    Box(modifier.fillMaxWidth().height(height).clip(CircleShape).background(base).progressSemantics(fraction)){
        Box(Modifier.fillMaxWidth(shown).fillMaxHeight().background(fill,CircleShape))
    }
}

@Composable
fun FiveHearts(d:Desk,id:String,size:Dp=19.dp){
    val full=d.book.hearts(id)
    Row(Modifier.clearAndSetSemantics{contentDescription="$full of 5 hearts"},horizontalArrangement=Arrangement.spacedBy(2.dp)){
        repeat(5){Stamp(Mark.HEART,size,if(it<full)Coral else Color(0xffdddaca),painted=it<full)}
    }
}

@Composable
fun Rating(stars:Int,size:Dp=21.dp){
    Row(Modifier.clearAndSetSemantics{contentDescription="$stars of 3 stars"},verticalAlignment=Alignment.CenterVertically){
        repeat(3){Stamp(Mark.STAR,size,Color(0xffdadac4),painted=it<stars)}
    }
}

private val portraits=android.util.LruCache<String,ImageBitmap>(64)
@Composable
fun Face(id:String,size:Dp=56.dp,bg:Color=Sand,modifier:Modifier=Modifier,description:String?=null){
    val assets=LocalContext.current.assets
    val image=remember(id){
        portraits.get(id)?:createBitmap(168,168,Bitmap.Config.ARGB_8888).apply{
            copyPixelsFromBuffer(ByteBuffer.wrap(assets.open("$id.rgba").use{it.readBytes()}))
        }.asImageBitmap().also{portraits.put(id,it)}
    }
    Image(image,description,modifier.size(size).background(bg,RoundedCornerShape(37)).padding(size*.065f))
}

@Composable
fun Chip(label:String,active:Boolean,mark:Mark?=null,enabled:Boolean=true,click:()->Unit){
    val motion=MaterialTheme.motionScheme
    val round by animateDpAsState(if(active)24.dp else 13.dp,if(LocalQuiet.current)snap() else motion.fastSpatialSpec())
    val fill by animateColorAsState(if(active)Moss else Sand,if(LocalQuiet.current)snap() else motion.fastEffectsSpec())
    val ink=if(!enabled)Muted.copy(.65f) else if(active)White else Ink
    Row(Modifier.heightIn(min=48.dp).semantics{selected=active}.clip(RoundedCornerShape(round))
        .clickable(enabled=enabled,role=Role.Tab,onClick=click)
        .padding(vertical=4.dp).background(fill,RoundedCornerShape(round)).padding(horizontal=15.dp,vertical=10.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(5.dp)){
        if(mark!=null)Stamp(mark,18.dp,ink)
        Text(label,style=Tag,color=ink)
    }
}

@Composable
fun Switcher(labels:List<String>,current:Int,choose:(Int)->Unit){
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(5.dp)){
        labels.forEachIndexed{i,label->Chip(label,current==i){choose(i)}}
    }
}

@Composable
fun Paper(modifier:Modifier=Modifier,fill:Color=Sheet,pad:Dp=17.dp,onClick:(()->Unit)?=null,
          content:@Composable ColumnScope.()->Unit){
    val shape=RoundedCornerShape(24.dp)
    Column(modifier.fillMaxWidth().clip(shape).background(fill)
        .then(if(onClick==null)Modifier else Modifier.clickable(role=Role.Button,onClick=onClick))
        .padding(pad),verticalArrangement=Arrangement.spacedBy(9.dp),content=content)
}

@Composable
fun PageTop(d:Desk,title:String,back:()->Unit={d.back()},showBalance:Boolean=true,
            extra:(@Composable ()->Unit)?=null){
    Row(Modifier.fillMaxWidth().padding(start=8.dp,end=15.dp,top=7.dp,bottom=7.dp),
        horizontalArrangement=Arrangement.spacedBy(8.dp),verticalAlignment=Alignment.CenterVertically){
        Tool(Mark.BACK,"Back",click=back)
        Text(title,style=Head,modifier=Modifier.weight(1f).semantics{heading()},color=Ink)
        if(showBalance)Wallet(d)
        extra?.invoke()
    }
}

@Composable
fun PageSheet(d:Desk,title:String,wallet:Boolean=true,extra:(@Composable ()->Unit)?=null,
              dock:(@Composable ()->Unit)?=null,content:@Composable ColumnScope.()->Unit){
    Column(Modifier.fillMaxSize().background(Cream)){
        PageTop(d,title,showBalance=wallet,extra=extra)
        Column(Modifier.fillMaxWidth().weight(1f).verticalScroll(rememberScrollState())
            .padding(start=17.dp,end=17.dp,top=7.dp,bottom=18.dp),verticalArrangement=Arrangement.spacedBy(12.dp),content=content)
        if(dock!=null)Box(Modifier.fillMaxWidth().padding(horizontal=17.dp,vertical=10.dp)){dock()}
    }
}

/** Perforations are cut from the outline so the scene stays visible through them. */
@Composable
fun AirMail(modifier:Modifier=Modifier){
    Canvas(modifier.fillMaxWidth().height(7.dp)){
        val width=20.dp.toPx()
        val h=size.height
        repeat(ceil(size.width/width).toInt()+1){i->
            val x=i*width
            drawPath(Path().apply{moveTo(x-h,h);lineTo(x,0f);lineTo(x+width*.61f,0f);lineTo(x+width*.61f-h,h);close()},
                if(i%2==0)Coral else Sea)
        }
    }
}
