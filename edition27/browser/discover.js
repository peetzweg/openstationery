/** Index the public catalog once. Nothing typed here leaves the browser. */
function catalogSearch(items,languages,designKeywords){
 const aliases=new Map()
 const group=(term,...variants)=>{for(const v of variants)aliases.set(v,term)}
 group('planner','planners','planning','planer','agenda','organizer','organiser')
 group('annual','year','years','yearly')
 group('monthly','month','months')
 group('weekly','week','weeks','wkly')
 group('photo','photos','picture','pictures','photography')
 group('fillable','editable','writable','writein','typing')
 group('notes','note','memo','memos')
 group('horizontal','landscape')
 group('vertical','portrait')
 group('minimal','minimalist','minimalism')
 group('monochrome','mono','bw','grayscale','greyscale')
 group('blue','cobalt')
 group('terminal','ascii','tui','monospace')
 const ignore=new Set('open stationery stationary printable print calendar calendars calender calenders template templates 2027 for a the and with in pdf svg'.split(' '))
 const tokenize=value=>value.toLowerCase().normalize('NFD').replace(/([a-z])\p{M}+/gu,'$1').normalize('NFC')
   .replace(/\b(?:black and white|b[&/]w)\b/g,'monochrome').replace(/\bwrite[ -]in\b/g,'writein')
   .match(/[\p{L}\p{M}\d]+/gu)||[]
 const words=value=>tokenize(value).map(w=>aliases.get(w)||w)
 const index=new Map(), vocabulary=new Set(aliases.keys())
 const intents=new Set(['paper','planner','annual','monthly','weekly','photo','fillable','horizontal','vertical'])
 const english={en:'english',de:'german',es:'spanish',fr:'french',pt:'portuguese',ko:'korean',ja:'japanese',hi:'hindi','zh-Hans':'simplified chinese','zh-Hant':'traditional chinese'}
 for(const v of items){
  const weights=new Map()
  function add(text,score,strict=false){
   for(const term of words(text)){
    if(!strict&&intents.has(term))continue
    vocabulary.add(term)
    weights.set(term,Math.max(score,weights.get(term)||0))
   }
  }
  add([v.kind,v.landscape?'horizontal':'vertical',v.frames?'photo':'',v.write?'fillable planner handwriting':'',
    v.kind==='sheet'?'paper':'',v.flex?'sunday monday':'',v.wall,...v.styles].join(' '),8,true)
  add(v.title,15)
  if(v.title.includes(' '))add(tokenize(v.title).join(''),12)
  add([v.id,v.series,v.author.name,...v.keywords,...designKeywords(v)].join(' '),6)
  add(v.languages.map(l=>[languages[l],english[l]].join(' ')).join(' '),7)
  add(v.info,2)
  index.set(v,{weights,title:tokenize(v.title).join(' ')})
 }
 // Bounded edit distance with adjacent transpositions. Only used when
 // a word isn't already a catalog term. Keep short IDs and sizes exact.
 function near(a,b){
  const max=a.length>=8?2:1
  if(Math.abs(a.length-b.length)>max)return false
  let prev=Array.from({length:b.length+1},(_,i)=>i),older
  for(let i=1;i<=a.length;i++){
   const row=[i]
   let best=i
   for(let j=1;j<=b.length;j++){
    let d=Math.min(prev[j]+1,row[j-1]+1,prev[j-1]+Number(a[i-1]!==b[j-1]))
    if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])d=Math.min(d,older[j-2]+1)
    row.push(d);best=Math.min(best,d)
   }
   if(best>max)return false
   older=prev;prev=row
  }
  return prev[b.length]<=max
 }
 function candidates(term){
  const found=new Map([[term,1]])
  if(vocabulary.has(term)||term.length<2||/\d/.test(term))return found
  for(const word of vocabulary){
   const key=aliases.get(word)||word
   const score=word.startsWith(term) ? .8 : term.length>=4&&near(term,word) ? .55 : 0
   if(score>(found.get(key)||0))found.set(key,score)
  }
  return found
 }
 let previous,results
 return query=>{
  if(query===previous)return results
  previous=query
  const phrase=tokenize(query).join(' ')
  const terms=[...new Set(words(query).filter(w=>!ignore.has(w)))].map(candidates)
  if(!terms.length)return results=null
  results=new Map()
  for(const [v,{weights,title}] of index){
   let total=0
   for(const options of terms){
    let best=0
    for(const [word,weight] of options)best=Math.max(best,(weights.get(word)||0)*weight)
    if(!best){total=0;break}
    total+=best
   }
   if(total||title===phrase)results.set(v,total+(title===phrase?100:title.startsWith(phrase)?20:0))
  }
  return results
 }
}

// Deal one template per series before repeating. The full ordering is
// generated on demand and stays stable through filtering and navigation.
function shuffleDesigns(items){
 function mix(pool){
  for(let i=pool.length-1;i>0;i--){
   const j=Math.floor(Math.random()*(i+1))
   ;[pool[i],pool[j]]=[pool[j],pool[i]]
  }
  return pool
 }
 const groups=new Map(),order=new Map()
 for(const v of mix(items.slice())){
  if(!groups.has(v.group))groups.set(v.group,[])
  groups.get(v.group).push(v.id)
 }
 while(groups.size){
  for(const [name,ids] of mix([...groups])){
   order.set(ids.pop(),order.size)
   if(!ids.length)groups.delete(name)
  }
 }
 return order
}
