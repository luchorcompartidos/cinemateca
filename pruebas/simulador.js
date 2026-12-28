// Corre apps-script/Codigo.gs de verdad contra un TMDB inventado (los ids y votos son de prueba) y sirve la app.
const fs=require("fs"),vm=require("vm"),http=require("http"),path=require("path"),raiz=path.join(__dirname,"..");
const M=(id,n,a,o={})=>({id,runtime:o.d||0,title:n,original_title:o.o||n,release_date:a+"-01-01",poster_path:o.f===undefined?"/p.jpg":o.f,genre_ids:o.g||[80,18],vote_count:o.v??900,vote_average:7.5,media_type:"movie"});
const T=(id,n,a,o={})=>({id,name:n,original_name:o.o||n,first_air_date:a+"-01-01",poster_path:o.f===undefined?"/p.jpg":o.f,genre_ids:o.g||[80,18],vote_count:o.v??900,vote_average:8.4,media_type:"tv"});
const BB=T(1396,"Breaking Bad",2008),BCS=T(60059,"Better Call Saul",2015),PLU=T(225171,"Pluribus",2025,{g:[18,10765]}),MAL=T(2004,"Malcolm",2000,{o:"Malcolm in the Middle",g:[35]}),OZ=T(69740,"Ozark",2017),SOP=T(1398,"Los Soprano",1999,{o:"The Sopranos"}),TALK=T(9001,"Late Show",2015,{g:[10767]});
const CAM=M(559969,"El Camino: Una película de Breaking Bad",2019,{o:"El Camino: A Breaking Bad Movie"}),SIC=M(273481,"Sicario",2015),DRV=M(64690,"Drive",2011),MAT=M(603,"Matrix",1999,{o:"The Matrix",g:[28,878]}),MAT2=M(604,"Matrix recargado",2003,{g:[28,878]});
// Mismo autor con pocos votos, corto, ficha sin póster, y una película que se llama igual que una serie de la planilla
const POCO=M(7001,"Obra poco vista",1999,{v:3,g:[35]}),CORTO=M(7002,"Corto del autor",1990,{v:15,g:[35]}),CORTO2=M(7006,"Corto sin etiqueta",1991,{v:12,g:[35],d:12}),LARGA=M(7007,"Larga etiquetada",1992,{v:11,g:[35],d:95}),AJENA=T(7008,"Serie ajena",2001,{v:500,g:[35]}),VACIA=M(7003,"Ficha sin póster",1998,{v:2,f:null}),IGUAL=M(7004,"Better Call Saul",2015,{v:40,g:[99]}),FUTURA=M(7005,"Obra sin estrenar",2099,{v:0});
// Un director con 60 obras, para comprobar que queda lugar para las de otros
const OBRAS=Array.from({length:60},(_,i)=>M(8000+i,"Obra "+(i+1),1950+i,{v:600-i,g:[28]})),OTRAS=Array.from({length:20},(_,i)=>M(8100+i,"Otra "+(i+1),2000+i,{g:[28]}));
// Solo se llega a PENAL buscando la palabra: los rellenos tienen más votos y ocupan los 20 lugares de la búsqueda por tema
const PENAL=M(7010,"Penal de Albuquerque",2005,{v:40}),RELLENO=Array.from({length:20},(_,i)=>M(8200+i,"Relleno "+(i+1),2000,{v:800}));
const S={7003:"",7001:"",1398:"Un jefe que ya estuvo en la cárcel arma un plan y va a terapia."};
const UNTEMA=M(7011,"Motín en Santa Fe",2001,{v:30}),AJENO=M(7012,"Fuga en otra parte",1994,{v:5000});
// Con el séptimo del elenco, que solo se consulta si se lo nombra, y sin nada más en común
const SUYA=M(7013,"Comedia del séptimo",2003,{v:90,g:[35]});
const todos=[BB,BCS,PLU,MAL,OZ,SOP,CAM,SIC,DRV,MAT,MAT2,TALK,POCO,CORTO,CORTO2,LARGA,AJENA,VACIA,IGUAL,FUTURA,...OBRAS,...OTRAS,PENAL,UNTEMA,AJENO,SUYA,...RELLENO];
const KW={1396:[[1,"drug cartel"],[2,"new mexico"],[3,"anti hero"],[9,"aftercreditsstinger"]],60059:[[4,"lawyer"],[1,"drug cartel"],[2,"new mexico"]],559969:[[2,"new mexico"],[9,"aftercreditsstinger"]],273481:[[1,"drug cartel"],[2,"new mexico"],[10,"prison escape"]],7010:[[10,"prison escape"],[2,"new mexico"],[3,"anti hero"]],7011:[[10,"prison escape"],[2,"new mexico"]],7012:[[10,"prison escape"]],69740:[[5,"money laundering"],[1,"drug cartel"],[3,"anti hero"]],1398:[[6,"mafia"],[3,"anti hero"]],7002:[[263548,"short film"]],7007:[[263548,"short film"]]};
RELLENO.forEach(x=>{KW[x.id]=[[2,"new mexico"]];});
const W={1396:["Netflix"],60059:["Netflix"],225171:["Apple TV+"],69740:["Netflix"],1398:["HBO Max"]};
const G=[67,"Vince Gilligan"],GO=[68,"Peter Gould"],CR=[17419,"Bryan Cranston"],PA=[84497,"Aaron Paul"],OD=[59410,"Bob Odenkirk"],SE=[1215572,"Rhea Seehorn"],GE=[4808,"Giancarlo Esposito"],EM=[5081,"Emily Blunt","Kate Macer"];
const D={1396:{created_by:[{id:67,name:G[1]}],cast:[CR,PA,OD,[901,"Actor Cuatro"],[902,"Actor Cinco"],[903,"Actor Seis"],[904,"Actor Siete"],GE],crew:[]},225171:{created_by:[{id:67,name:G[1]}],cast:[SE,[905,"Karolina Wydra"]],crew:[{id:67,name:G[1],jobs:[{job:"Writer",episode_count:2}]}]},273481:{cast:[EM],crew:[{id:906,name:"Denis Villeneuve",job:"Director"}]},60059:{created_by:[{id:67,name:G[1]},{id:68,name:GO[1]}],cast:[OD,[...SE,"Kim Wexler"]],crew:[]},603:{belongs_to_collection:{id:2344,name:"Matrix - Colección"},cast:[[6384,"Keanu Reeves"]],crew:[{id:9340,name:"Lana Wachowski",job:"Director"}]}};
const cr=(x,r)=>({...x,...r});
const P={67:{cast:[],crew:[cr(BB,{job:"Creator",episode_count:62}),cr(BCS,{job:"Creator",episode_count:63}),cr(PLU,{job:"Director",episode_count:3}),cr(PLU,{job:"Writer",episode_count:4}),cr(PLU,{job:"Creator",episode_count:9}),cr(CAM,{job:"Writer"}),cr(CAM,{job:"Director"}),cr(AJENA,{job:"Director",episode_count:4}),...[POCO,CORTO,CORTO2,LARGA,VACIA,IGUAL,FUTURA].map(x=>cr(x,{job:"Director"}))]},
 68:{cast:[],crew:[cr(BCS,{job:"Creator",episode_count:63}),cr(BB,{job:"Writer",episode_count:10})]},
 17419:{cast:[cr(BB,{character:"Walter White",episode_count:62}),cr(MAL,{character:"Hal",episode_count:151}),cr(DRV,{character:"Shannon"}),cr(CAM,{character:"Walter White"}),cr(TALK,{character:"Self",episode_count:20})],crew:[]},
 84497:{cast:[cr(BB,{character:"Jesse",episode_count:62}),cr(CAM,{character:"Jesse"})],crew:[]},59410:{cast:[cr(BB,{character:"Saul",episode_count:43}),cr(BCS,{character:"Jimmy",episode_count:63})],crew:[]},
 1215572:{cast:[cr(BCS,{character:"Kim",episode_count:61}),cr(PLU,{character:"Carol Sturka",episode_count:9})],crew:[]},4808:{cast:[cr(BB,{character:"Gus Fring",episode_count:26}),cr(SUYA,{character:"Tito <b>"})],crew:[]},5081:{cast:[cr(SIC,{character:"Kate Macer"}),cr(UNTEMA,{character:"Ana (voice)"}),cr(DRV,{character:"Otra"})],crew:[]},6384:{cast:[cr(MAT2,{character:"Neo"})],crew:[]},9340:{cast:[],crew:[MAT2,...OBRAS].map(x=>cr(x,{job:"Director"}))}};
const sinTipo=x=>{const{media_type,...y}=x;return y;};
let llamadas=0,falla429=1;
function tmdb(url,h){
  llamadas++; const u=new URL(url),r=u.pathname.slice(2),q=u.searchParams;
  if(q.get("api_key")!=="0123456789abcdef0123456789abcdef"&&h.Authorization!=="Bearer "+"x".repeat(200))return[401,{}];
  if(r==="/configuration")return[200,{}];
  if(r==="/search/multi"){const t=q.get("query").toLowerCase();return[200,{results:[{id:1,name:"Alguien",media_type:"person"},...todos.filter(x=>((x.title||x.name)+(x.original_title||x.original_name)).toLowerCase().includes(t))]}];}
  let m;
  if(m=r.match(/^\/person\/(\d+)\/combined_credits$/)){ if(m[1]==="67"&&falla429-->0)return[429,{}]; return P[m[1]]?[200,P[m[1]]]:[404,{}]; }
  if(r==="/collection/2344")return[200,{name:"Matrix - Colección",parts:[MAT,MAT2]}];
  if(m=r.match(/^\/discover\/(movie|tv)$/)){const k=q.get("with_keywords").split("|").map(Number);return[200,{results:todos.filter(x=>(x.media_type===m[1])&&(KW[x.id]||[]).some(y=>k.includes(y[0]))).sort((a,b)=>b.vote_count-a.vote_count).slice(0,20).map(sinTipo)}];}
  if(m=r.match(/^\/(movie|tv)\/(\d+)$/)){
    const x=todos.find(y=>y.media_type===m[1]&&y.id==m[2]);if(!x)return[404,{}];
    const d=D[x.id]||{},k=(KW[x.id]||[]).map(([id,name])=>({id,name})),{genre_ids,...b}=sinTipo(x);
    const c={cast:(d.cast||[]).map(([id,name,character])=>({id,name,character})),crew:d.crew||[]};
    const rec={1396:[BCS,OZ,SOP],60059:[BB,OZ],603:[MAT2,...OTRAS]}[x.id]||[];
    return[200,{...b,overview:S[x.id]??"Sinopsis de prueba <b>x</b>.",genres:genre_ids.map(id=>({id,name:"Género "+id})),keywords:m[1]==="tv"?{results:k}:{keywords:k},created_by:d.created_by||[],belongs_to_collection:d.belongs_to_collection||null,
      credits:m[1]==="movie"?c:undefined,aggregate_credits:m[1]==="tv"?{...c,cast:c.cast.map(({character,...y})=>({...y,roles:[{character}]}))}:undefined,recommendations:{results:rec},similar:{results:[]},"watch/providers":{results:{AR:{flatrate:(W[x.id]||[]).map(provider_name=>({provider_name}))},US:{flatrate:[{provider_name:"Hulu"}]}}}}];
  }
  return[404,{}];
}
let props={CLAVE_TMDB:process.env.CLAVE||"0123456789abcdef0123456789abcdef"};
const guardado={},ctx={PropertiesService:{getScriptProperties:()=>({getProperty:k=>props[k]??null,getProperties:()=>({...props}),setProperties:o=>{for(const k in o)if(Buffer.byteLength(o[k])>9216)throw new Error("más de 9 KB");Object.assign(props,o);}})},
 LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
 CacheService:{getScriptCache:()=>({getAll:k=>Object.fromEntries(k.filter(x=>guardado[x]).map(x=>[x,guardado[x]])),put:(k,v)=>{if(k.length>250)throw 1;guardado[k]=v;}})},
 Utilities:{sleep(){}},ContentService:{MimeType:{JSON:1},createTextOutput:t=>({setMimeType:()=>t})},
 UrlFetchApp:{fetchAll:l=>l.map(x=>{const[c,j]=tmdb(x.url,x.headers);return{getResponseCode:()=>c,getContentText:()=>JSON.stringify(j)};})}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(raiz,"apps-script/Codigo.gs"),"utf8"),ctx);
const gas=q=>ctx.doGet({parameter:q===null?{}:{q}}),notas=()=>ctx.doGet({parameter:{cal:"1"}}),calificar=t=>ctx.doPost({postData:{contents:t}});
const borrarNotas=()=>{props={CLAVE_TMDB:props.CLAVE_TMDB};};
module.exports={gas,notas,calificar,borrarNotas,props:()=>props,llamadas:()=>llamadas};
if(require.main===module)http.createServer((q,r)=>{const u=new URL(q.url,"http://x");
  if(u.pathname==="/gas"){r.setHeader("content-type","application/json");
    if(u.searchParams.has("borrar")){borrarNotas();return r.end("{}");}
    if(q.method==="POST"){let t="";q.on("data",x=>t+=x).on("end",()=>r.end(calificar(t)));return;}
    if(u.searchParams.has("cal"))return r.end(notas());
    return r.end(gas(u.searchParams.get("q")));}
  r.setHeader("content-type","text/html; charset=utf-8");
  if(/^\/pruebas\/[\w-]+\.html$/.test(u.pathname))return r.end(fs.readFileSync(path.join(raiz,u.pathname)));r.end(fs.readFileSync(path.join(raiz,"index.html"),"utf8").replace(/const TMDB_URL_FIJA = "[^"]*"/,u.pathname==="/fija"?"$&":'const TMDB_URL_FIJA = ""'));}).listen(8765);
