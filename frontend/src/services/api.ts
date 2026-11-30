const API=import.meta.env.VITE_API_URL?.replace(/\/+$/,'')||(import.meta.env.DEV?'http://127.0.0.1:8000':'https://autovalue-used-car.onrender.com');
export async function req(path:string,init?:RequestInit){const res=await fetch(`${API}/api${path}`,init);const body=await res.json();if(!res.ok)throw new Error(body.detail||'Request failed');return body}
export const money=(n:number)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);
export type Dataset={records:number;columns:number;brands:string[];categories:Record<string,string[]>;missing:Record<string,number>;duplicate_rows:number};
