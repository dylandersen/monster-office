package office.monster

import kotlin.math.*
import kotlin.random.Random

/** Every job has an authored seed. Daily puzzles use the same rules and a date seed.
 * A trace of known legal actions is kept for accessible hints and regression tests.
 * Winning is always evaluated against the rules, never against a fixed answer key. */
enum class Trade(val title:String, val task:String, val instruction:String, val verb:String) {
    BAKERY("Cake counter", "Sort the layers",
        "Tap a tray, then an empty tray or a matching top layer. Fill a tray of each flavor.", "serve"),
    ROUTE("Pneumatic mail", "Connect the tubes",
        "Turn the brass pipes to send the letter from the green inlet to the gold outbox.", "send"),
    CHARGE("Repair bench", "Light every cell",
        "Press a cell to flip its light and the four next to it. A dot means the cell is on.", "power"),
    GROW("Bumble trail", "Visit every flower",
        "Move from the bee to a neighboring flower. Visit each one once and end at the hive.", "pollinate"),
    STARS("Night choir", "Echo the sky",
        "Watch the stars light up, then play them back in order. Use Replay to hear the pattern again.", "echo"),
    FREIGHT("Dockside parcels", "Park the parcels",
        "Tap next to the cart to move. Push boxes onto gold docks. You can push one at a time. Use Undo to get out of a corner.", "unload"),
    REEF("Tide census", "Find the shoal",
        "Numbers count groups of fish in each row and column, in order. Leave at least one empty square between groups. Mark empty water with a cross if it helps.", "survey"),
    BEAM("Lantern optics", "Guide the light",
        "Turn the mirrors to send the beam through every amber lens and out of the lighthouse. Dark rocks block the way.", "light")
}

data class Board(
    val tiles:List<Int>,
    val token:Int=-1,                 // tray, bee, cart, or number of correct notes
    val moves:Int=0,
    val slips:Int=0,
    val trail:List<Int> = emptyList(),
)

object Compass {
    const val N=1;const val E=2;const val S=4;const val W=8
    val dirs=listOf(N,E,S,W)
    fun reverse(d:Int)=((d shl 2) or (d ushr 2)) and 15
    fun right(d:Int)=((d shl 1) or (d ushr 3)) and 15
    fun next(pos:Int,d:Int,n:Int):Int = when(d){
        N->if(pos>=n)pos-n else -1
        E->if(pos%n<n-1)pos+1 else -1
        S->if(pos<n*(n-1))pos+n else -1
        W->if(pos%n>0)pos-1 else -1
        else->-1
    }
    fun neighbors(pos:Int,n:Int)=dirs.map{next(pos,it,n)}.filter{it>=0}
    fun dir(a:Int,b:Int,n:Int)=dirs.first{next(a,it,n)==b}
}

data class BeamTrace(val cells:List<Int>, val endDirection:Int, val connected:Boolean)
data class Puzzle(
    val mode:Trade, val n:Int, val start:Board, val guide:List<Int>,
    val par:Int, val target:Int=-1, val marks:Set<Int> = emptySet(),
    val rows:List<List<Int>> = emptyList(), val columns:List<List<Int>> = emptyList()
) {
    /** Traverse the actual connected part. Limit each oriented edge to one visit. */
    fun trace(board:Board):BeamTrace {
        val seen=HashSet<Int>()
        val cells=ArrayList<Int>()
        var at=0
        var d=Compass.E
        while(at>=0 && seen.add(at*16+d)){
            val tile=board.tiles[at]
            val incoming=Compass.reverse(d)
            if(mode==Trade.ROUTE){
                if(tile and incoming==0)break
                d=tile xor incoming
            }else{
                if(tile<0)break
                if(tile!=0)d=when(tile){
                    1->when(d){1->2;2->1;4->8;else->4}
                    else->when(d){1->8;8->1;4->2;else->4}
                }
            }
            cells+=at
            val next=Compass.next(at,d,n)
            if(next<0)return BeamTrace(cells,d,at==target && d==Compass.E && cells.containsAll(marks))
            at=next
        }
        return BeamTrace(cells,d,false)
    }
    fun row(board:Board,i:Int)=groups(board.tiles.subList(i*n,(i+1)*n))
    fun column(board:Board,i:Int)=groups(List(n){board.tiles[i+it*n]})
    fun won(board:Board):Boolean=when(mode){
        Trade.BAKERY -> board.tiles.all{it==0 || it.toString().length==n && it.toString().all{d->d==it.toString().first()}}
        Trade.ROUTE,Trade.BEAM->trace(board).connected
        Trade.CHARGE->board.tiles.all{it==1}
        Trade.GROW->board.token==target && board.tiles.none{it==1}
        Trade.STARS->board.token==guide.size
        Trade.FREIGHT->marks.all{board.tiles[it]==2}
        Trade.REEF->rows.indices.all{row(board,it)==rows[it] && column(board,it)==columns[it]}
    }

    /** With cross mode an input is encoded as size + cell, including in saved replays. */
    fun play(b:Board,input:Int):Board? {
        if(input<0 || input>=b.tiles.size*(if(mode==Trade.REEF)2 else 1) || won(b))return null
        val cells=b.tiles.toMutableList()
        val i=input%cells.size
        var token=b.token
        var trail=b.trail
        when(mode){
            Trade.ROUTE -> if(i in marks)return null else cells[i]=Compass.right(cells[i])
            Trade.BEAM -> if(cells[i]<1)return null else cells[i]=3-cells[i]
            Trade.CHARGE -> (Compass.neighbors(i,n)+i).forEach{cells[it]=1-cells[it]}
            Trade.GROW -> {
                if(cells[i]!=1 || i !in Compass.neighbors(token,n))return null
                if(i==target && cells.count{it==1}>1)return null
                cells[i]=2;token=i;trail=trail+i
            }
            Trade.STARS -> {
                if(i!=guide[token])return b.copy(token=0,slips=b.slips+1,trail=emptyList())
                token++;trail=trail+i
            }
            Trade.FREIGHT -> {
                if(i !in Compass.neighbors(token,n) || cells[i]<0)return null
                if(cells[i]==2){
                    val dest=Compass.next(i,Compass.dir(token,i,n),n)
                    if(dest<0 || cells[dest]!=0)return null
                    cells[dest]=2;cells[i]=0
                }
                token=i
            }
            Trade.BAKERY -> {
                if(token<0)return if(cells[i]>0)b.copy(token=i) else null
                if(token==i)return b.copy(token=-1)
                val top=cells[token]%10
                if((cells[i]!=0 && cells[i]%10!=top) || cells[i].toString().length>=n)
                    return if(cells[i]>0)b.copy(token=i) else null
                cells[token]/=10;cells[i]=cells[i]*10+top
                token=-1
            }
            Trade.REEF -> {
                if(i in marks)return null
                val kind=if(input>=cells.size)2 else 1
                cells[i]=if(cells[i]==kind)0 else kind
            }
        }
        return b.copy(tiles=cells,token=token,moves=b.moves+1,trail=trail)
    }

    fun stars(b:Board,hints:Int,bonus:Int):Int{
        if(!won(b))return 0
        val over=b.moves-par-bonus
        return when {
            hints==0 && b.slips==0 && over<=0->3
            hints<=2 && b.slips<=2 && over<=max(3,par/2)->2
            else->1
        }
    }
    fun hint(b:Board):Int? {
        if(won(b))return null
        if(mode==Trade.STARS)return guide.getOrNull(b.token)
        if(mode==Trade.REEF)return b.tiles.indices.firstOrNull{(b.tiles[it]==1)!=(it in guide || it in marks)}
        if(mode==Trade.CHARGE || mode==Trade.ROUTE || mode==Trade.BEAM){
            var wanted=start
            for(i in guide)wanted=play(wanted,i)?:break
            if(mode==Trade.CHARGE){
                // Lights are commutative. The state is enough to solve a fresh board
                // by trying the first row and then chasing every dark cell downward.
                for(mask in 0 until (1 shl n)){
                    var board=b
                    var first:Int?=null
                    for(i in b.tiles.indices)if(if(i<n)mask and (1 shl i)!=0 else board.tiles[i-n]==0){
                        if(first==null)first=i
                        board=play(board,i)?:break
                    }
                    if(won(board))return first
                }
            }
            return (guide+b.tiles.indices).firstOrNull{wanted.tiles[it]!=b.tiles[it]}
        }
        fun same(a:Board)=a.tiles==b.tiles && a.token==b.token
        var sample=start
        for(i in guide){
            if(same(sample))return i
            if(mode==Trade.BAKERY && b.token>=0 && sample.token==-1 && sample.tiles==b.tiles && i!=b.token)return b.token
            sample=play(sample,i)?:break
        }
        return null // undo to the most recent point along the guide
    }

    companion object {
        fun groups(line:List<Int>):List<Int>{
            val runs=ArrayList<Int>()
            var run=0
            for(v in line){
                if(v==1)run++
                else if(run>0){runs.add(run);run=0}
            }
            if(run>0)runs.add(run)
            if(runs.isEmpty())runs.add(0)
            return runs
        }
    }
}

