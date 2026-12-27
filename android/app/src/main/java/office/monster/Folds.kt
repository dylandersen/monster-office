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

import androidx.window.layout.FoldingFeature

data class Fold(val wide:Boolean=false, val table:Boolean=false, val side:Dp=0.dp, val below:Dp=0.dp,
                val gutter:Dp=0.dp, val split:Boolean=false) {
    val double get()=wide || table
}

@Composable
fun BoxWithConstraintsScope.panels(hinge:FoldingFeature?):Fold {
    val density=LocalDensity.current
    val book=hinge?.orientation==FoldingFeature.Orientation.VERTICAL
    val flat=hinge?.orientation==FoldingFeature.Orientation.HORIZONTAL
    val crease=with(density){(if(book)hinge.bounds.width() else if(flat)hinge.bounds.height() else 0).toDp()}
    val gap=if(hinge==null)0.dp else crease+16.dp
    val wide=book || (!flat && (maxWidth>=720.dp || maxHeight<510.dp && maxWidth>=580.dp))
    val side=when{
        book->(maxWidth-gap)*.5f
        maxWidth>=1230.dp->465.dp
        maxWidth>=970.dp->412.dp
        else->(maxWidth*.46f).coerceAtLeast(minOf(maxWidth*.55f,334.dp))
    }
    return Fold(wide,flat,side,(maxHeight-gap)*.5f,gap,hinge!=null)
}

@Composable
fun Split(fold:Fold,first:@Composable ()->Unit,second:@Composable ()->Unit){
    if(fold.table){
        Column(Modifier.fillMaxSize()){
            Box(Modifier.weight(1f).fillMaxWidth()){first()}
            Spacer(Modifier.height(fold.gutter))
            Box(Modifier.height(fold.below).fillMaxWidth()){second()}
        }
    }else{
        Row(Modifier.fillMaxSize()){
            Box(Modifier.weight(1f).fillMaxHeight()){first()}
            Spacer(Modifier.width(fold.gutter))
            Box(Modifier.width(fold.side).fillMaxHeight()){second()}
        }
    }
}
