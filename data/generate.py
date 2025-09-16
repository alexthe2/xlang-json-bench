import argparse, json, math, random, time
from dataclasses import dataclass, asdict
from typing import List, Tuple

@dataclass
class RegistrationMessage:
    sensor_id: str
    sensor_type: List[str]
    location: Tuple[float, float]

@dataclass
class TemperatureReading:
    sensor_id: str
    timestamp: float
    temperature_celsius: float

@dataclass
class SensorReading:
    temperature_reading: TemperatureReading | None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200_000)
    ap.add_argument("--out", default="/work/messages.ndjson")
    args = ap.parse_args()

    random.seed(42)
    base_ts = time.time()
    with open(args.out, "w", encoding="utf-8") as f:
        for i in range(args.n):
            if i % 5 == 0:
                payload = asdict(RegistrationMessage(
                    sensor_id=f"S{i:08d}",
                    sensor_type=["thermistor", "indoor"] if i % 3 else ["rtd", "outdoor"],
                    location=(random.uniform(-90, 90), random.uniform(-180, 180)),
                ))
                kind = "registration"
            else:
                payload = asdict(SensorReading(
                    temperature_reading=TemperatureReading(
                        sensor_id=f"S{i:08d}",
                        timestamp=base_ts + i * 0.5,
                        temperature_celsius=round(20 + 10*math.sin(i/50.0) + random.uniform(-0.2, 0.2), 3),
                    )
                ))
                kind = "reading"

            msg = {
                "kind": kind,
                "payload": payload,
                "sequence_src": "sensor-stream-A",
                "sequence_nr": i,
            }
            f.write(json.dumps(msg, separators=(",", ":")) + "\n")

if __name__ == "__main__":
    main()
