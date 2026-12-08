"""configs/config.yaml icin basit bir duman (smoke) testi."""
from src.utils.config import load_config


def test_load_config_has_expected_sections():
    config = load_config()

    assert "detection" in config
    assert "tracking" in config
    assert "alert" in config
    assert "evaluation" in config

    assert config["tracking"]["min_consecutive_frames"] <= config["tracking"]["max_consecutive_frames"]
    assert 0 < config["detection"]["conf_threshold"] < 1
