from modules.data_loader import load_demo_data


def test_demo_geojson_loads_synthetic_features():
    df = load_demo_data()
    assert not df.empty
    assert len(df) >= 12
    assert {"lat", "lon", "heat_exposure", "green_deficit"}.issubset(df.columns)
    assert all("DEMO" in str(name).upper() or str(name).startswith("Synthetic")
               for name in df["demo_name"])
