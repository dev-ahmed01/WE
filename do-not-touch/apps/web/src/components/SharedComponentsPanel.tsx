import {useEffect, useState} from 'react'
import {Check, Save, Upload, RotateCcw} from 'lucide-react'

type Field = {name:string;label:string;type:string}
type SharedData = {kind:string;fields:Field[];values:Record<string,unknown>;published:boolean;version:number}
type Props = {api:<T>(path:string,options?:RequestInit)=>Promise<T>}

/** Two approved site-wide editors. Drafts never reach the public runtime
 * until Push live creates a versioned shared publication in PostgreSQL. */
export default function SharedComponentsPanel({api}:Props) {
  const [active,setActive] = useState<'experience'|'reviews'>('experience')
  const [data,setData] = useState<SharedData|null>(null)
  const [values,setValues] = useState<Record<string,string>>({})
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  const [notice,setNotice] = useState('')
  const load = (kind:'experience'|'reviews') => {
    setError('');setNotice('');setData(null)
    api<SharedData>('/api/shared-content/'+kind).then(d=>{
      setData(d)
      setValues(Object.fromEntries(d.fields.map(f=>[
        f.name,typeof d.values[f.name]==='object'?JSON.stringify(d.values[f.name],null,2):String(d.values[f.name]??'')
      ])))
    }).catch(e=>setError(e instanceof Error?e.message:String(e)))
  }
  useEffect(()=>{load(active)},[active]) // eslint-disable-line react-hooks/exhaustive-deps
  const reviewRows = (() => {
    try {
      const parsed = JSON.parse(values.reviews || '[]')
      return Array.isArray(parsed) ? parsed as Array<{quote:string;author:string;role?:string}> : []
    } catch { return [] }
  })()
  function changeReviews(rows:Array<{quote:string;author:string;role?:string}>){
    setValues(prev => ({...prev,reviews:JSON.stringify(rows,null,2)}))
  }
  function payload(){
    const result:Record<string,unknown> = {}
    for(const f of data?.fields || []){
      if(f.type==='repeater'){
        const value=values[f.name]?.trim() || '[]'
        const parsed=JSON.parse(value)
        if(!Array.isArray(parsed))throw Error(f.label+' must be a JSON array')
        result[f.name]=parsed
      }else result[f.name]=values[f.name] || ''
    }
    return result
  }
  async function change(action:'save'|'publish'|'rollback'){
    if(!data || busy)return
    setBusy(true);setError('');setNotice('')
    try{
      if(action==='save'){
        const response=await api<SharedData>('/api/shared-content/'+active,{method:'PUT',body:JSON.stringify({values:payload()})})
        setData(response);setNotice('Draft saved. Public website remains unchanged until Push live.')
      }else if(action==='publish'){
        // Save the current form first; publishing only a previously saved draft
        // would silently omit the edits currently visible in the editor.
        await api('/api/shared-content/'+active,{method:'PUT',body:JSON.stringify({values:payload()})})
        const response=await api<SharedData>('/api/shared-content/'+active+'/publish',{method:'POST'})
        setData(response);setNotice('Published site-wide · version '+response.version)
      }else{
        if(data.version<2)return
        const target=data.version-1
        if(!window.confirm('Restore shared version '+target+' site-wide?'))return
        await api('/api/shared-content/'+active+'/rollback/'+target,{method:'POST'})
        load(active);setNotice('Restored shared version '+target)
      }
    }catch(e){setError(e instanceof Error?e.message:String(e))}
    finally{setBusy(false)}
  }
  return <div className="we-shared-components we-history-shared">
    <header className="we-shared-heading">
      <h1>Shared Components</h1>
      <span className="we-sitewide-status"><Check size={15}/> Site-wide</span>
    </header>
    <div className="we-shared-switch" role="tablist" aria-label="Shared components">
      {(['experience','reviews'] as const).map(kind=><button type="button" role="tab" aria-selected={active===kind}
        key={kind} className={active===kind?'active':''} onClick={()=>setActive(kind)}>
        {kind==='experience'?'Experience':'Reviews'}
      </button>)}
    </div>
    <section className="we-shared-panel">
      <div className="we-shared-panel-head">
        <h2>{active==='experience'?'Experience · Why Us statistics':'Reviews · Testimonials'}</h2>
        <span>{data?.fields.length??0} fields · {data?.published?'Live v'+data.version:'Not yet published'}</span>
      </div>
      {error && <div className="alert error" role="alert">{error}</div>}
      {notice && <div className="alert success" role="status">{notice}</div>}
      {data && <>
        <div className="we-shared-edit-grid">{data.fields.map(f=><label key={f.name}>
          <span>{f.label}</span>
          {f.type==='repeater' && f.name==='reviews' ?
            <div className="we-shared-review-editor">
              {reviewRows.map((review,index)=><div className="we-shared-review-row" key={index}>
                <div className="we-shared-review-title"><strong>Review {index+1}</strong><button type="button" onClick={()=>changeReviews(reviewRows.filter((_,i)=>i!==index))}>Remove</button></div>
                <label>Quote<textarea rows={3} value={review.quote||''} onChange={e=>changeReviews(reviewRows.map((row,i)=>i===index?{...row,quote:e.target.value}:row))}/></label>
                <label>Reviewer<input value={review.author||''} onChange={e=>changeReviews(reviewRows.map((row,i)=>i===index?{...row,author:e.target.value}:row))}/></label>
                <label>Company / role<input value={review.role||''} onChange={e=>changeReviews(reviewRows.map((row,i)=>i===index?{...row,role:e.target.value}:row))}/></label>
              </div>)}
              {reviewRows.length<12 && <button type="button" className="we-add-review" onClick={()=>changeReviews([...reviewRows,{quote:'',author:'',role:''}])}>+ Add review</button>}
            </div>
          : f.type==='textarea'
            ? <textarea rows={3} value={values[f.name]||''} onChange={e=>setValues({...values,[f.name]:e.target.value})}/>
            : <input value={values[f.name]||''} onChange={e=>setValues({...values,[f.name]:e.target.value})}/>}
        </label>)}</div>
        <div className="we-shared-actions">
          <button type="button" disabled={busy} onClick={()=>change('save')}><Save size={16}/> Save draft</button>
          <button type="button" className="we-shared-publish" disabled={busy} onClick={()=>change('publish')}><Upload size={16}/> Push live</button>
          {data.version>1 && <button type="button" disabled={busy} onClick={()=>change('rollback')}><RotateCcw size={16}/> Rollback to v{data.version-1}</button>}
        </div>
      </>}
    </section>
  </div>
}
