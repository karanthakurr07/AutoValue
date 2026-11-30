# Used Car Price Intelligence

A local, full-stack used car price estimation application for Indian listings. The model is genuine scikit-learn Linear Regression and trains against `backend/data/Car details v3.csv`; it does not call an external dataset or prediction service.

## Features

- Responsive React dashboard with overview, price prediction, market analytics, model insights, and dataset management.
- FastAPI API for dataset inspection/upload, training, analytics, model metrics, and predictions.
- Training-only imputers and encoders inside one sklearn `Pipeline`; deterministic approximately 80/20 grouped holdout split (random state 42) by normalized full name/variant to keep repeated variants together.
- Evaluation with MAE, RMSE, and R² on records held out from fitting.
- The dataset target is `selling_price`.

## Data and model decisions

Required columns: `name, year, selling_price, km_driven, fuel, seller_type, transmission, owner, mileage, engine, max_power, torque, seats`.

`mileage` is parsed as a numeric amount and a separate unit category (`kmpl`, `km/kg`, or `Unknown`); values are not converted across units. `engine` is parsed as CC and `max_power` as BHP. `name` is reduced to a normalized brand feature. Torque is deliberately excluded because the source combines Nm and kgm forms with inconsistent RPM notation and occasional comma/decimal layouts; a validated conversion parser is needed before using it. Feature missing values are handled within the training pipeline using median numeric imputation (with missing indicators) and most-frequent category imputation. Categories use one-hot encoding with unknown-category tolerance. Numeric inputs are standardized.

Only rows where `selling_price` is missing or non-positive are excluded. Every other feature missingness remains and is imputed. Exact duplicate rows are reported in dataset management and retained; grouping by full vehicle name keeps repeated identical listings from straddling the train/test split. The source CSV remains in place. Training writes the fitted preprocessing-plus-model bundle to `backend/models/car_price.joblib` only after successful training. Uploaded, validated CSVs are stored separately as `backend/data/uploaded_dataset.csv` and become the active training dataset.

## Requirements

- Windows 10/11
- Python 3.10+ (tested target: Python 3.13)
- Node.js 20+

## Run locally (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
cd backend
uvicorn app.main:app --reload
```

In a second PowerShell window:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`. The API docs are at `http://127.0.0.1:8000/docs`.

## Deploy on Render (free showcase setup)

Create a Render **Web Service** from this repository for the API. Set Root Directory to `backend`, Build Command to `pip install -r requirements.txt`, Start Command to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, and Health Check Path to `/api/health`.

Create a Render **Static Site** from the same repository for the frontend. Set Root Directory to `frontend`, Build Command to `npm install && npm run build`, and Publish Directory to `dist`. Set the build environment variable `VITE_API_URL` to the API's Render URL, with no trailing slash (for example, `https://your-api.onrender.com`).

The backend's default CORS origins include the current Render frontend URL (`https://autovalue-frontend-udpv.onrender.com`) and the local development URLs. If you rename the static site or add a custom domain, set `FRONTEND_ORIGINS` on the Web Service to the comma-separated production origin(s), then redeploy the API.

The free Web Service can use the checked-in CSV and can train a model during a live instance, so dataset review and prediction can be demonstrated. Free services spin down while idle and have an ephemeral filesystem: uploaded CSVs and trained models can disappear after a restart or deploy. For a showcase, open the site before presenting and avoid depending on an upload or retraining performed earlier. Persistent disks are not available on the free service.

## Train and predict

Open **Dataset management**, inspect the active CSV, then choose **Train model**. The app displays split sizes, excluded-row count/reason, MAE, RMSE, and R². Alternatively call:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/model/train
```

The prediction page submits actual form values to `POST /api/predictions`. Or call the API directly:

```powershell
$body = @{ name='Maruti Swift Dzire VDI'; year=2018; km_driven=40000; fuel='Diesel'; seller_type='Individual'; transmission='Manual'; owner='First Owner'; mileage='23.4 kmpl'; engine='1248 CC'; max_power='74 bhp'; seats=5 } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/predictions -ContentType 'application/json' -Body $body
```

Current checked-in dataset run (grouped name/variant holdout, random state 42): **MAE ₹143,147**, **RMSE ₹315,471**, **R² 0.730**. These are evaluation results for this run, not a guarantee for future listings; retraining or dependency changes can produce different results.

Upload another CSV in Dataset management; it must include the required dataset columns. The original file is untouched. A new upload is validated before replacing the active uploaded copy.

## Tests

```powershell
cd backend
py -3 -m pytest
```

Frontend production build:

```powershell
cd frontend
npm.cmd run build
```

## Architecture

```mermaid
flowchart LR
  UI[React + Vite] -->|REST JSON| API[FastAPI]
  API --> DATA[(Local CSV)]
  API --> PIPE[sklearn Pipeline]
  PIPE --> PREP[Unit parsing + imputers + one-hot + scaling]
  PREP --> LR[Linear Regression]
  LR --> ART[(Joblib model bundle)]
  API --> UI
```

## Limitations

- This is an educational baseline; listings can contain regional, temporal, and trim-level pricing effects not captured by the selected features.
- Grouping uses the full source vehicle name/variant, but related trim names may still cross splits. A stricter future evaluation can group by normalized model family or use a time-aware split if listing dates become available.
- No confidence interval is produced. Linear model coefficients are associations, not causal explanations.
- Torque is currently excluded pending a validated unit/RPM parser.
