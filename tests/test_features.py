from src.features import prepare_features

def test_missing_and_out_of_range_values_are_handled():
    frame = prepare_features({"temperature": 999, "vibration": None, "rpm": "bad"})
    assert frame.loc[0, "temperature"] == 180
    assert frame.loc[0, "vibration"] != frame.loc[0, "vibration"]  # NaN for model imputer
    assert frame.loc[0, "rpm"] != frame.loc[0, "rpm"]
    assert list(frame.columns) == [
        "temperature", "vibration", "pressure", "rpm", "current", "humidity"
    ]
