import {useEffect, useState} from 'react'
import {Check} from 'lucide-react'

type Field = {name:string;label:string;type:string}
type ModuleLite = {name:string;label:string;admin_form:Field[]}
type Props = {api:<T>(path:string,options?:RequestInit)=>Promise<T>}

/** Displays only definitions actually present in the WE function manifest.
 * Never pretends that historical Dashboard-WE shared-content endpoints exist. */
export default function SharedComponentsPanel({api}:Props) {
  const [active,setActive] = useState<'Experience'|'Reviews'>('Experience')
  const [modules,setModules] = useState<ModuleLite[]>([])
  const [error,setError] = useState('')
  useEffect(() => {
    api<ModuleLite[]>('/api/modules').then(setModules).catch(e=>setError(e instanceof Error?e.message:String(e)))
  },[api])
  const module = modules.find(m => m.name===active.toLowerCase() || m.name==='shared_'+active.toLowerCase())
  return <div className="we-shared-components we-history-shared">
    <header className="we-shared-heading">
      <h1>Shared Components</h1>
      <span className="we-sitewide-status"><Check size={15}/> Site-wide</span>
    </header>
    <div className="we-shared-switch" role="tablist" aria-label="Shared components">
      {(['Experience','Reviews'] as const).map(name=><button type="button" role="tab" aria-selected={active===name}
        key={name} className={active===name?'active':''} onClick={()=>setActive(name)}>{name}</button>)}
    </div>
    <section className="we-shared-panel">
      <div className="we-shared-panel-head"><h2>{active}</h2><span>{module?.admin_form.length ?? 0} fields</span></div>
      {error && <div className="alert error">{error}</div>}
      {module ? <div className="we-template-field-grid">{module.admin_form.map(f=><div key={f.name}>
        <strong>{f.label}</strong><span>{f.type} · {f.name}</span>
      </div>)}</div> : <p>The current WE function manifest does not define a shared {active.toLowerCase()} editing module. The historical Dashboard-WE editor cannot safely write to this deployment without a compatible function definition and API. Existing live values are unchanged.</p>}
    </section>
  </div>
}
