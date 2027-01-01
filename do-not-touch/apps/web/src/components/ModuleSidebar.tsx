import {useEffect, useState} from 'react'
import {ChevronRight, LogOut, Inbox, LayoutTemplate, Layers3, Grid3X3, Scale, Blocks, MapPinned, Globe2} from 'lucide-react'
import BrandLogo from './BrandLogo'

type ModuleLite = {name: string; label: string; singleton: boolean; page_count: number}
type Props = {
  activeModule: string
  activeNav: string
  isAdmin: boolean
  api: <T>(path: string, options?: RequestInit) => Promise<T>
  onPickModule: (name: string) => void
  onNavigate: (nav: 'Leads' | 'Shared') => void
  onSignOut: () => void
  reloadKey?: number
}

/** December 22 Dashboard-WE navigation, backed exclusively by local WE function modules. */
export default function ModuleSidebar({activeModule, activeNav, api, onPickModule, onNavigate, onSignOut, reloadKey}: Props) {
  const [mods, setMods] = useState<ModuleLite[]>([])
  const [extrasOpen, setExtrasOpen] = useState(false)
  useEffect(() => {
    let mounted = true
    api<ModuleLite[]>('/api/modules').then(items => {if(mounted) setMods(items)}).catch(() => {if(mounted) setMods([])})
    return () => {mounted = false}
  }, [api, reloadKey])

  const primary: {name:string; label:string; Icon:typeof LayoutTemplate}[] = [
    {name:'category',label:'Category',Icon:LayoutTemplate},
    {name:'solution',label:'Solution',Icon:Layers3},
    {name:'properties',label:'Property',Icon:Grid3X3},
    {name:'legal',label:'Legal',Icon:Scale},
  ]
  const extraIcons:Record<string,typeof LayoutTemplate> = {city:MapPinned,country:Globe2}
  const extra = mods.filter(m => !primary.some(p => p.name === m.name))
  function moduleItem(m:ModuleLite, Icon:typeof LayoutTemplate, displayName=m.label) {
    const active = activeNav === 'Modules' && activeModule === m.name
    return <button key={m.name} className={'nav-item'+(active?' active':'')}
      type="button" onClick={() => onPickModule(m.name)} aria-current={active?'page':undefined}>
      <Icon size={18}/><span>{displayName}</span><ChevronRight className="right-chevron" size={15}/>
    </button>
  }
  return <aside className="sidebar category-sidebar we-old-sidebar">
    <BrandLogo variant="dark"/>
    <nav className="navigation we-main-modules" aria-label="Page modules">
      {primary.map(item => {
        const m = mods.find(x => x.name === item.name)
        return m ? moduleItem(m,item.Icon,item.label) : null
      })}
      <button type="button" className={'nav-item'+(activeNav === 'Shared' ? ' active':'')}
        onClick={() => onNavigate('Shared')} aria-current={activeNav==='Shared'?'page':undefined}>
        <Blocks size={18}/><span>Shared Components</span><ChevronRight className="right-chevron" size={15}/>
      </button>
      {extra.length > 0 && <div className="we-extra-modules">
        <button type="button" className="we-extra-toggle" aria-expanded={extrasOpen} onClick={() => setExtrasOpen(!extrasOpen)}>
          Other pages <ChevronRight size={13} className={extrasOpen?'turned':''}/>
        </button>
        {extrasOpen && extra.map(m => moduleItem(m,extraIcons[m.name] || LayoutTemplate))}
      </div>}
    </nav>
    <nav className="navigation we-admin-nav" aria-label="Leads">
      <button type="button" className={'nav-item'+(activeNav === 'Leads'?' active':'')}
        onClick={() => onNavigate('Leads')} aria-current={activeNav==='Leads'?'page':undefined}>
        <Inbox size={18}/><span>Leads</span><ChevronRight className="right-chevron" size={15}/>
      </button>
    </nav>
    <button className="logout" type="button" onClick={onSignOut}><LogOut size={17}/> Sign out</button>
  </aside>
}
