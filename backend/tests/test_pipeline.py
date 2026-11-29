import pandas as pd
import joblib
from app.ml.pipeline import FEATURES, prepare_frame, prediction_row, normalize_brand, model_family, train_model


def test_dataset_parsing_and_feature_contract():
    row = pd.DataFrame([{"name":"Maruti Suzuki Swift VDI", "year":"2018", "selling_price":"500000", "km_driven":"40000", "fuel":"Diesel", "seller_type":"Individual", "transmission":"Manual", "owner":"First Owner", "mileage":"23.4 kmpl", "engine":"1248 CC", "max_power":"74 bhp", "torque":"190Nm@ 2000rpm", "seats":"5"}])
    got = prepare_frame(row).iloc[0]
    assert got.mileage_value == 23.4 and got.mileage_unit == "kmpl"
    assert got.engine_cc == 1248 and got.max_power_bhp == 74
    assert got.brand == "Maruti"
    assert "torque" not in FEATURES


def test_prediction_uses_training_features():
    row = prediction_row({"name":"Honda City", "year":2018,"km_driven":35000,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","mileage":"17 kmpl","engine":"1497 CC","max_power":"117 bhp","seats":5})
    assert list(row.columns) == FEATURES
    assert row.iloc[0].engine_cc == 1497


def test_brand_extraction():
    assert normalize_brand("Maruti Suzuki Dzire VDI") == "Maruti"
    assert normalize_brand("Land Rover Range Rover") == "Land Rover"
    assert model_family("Maruti Suzuki Swift Dzire VDI") == "Swift Dzire"


def test_training_saves_pipeline_and_metrics(tmp_path):
    rows = []
    for i in range(30):
        rows.append({"name":f"Brand Model {i}", "year":str(2005+i%15), "selling_price":str(100000+i*10000), "km_driven":str(10000+i*1000), "fuel":"Petrol" if i%2 else "Diesel", "seller_type":"Individual", "transmission":"Manual" if i%2 else "Automatic", "owner":"First Owner", "mileage":"18 kmpl", "engine":"1200 CC", "max_power":"75 bhp", "torque":"80Nm@ 2000rpm", "seats":"5"})
    source = tmp_path / "sample.csv"
    pd.DataFrame(rows).to_csv(source, index=False)
    artifact = tmp_path / "model.joblib"
    bundle = train_model(source, artifact)
    assert artifact.exists()
    assert bundle["train_rows"] + bundle["test_rows"] == 30
    assert set(bundle["metrics"]) == {"mae", "rmse", "r2"}
    loaded = joblib.load(artifact)
    row = prediction_row({"name":"Brand Model 2", "year":2010,"km_driven":12000,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","mileage":"18 kmpl","engine":"1200 CC","max_power":"75 bhp","seats":5})
    assert len(loaded["pipeline"].predict(row)) == 1
