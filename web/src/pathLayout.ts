/** Illustrative positions for a path; they do not represent measured artist similarity. */
export function pathPositions(count: number): [number,number,number][] {
  return Array.from({length:count}, (_, i) => [(i-(count-1)/2)*2.5, Math.sin(i*1.45)*.68, Math.cos(i*.9)*.7]);
}
export function pathFrame(points: [number,number,number][], aspect: number, fov: number) {
  const min=[0,1,2].map(i=>Math.min(...points.map(p=>p[i]))), max=[0,1,2].map(i=>Math.max(...points.map(p=>p[i])));
  const center=min.map((v,i)=>(v+max[i])/2) as [number,number,number];
  const size=min.map((v,i)=>max[i]-v);
  const half=Math.max((size[1]/2+1.8)*1.15,(size[0]/2+2.2)*1.15/Math.max(aspect,.01));
  const distance=half/Math.tan(fov*Math.PI/360)+size[2]/2+1;
  return {center,distance};
}
