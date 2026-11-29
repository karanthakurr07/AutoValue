# Requirements and preprocessing contract

- Target: `selling_price` (Indian rupees)
- Required CSV schema: `name, year, selling_price, km_driven, fuel, seller_type, transmission, owner, mileage, engine, max_power, torque, seats`
- Predictors: year, kilometers driven, numeric mileage plus mileage unit, engine CC, max power BHP, seats, normalized brand, fuel, seller type, transmission, owner.
- Excluded predictor: torque (mixed units and inconsistent RPM forms not validated).
- Missing target policy: exclude missing/non-positive target rows and report count/reason. Feature nulls remain for in-pipeline imputation.
- Split: approximately 80/20 GroupShuffleSplit grouped by normalized full name/variant, seed 42; fit all preprocessing on training portion only.
- Model: sklearn LinearRegression in a persisted preprocessing Pipeline.
- Metrics: MAE, RMSE, R² on holdout.
- Prediction endpoint uses the same parser and fitted pipeline as training.
- The source dataset must never be deleted or modified.
