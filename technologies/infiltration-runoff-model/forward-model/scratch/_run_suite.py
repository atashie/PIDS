"""Driver: run the feature suite (none / single / network) x soils x storms x domains via a PYTHON loop
(avoids the wsl-bash shell-variable expansion bug). One process; ~30-40 s per network run."""
import sys

sys.path.insert(0, "scratch")
from seq_feature_matrix import run  # noqa: E402

SOILS = ["loam", "silt", "sand", "clay"]
STORMS = ["small", "large"]
DOMAINS = ["closed", "draining"]
CONFIGS = ["none", "single", "network"]

for soil in SOILS:
    for storm in STORMS:
        for domain in DOMAINS:
            for config in CONFIGS:
                try:
                    run(soil, storm, domain, config)
                except Exception as e:  # noqa: BLE001
                    print(f"  !! {soil}/{storm}/{domain}/{config} FAILED: {type(e).__name__}: {e}", flush=True)
print("SUITE DONE", flush=True)
