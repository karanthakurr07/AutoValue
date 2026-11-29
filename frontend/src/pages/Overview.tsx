import {useEffect,useState} from 'react';
import {NavLink} from 'react-router-dom';
import {Activity,ArrowRight,BarChart3,CarFront,Database,Gauge,Sparkles} from 'lucide-react';
import {req,money} from '../services/api';
import {Title,Stat,Step} from '../components/ui';

const vehicleTypes=[
  {name:'SUV',title:'Space for the journey',image:'/images/suv.jpg',alt:'White luxury SUV shown from the front side'},
  {name:'Sedan',title:'A composed drive',image:'/images/sedan.jpg',alt:'Silver sedan in a bright studio'},
  {name:'Hatchback',title:'Made for the city',image:'/images/hatchback.jpg',alt:'Red compact hatchback shown from the front side'},
];

export function Overview(){
  const [a,setA]=useState<any>();
  const [health,setHealth]=useState<any>();
  useEffect(()=>{
    req('/analytics/summary').then(setA).catch(()=>{});
    req('/health').then(setHealth).catch(()=>{});
  },[]);

  return <>
    <section className="hero">
      <div className="hero-text">
        <span className="pill"><Sparkles size={14}/> DATA-LED CAR VALUATION</span>
        <h1>Know what<br/>your car is <em>worth.</em></h1>
        <p>Bring clarity to your next automotive decision. Estimate a resale price from real vehicle specifications and market listings.</p>
        <div className="hero-actions">
          <NavLink className="btn light" to="/predict">Estimate a car <ArrowRight size={16}/></NavLink>
          <NavLink className="textlink" to="/analytics">Explore market data <ArrowRight size={15}/></NavLink>
        </div>
        <div className="hero-note"><span className="avatars">● ● ●</span> Trained on verified local dataset <span className="sep">·</span> Linear Regression</div>
      </div>
      <div className="hero-art">
        <img className="hero-photo" src="/images/hero-car.jpg" alt="Black premium sedan outside a modern building at sunset" fetchPriority="high"/>
        <div className="floating-card"><span>Market estimate</span><b>{a?money(a.median_price):'—'}</b><small>Dataset median</small></div>
        <div className="float-chip">DATA DRIVEN <span>↗</span></div>
      </div>
    </section>

    <Title eyebrow="YOUR MARKET SNAPSHOT" title="Decisions, backed by data." desc="A quick view of the listings and model powering your estimates."/>
    <div className="stats">
      <Stat label="Listings in dataset" val={a?a.listings.toLocaleString('en-IN'):'—'} sub="Source records" icon={<Database/>}/>
      <Stat label="Median listing price" val={a?money(a.median_price):'—'} sub="Across all listings" icon={<Activity/>}/>
      <Stat label="Car brands" val={a?a.brands:'—'} sub="Identified from names" icon={<CarFront/>}/>
      <Stat label="Model status" val={health?.model_available?'Ready':'Not trained'} sub={health?.model_available?'Prediction enabled':'Train from dataset'} icon={<Gauge/>}/>
    </div>

    <section className="showcase-section">
      <div className="section-heading"><div><span className="eyebrow">FIND YOUR BODY STYLE</span><h2>Every car has a story.</h2><p>Start with the shape that fits your next move.</p></div><NavLink className="darklink" to="/predict">Estimate your car <ArrowRight size={15}/></NavLink></div>
      <div className="vehicle-grid">{vehicleTypes.map((vehicle)=><article className="vehicle-card" key={vehicle.name}><div className="vehicle-photo"><img src={vehicle.image} alt={vehicle.alt} loading="lazy"/></div><div className="vehicle-info"><span>{vehicle.name}</span><h3>{vehicle.title}</h3></div></article>)}</div>
    </section>

    <section className="feature-bento">
      <div className="feature-image"><img src="/images/interior.jpg" alt="Premium car interior with leather seats, wood trim, and digital instruments" loading="lazy"/></div>
      <div className="feature-copy"><span className="eyebrow">DETAILS THAT MATTER</span><h2>Understand the whole vehicle.</h2><p>Cabin quality, usage, and technical specifications all shape a vehicle’s story. Our estimate uses the details available in the listing and the patterns learned from the training data.</p><NavLink to="/insights">See how the model works <ArrowRight size={15}/></NavLink></div>
    </section>

    <section className="gallery-section">
      <div className="section-heading"><div><span className="eyebrow">ON THE ROAD</span><h2>Made for every angle.</h2><p>A closer look at the details behind a confident choice.</p></div></div>
      <div className="gallery-grid">
        <figure className="gallery-main"><img src="/images/suv-rear.jpg" alt="Dark SUV viewed from the rear three-quarter angle" loading="lazy"/><figcaption>Designed to carry the whole journey.</figcaption></figure>
        <figure><img src="/images/sedan.jpg" alt="Silver sedan in profile" loading="lazy"/><figcaption>Consider the details.</figcaption></figure>
        <figure><img src="/images/interior.jpg" alt="Detailed view of a refined vehicle cabin" loading="lazy"/><figcaption>Comfort in every mile.</figcaption></figure>
      </div>
    </section>

    <section className="trust-banner">
      <img src="/images/key.jpg" alt="Car key resting on stitched leather upholstery" loading="lazy"/>
      <div className="trust-shade"/>
      <div className="trust-copy"><span className="eyebrow">A MORE CONFIDENT NEXT STEP</span><h2>Know more before you turn the key.</h2><p>Transparent estimates. Real dataset. A model you can inspect.</p><NavLink className="btn light" to="/dataset">Explore the data <ArrowRight size={15}/></NavLink></div>
    </section>

    <div className="split">
      <section className="panel"><div className="panelhead"><div><span className="eyebrow">THE PROCESS</span><h2>From details to decision.</h2></div><span className="softtag">3 steps</span></div><div className="steps"><Step n="01" title="Tell us about the car" body="Add the vehicle specs and usage history."/><Step n="02" title="Model reads the signals" body="A trained regression model compares patterns across the dataset."/><Step n="03" title="Get a price estimate" body="See the estimate and the details behind it."/></div></section>
      <section className="panel darkpanel"><span className="eyebrow">A PRACTICAL MODEL</span><h2>Understand the estimate.</h2><p>Linear Regression provides a clear baseline, with learned relationships that can be inspected alongside evaluation metrics.</p><NavLink className="darklink" to="/insights">Explore model insights <ArrowRight size={15}/></NavLink><div className="darkdecor"><div/><div/><div/></div></section>
    </div>
  </>;
}
export default Overview;
