package office.monster

import kotlin.math.*
import kotlin.random.Random

/** Build from a solved position so a generated shift never demands a lucky move.
 * The RNG and puzzle version are local to a shift, independent of the stage clock. */
class Orders(val seed:Int, difficulty:Int) {
    private val difficulty=difficulty.coerceIn(0,9)
    private val random=Random(seed)
    fun make(mode:Trade):Puzzle = when(mode){
        Trade.BAKERY->cakes()
        Trade.ROUTE,Trade.BEAM->light(mode)
        Trade.CHARGE->switches()
        Trade.GROW->garden()
        Trade.STARS->melody()
        Trade.FREIGHT->parcels()
        Trade.REEF->shoal()
    }
    private fun switches():Puzzle {
        val n=3+difficulty/4
        val moves=List(n*n){it}.shuffled(random).take(2+difficulty)
        val cells=MutableList(n*n){1}
        for(i in moves)for(j in Compass.neighbors(i,n)+i)cells[j]=1-cells[j]
        if(cells.all{it==1})return switches()
        return Puzzle(Trade.CHARGE,n,Board(cells),moves,moves.size)
    }
    private fun melody():Puzzle {
        val n=if(difficulty<2)2 else 3
        val notes=ArrayList<Int>()
        for(i in 0 until 3+difficulty)notes+=List(n*n){it}.filter{it!=notes.lastOrNull()}.random(random)
        return Puzzle(Trade.STARS,n,Board(List(n*n){0},0),notes,notes.size)
    }

    private fun path(n:Int, length:Int, corner:Boolean):List<Int> {
        val visited=BooleanArray(n*n)
        val order=ArrayList<Int>()
        val last=n*n-1
        var budget=n*n*30
        fun step(pos:Int):Boolean {
            if(--budget<=0 || visited[pos])return false
            if(corner && pos==last && order.size+1<length)return false
            visited[pos]=true;order+=pos
            if(if(corner)pos==last else order.size==length)return true
            for(q in Compass.neighbors(pos,n).shuffled(random))if(step(q))return true
            visited[pos]=false;order.removeAt(order.lastIndex)
            return false
        }
        if(step(if(corner)0 else random.nextInt(n*n)))return order
        // A serpentine walk is a valid fallback when a very dense grid runs out of search time.
        val snake=List(n*n){i->i/n*n+if(i/n%2==0)i%n else n-1-i%n}
        if(!corner)return snake.take(length)
        if(n%2==1)return snake
        return snake.take(n*(n-1))+last
    }

    private fun garden():Puzzle {
        val n=3+(difficulty+1)/3
        val order=path(n, min(n*n,6+3*difficulty),false)
        val tiles=List(n*n){i->when(i){order.first()->2;in order->1;else->0}}
        return Puzzle(Trade.GROW,n,Board(tiles,order.first(),trail=listOf(order.first())),
            order.drop(1),order.size-1,order.last())
    }

    private fun light(mode:Trade):Puzzle {
        val optics=mode==Trade.BEAM
        val n=3+(difficulty+1)/3
        val last=n*n-1
        val route=path(n,min(n*n-2,2*n+difficulty),true)
        val links=listOf(3,5,6,9,10,12)
        val cells=MutableList(n*n){if(optics)listOf(0,0,-1,1,2).random(random) else links.random(random)}
        val turns=ArrayList<Int>()
        route.forEachIndexed{j,pos->
            val entry=if(j==0)Compass.W else Compass.dir(pos,route[j-1],n)
            val exit=if(pos==last)Compass.E else Compass.dir(pos,route[j+1],n)
            val ends=entry or exit
            if(ends !in listOf(5,10))turns+=pos
            cells[pos]=if(!optics)ends else when(ends){5,10->0;3,12->2;else->1}
        }
        val loose=if(optics)turns else route
        val count=min(loose.size,2+difficulty+(if(optics)0 else difficulty/2))
        val touch=loose.shuffled(random).take(count).toSet()
        val guide=ArrayList<Int>()
        for(i in route.filter{it in touch}){
            if(optics){cells[i]=3-cells[i];guide+=i}
            else{
                val period=if(cells[i]==5 || cells[i]==10)2 else 4
                val steps=if(difficulty<2)1 else random.nextInt(1,period)
                repeat(period-steps){cells[i]=Compass.right(cells[i])}
                repeat(steps){guide+=i}
            }
        }
        val anchors=if(optics)route.filter{it!=0 && it!=last && cells[it]==0}.shuffled(random).take(1+difficulty/3)
                    else route.filter{it !in touch}.shuffled(random).take(1+difficulty/3)
        val puzzle=Puzzle(mode,n,Board(cells),guide,guide.size,last,anchors.toSet())
        return if(puzzle.won(puzzle.start))light(mode) else puzzle
    }

    private fun cakes():Puzzle{
        val height=if(difficulty<4)3 else 4
        val flavors=2+(difficulty+1)/2
        val stacks=MutableList(flavors+2){i->if(i<flavors)List(height){i+1}.toMutableList() else mutableListOf()}
        val guide=ArrayList<Int>()
        val seen=mutableSetOf(stacks.toString())
        val count=3+difficulty*2
        for(j in 0 until count){
            val choices=stacks.indices.flatMap{i->
                val a=stacks[i]
                if(a.isEmpty() || a.size>1 && a.last()!=a[a.lastIndex-1])emptyList()
                else stacks.indices.mapNotNull{k->
                    val b=stacks[k]
                    if(i==k || b.size>=height || a.size==1 && b.isEmpty())null
                    else Triple(i,k,when{b.isNotEmpty() && b.last()!=a.last()->3;b.isEmpty()->2;else->1})
                }
            }.shuffled(random).sortedByDescending{it.third}
            for((source,dest) in choices){
                val a=stacks[source];val b=stacks[dest]
                b.add(a.removeAt(a.lastIndex))
                if(seen.add(stacks.toString())){
                    guide.add(0,source);guide.add(0,dest)
                    break
                }
                a.add(b.removeAt(b.lastIndex))
            }
        }
        val tiles=stacks.map{s->s.fold(0){value,layer->value*10+layer}}
        val puzzle=Puzzle(Trade.BAKERY,height,Board(tiles),guide,guide.size/2)
        return if(puzzle.won(puzzle.start))cakes() else puzzle
    }

    private fun parcels():Puzzle {
        val n=5+difficulty/5
        val count=1+(difficulty+1)/3
        val center=(n/2)*n+n/2
        var best:Puzzle?=null
        var score=0
        repeat(36){
            val floors=(0 until n*n).filter{it!=center}.shuffled(random)
            val docks=floors.take(count).toSet()
            val walls=floors.drop(count).take(1+difficulty/2)
            val tiles=MutableList(n*n){when(it){in docks->2;in walls->-1;else->0}}
            var pos=center
            val trace=ArrayList<Int>()
            val seen=mutableSetOf(pos to tiles.toList())
            for(step in 0 until 4+3*difficulty){
                val options=Compass.dirs.shuffled(random).mapNotNull{dir->
                    val next=Compass.next(pos,dir,n)
                    val box=Compass.next(pos,Compass.reverse(dir),n)
                    if(next<0 || tiles[next]!=0)null else Triple(next,box,box>=0 && tiles[box]==2)
                }.sortedByDescending{it.third}
                var moved=false
                for((next,box,pull) in options){
                    if(pull){tiles[box]=0;tiles[pos]=2}
                    if(seen.add(next to tiles.toList())){
                        trace.add(0,pos);pos=next;moved=true;break
                    }
                    if(pull){tiles[box]=2;tiles[pos]=0}
                }
                if(!moved)break
                val empty=docks.count{tiles[it]==0}
                if(empty==0)continue
                val rank=empty*100+step
                if(rank>score){
                    score=rank
                    best=Puzzle(Trade.FREIGHT,n,Board(tiles.toList(),pos),trace.toList(),trace.size+2,marks=docks)
                }
            }
        }
        return best?:Puzzle(Trade.FREIGHT,5,Board(List(25){if(it==12)2 else 0},11),listOf(12,13),2,marks=setOf(14))
    }

    private fun shoal():Puzzle{
        val n=4+difficulty/4
        val solution=List(n*n){if(random.nextFloat()<.53f)1 else 0}
        if(solution.sum() !in n..(n*n-n))return shoal()
        val rows=List(n){y->Puzzle.groups(solution.subList(y*n,(y+1)*n))}
        val columns=List(n){x->Puzzle.groups(List(n){y->solution[x+y*n]})}
        val givens=(solution.indices).filter{solution[it]==1}.shuffled(random).take(max(0,3-difficulty)).toMutableSet()
        // Keep only puzzles with a unique answer. Resolve ambiguity with a revealed fish.
        val lines=List(1 shl n){mask->List(n){if(mask and (1 shl it)==0)0 else 1}}
        val choices=rows.map{clue->lines.filter{Puzzle.groups(it)==clue}}
        val valid=columns.map{clue->lines.filter{Puzzle.groups(it)==clue}}
        val guess=IntArray(n*n)
        fun other(row:Int):Boolean {
            if(row==n)return guess.indices.any{guess[it]!=solution[it]}
            for(line in choices[row]){
                if(line.indices.any{line[it]==0 && row*n+it in givens})continue
                for(x in line.indices)guess[row*n+x]=line[x]
                if(line.indices.all{x->valid[x].any{col->(0..row).all{y->col[y]==guess[y*n+x]}}} && other(row+1))return true
            }
            return false
        }
        while(other(0))givens+=solution.indices.first{solution[it]==1 && guess[it]==0}
        val guide=solution.indices.filter{solution[it]==1 && it !in givens}
        if(guide.size<n)return shoal()
        return Puzzle(Trade.REEF,n,Board(List(n*n){if(it in givens)1 else 0}),guide,guide.size,marks=givens,rows=rows,columns=columns)
    }
}

