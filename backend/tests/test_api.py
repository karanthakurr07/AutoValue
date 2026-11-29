from fastapi.testclient import TestClient
from app.main import app
from app.ml.pipeline import train_model


def test_health_endpoint_reports_dataset():
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json()["dataset_available"] is True


def test_upload_rejects_non_csv():
    response = TestClient(app).post("/api/dataset/upload", files={"file":("cars.txt", b"not csv", "text/plain")})
    assert response.status_code == 400


def test_upload_rejects_csv_missing_required_columns():
    response = TestClient(app).post("/api/dataset/upload", files={"file":("cars.csv", b"name,price\nA,1\n", "text/csv")})
    assert response.status_code == 400


def test_prediction_requires_a_trained_model(monkeypatch, tmp_path):
    monkeypatch.setattr("app.main.ARTIFACT", tmp_path / "missing.joblib")
    response = TestClient(app).post("/api/predictions", json={"name":"Honda City", "year":2018,"km_driven":35000,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","mileage":"17 kmpl","engine":"1497 CC","max_power":"117 bhp","seats":5})
    assert response.status_code == 503


def test_prediction_endpoint_uses_saved_pipeline(monkeypatch, tmp_path):
    rows = []
    for i in range(30):
        rows.append({"name":f"Brand Model {i}", "year":str(2005+i%15), "selling_price":str(100000+i*10000), "km_driven":str(10000+i*1000), "fuel":"Petrol" if i%2 else "Diesel", "seller_type":"Individual", "transmission":"Manual" if i%2 else "Automatic", "owner":"First Owner", "mileage":"18 kmpl", "engine":"1200 CC", "max_power":"75 bhp", "torque":"80Nm@ 2000rpm", "seats":"5"})
    source, artifact = tmp_path / "cars.csv", tmp_path / "model.joblib"
    import pandas as pd
    pd.DataFrame(rows).to_csv(source, index=False)
    train_model(source, artifact)
    monkeypatch.setattr("app.main.ARTIFACT", artifact)
    response = TestClient(app).post("/api/predictions", json={"name":"Brand Model 2", "year":2010,"km_driven":12000,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","mileage":"18 kmpl","engine":"1200 CC","max_power":"75 bhp","seats":5})
    assert response.status_code == 200
    assert response.json()["selling_price"] > 0


def test_prediction_rejects_invalid_input():
    response = TestClient(app).post("/api/predictions", json={"name":"Honda City", "year":1900,"km_driven":-1,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","mileage":"17 kmpl","engine":"1497 CC","max_power":"117 bhp","seats":5})
    assert response.status_code == 422


def test_prediction_rejects_missing_required_specification():
    response = TestClient(app).post("/api/predictions", json={"name":"Honda City", "year":2018,"km_driven":35000,"fuel":"Petrol","seller_type":"Individual","transmission":"Manual","owner":"First Owner","engine":"1497 CC","max_power":"117 bhp","seats":5})
    assert response.status_code == 422
