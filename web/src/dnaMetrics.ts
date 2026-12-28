export type DnaEdge = { id:number; a:string; b:string; type:string };
export type SetComparison = { shared:string[]; onlyA:string[]; onlyB:string[]; similarity:number|null; comparable:boolean };
/** Jaccard similarity is unavailable if either set has no observed values. */
export function compareSets(a:Iterable<string>, b:Iterable<string>):SetComparison {
 const left=new Set(a),right=new Set(b),shared=[...left].filter(x=>right.has(x));
 const comparable=left.size>0&&right.size>0; const union=new Set([...left,...right]);
 return {shared,onlyA:comparable?[...left].filter(x=>!right.has(x)):[],onlyB:comparable?[...right].filter(x=>!left.has(x)):[],similarity:comparable?shared.length/union.size:null,comparable};
}
/** Compare distinct observed neighbors, excluding the two selected artists from each other's sets. */
export function compareNeighbors(first:string,second:string,edges:DnaEdge[]):SetComparison {
 const left=new Set<string>(),right=new Set<string>(); let observedA=false,observedB=false;
 for(const edge of edges){if(edge.a===first||edge.b===first){observedA=true;const n=edge.a===first?edge.b:edge.a;if(n!==second&&n!==first)left.add(n);}if(edge.a===second||edge.b===second){observedB=true;const n=edge.a===second?edge.b:edge.a;if(n!==first&&n!==second)right.add(n);}}
 const shared=[...left].filter(x=>right.has(x)),union=new Set([...left,...right]); const comparable=observedA&&observedB&&left.size>0&&right.size>0;
 return {shared,onlyA:comparable?[...left].filter(x=>!right.has(x)):[],onlyB:comparable?[...right].filter(x=>!left.has(x)):[],similarity:comparable?shared.length/union.size:null,comparable};
}
