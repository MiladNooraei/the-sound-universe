export type SharedPath = { artist_mbid:string; from_seed_edge_ids:number[]; to_candidate_edge_ids:number[] };
export type Recommendation = { artist_mbid:string; score:number; genre_score:number|null; network_score:number|null; shared_specific_genres:string[]; shared_broad_genres:string[]; direct_edge_ids:number[]; shared_connections:SharedPath[]; confidence:string };
export type FavoriteRecommendations = { id:string; rows:Recommendation[] };
export type Support = { favoriteId:string; rank:number; row:Recommendation };
export type RankedRecommendation = { id:string; score:number; supports:Support[] };
/** Retain only genre identifiers and graph evidence that resolve in the frozen indexes. */
export function validateRecommendation(row:Recommendation,favoriteId:string,edgeById:Map<number,{a:string;b:string}>,genreIds:Set<string>,artistIds:Set<string>):Recommendation {
 const between=(id:number,a:string,b:string)=>{const edge=edgeById.get(id);return !!edge&&((edge.a===a&&edge.b===b)||(edge.a===b&&edge.b===a));};
 return {...row,shared_specific_genres:row.shared_specific_genres.filter(id=>genreIds.has(id)),direct_edge_ids:row.direct_edge_ids.filter(id=>between(id,favoriteId,row.artist_mbid)),shared_connections:row.shared_connections.map(path=>({...path,from_seed_edge_ids:path.from_seed_edge_ids.filter(id=>between(id,favoriteId,path.artist_mbid)),to_candidate_edge_ids:path.to_candidate_edge_ids.filter(id=>between(id,row.artist_mbid,path.artist_mbid))})).filter(path=>artistIds.has(path.artist_mbid)&&path.from_seed_edge_ids.length>0&&path.to_candidate_edge_ids.length>0)};
}
/** Reciprocal rank fusion of precomputed refined lists; no scores are imputed. */
export function rankRecommendations(lists:FavoriteRecommendations[], allFavoriteIds:string[], names:Map<string,string>, limit=6):RankedRecommendation[] {
 const selected=new Set(allFavoriteIds), byCandidate=new Map<string,RankedRecommendation>();
 const processed=new Set<string>();
 for(const list of lists){if(!selected.has(list.id)||processed.has(list.id))continue;processed.add(list.id);const seen=new Set<string>();list.rows.forEach((row,index)=>{const id=row.artist_mbid;if(selected.has(id)||seen.has(id)||!names.has(id))return;seen.add(id);const specific=row.genre_score!==null&&row.genre_score>0&&row.shared_specific_genres.length>0;const network=row.network_score!==null&&row.network_score>0&&(row.direct_edge_ids.length>0||row.shared_connections.some(path=>path.from_seed_edge_ids.length>0&&path.to_candidate_edge_ids.length>0));if(!specific&&!network)return;const entry=byCandidate.get(id)||{id,score:0,supports:[]};entry.score+=1/(10+index+1);entry.supports.push({favoriteId:list.id,rank:index+1,row});byCandidate.set(id,entry);});}
 for(const entry of byCandidate.values()){entry.supports.sort((a,b)=>a.favoriteId.localeCompare(b.favoriteId));entry.score=entry.supports.reduce((sum,support)=>sum+1/(10+support.rank),0);}
 return [...byCandidate.values()].sort((a,b)=>b.score-a.score||(names.get(a.id)||'').localeCompare(names.get(b.id)||'','en',{sensitivity:'base'})||a.id.localeCompare(b.id)).slice(0,limit);
}
