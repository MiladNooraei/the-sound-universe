export type SearchArtist = { mbid:string; name:string };
export const normalizeArtistName=(value:string)=>value.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
export function findArtists<T extends SearchArtist>(artists:T[], query:string, limit=7):T[]{const term=normalizeArtistName(query.trim());return term?artists.filter(artist=>normalizeArtistName(artist.name).includes(term)).slice(0,limit):[];}
export function addFavorite<T extends SearchArtist>(favorites:T[], artist:T, limit=5):T[]{return favorites.length>=limit||favorites.some(item=>item.mbid===artist.mbid)?favorites:[...favorites,artist];}
