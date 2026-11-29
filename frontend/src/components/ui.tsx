import React from 'react';
import {ArrowRight} from 'lucide-react';
export function Title({eyebrow,title,desc,action}:{eyebrow:string,title:string,desc:string,action?:React.ReactNode}){return <div className="title"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{desc}</p></div>{action}</div>}
export function Stat({label,val,sub,icon}:{label:string,val:string|number,sub:string,icon:React.ReactNode}){return <div className="stat"><div className="stathead"><span>{label}</span><span className="staticon">{icon}</span></div><strong>{val}</strong><small>{sub}</small></div>}
export function Step({n,title,body}:{n:string,title:string,body:string}){return <div className="step"><span>{n}</span><div><b>{title}</b><p>{body}</p></div><ArrowRight size={15}/></div>}
export function Field({label,children,wide}:{label:string;children:React.ReactNode;wide?:boolean}){return <label className={wide?'field wide':'field'}><span>{label} <i>*</i></span>{children}</label>}
export function Select({label,name,value,onChange,options}:{label:string;name:string;value:string;onChange:any;options:string[]}){return <Field label={label}><select name={name} value={value} onChange={onChange}>{options.map(o=><option key={o}>{o}</option>)}</select></Field>}
