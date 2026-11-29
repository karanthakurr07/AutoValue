import {ArrowRight,Database,LineChart,ShieldCheck} from 'lucide-react';
import {NavLink} from 'react-router-dom';
import {Title} from '../components/ui';

export default function About(){
  return <>
    <Title eyebrow="ABOUT THE PROJECT" title="A transparent baseline for resale value." desc="A local-first used car estimate platform built around your Indian vehicle listing dataset."/>
    <div className="aboutgrid">
      <section className="panel aboutintro"><span className="eyebrow">PROJECT OVERVIEW</span><h2>Useful estimates start with honest data.</h2><p>AutoValue applies a Linear Regression model to the supplied used-car listings. It parses common specification units, handles missing features through training-only imputation, and evaluates on a held-out set grouped by full vehicle name.</p><p>Predictions are generated locally by the trained model and its saved preprocessing pipeline. There is no external dataset or prediction API.</p><NavLink className="btn primary" to="/predict">Estimate a vehicle <ArrowRight size={16}/></NavLink></section>
      <figure className="about-interior"><img src="/images/interior.jpg" alt="Premium car interior with leather, wood trim, and digital instruments" loading="lazy"/><figcaption>Thoughtful details make every drive.</figcaption></figure>
      <div className="aboutcards"><div className="panel"><Database/><h3>Dataset-led</h3><p>8,128 real rows with the original CSV retained unchanged.</p></div><div className="panel"><LineChart/><h3>Interpretable baseline</h3><p>Linear Regression with visible holdout metrics and feature weights.</p></div><div className="panel"><ShieldCheck/><h3>Leakage-aware evaluation</h3><p>Vehicle name groups stay on one side of the train/test split.</p></div></div>
    </div>
    <section className="panel aboutmethod"><span className="eyebrow">FEATURE ENGINEERING</span><h2>How the source columns are used</h2><div className="columns"><div><b>Parsed</b><p>mileage → amount and unit<br/>engine → CC<br/>max_power → BHP<br/>name → brand and model family</p></div><div><b>Encoded</b><p>fuel · seller_type<br/>transmission · owner<br/>mileage unit · brand/model family</p></div><div><b>Excluded</b><p>torque remains out of the model until its mixed Nm/kgm values and RPM patterns have a validated parser.</p></div></div></section>
    <section className="about-trust"><img src="/images/key.jpg" alt="Car key on dark stitched leather" loading="lazy"/><div><span className="eyebrow">TRUST THE PROCESS</span><h2>Clarity at every turn.</h2><p>See the data, inspect the model, and understand what supports each estimate.</p></div></section>
  </>;
}
