import {Route,Routes} from 'react-router-dom';
import {Shell} from './components/Layout';
import Overview from './pages/Overview';
import Predict from './pages/Predict';
import Analytics from './pages/Analytics';
import Insights from './pages/Insights';
import Dataset from './pages/Dataset';
import About from './pages/About';
export default function App(){return <Shell><Routes><Route path="/" element={<Overview/>}/><Route path="/predict" element={<Predict/>}/><Route path="/analytics" element={<Analytics/>}/><Route path="/insights" element={<Insights/>}/><Route path="/dataset" element={<Dataset/>}/><Route path="/about" element={<About/>}/><Route path="*" element={<Overview/>}/></Routes></Shell>}
