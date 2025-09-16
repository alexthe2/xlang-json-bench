import argparse, gc, json, time

try:
    import orjson
except Exception:
    orjson = None

try:
    import msgspec
    from msgspec import json as msgjson
except Exception:
    msgspec = None
    msgjson = None

try:
    import rapidjson as pyrapidjson  # python-rapidjson
except Exception:
    pyrapidjson = None

WARMUP_S = 1.0
RUN_S = 3.0

if msgspec:
    class TemperatureReading(msgspec.Struct):
        sensor_id: str
        timestamp: float
        temperature_celsius: float

    class RegistrationMessage(msgspec.Struct, tag=True):
        sensor_id: str
        sensor_type: list[str]
        location: tuple[float, float]

    class SensorReading(msgspec.Struct, tag=True):
        temperature_reading: TemperatureReading | None

    class Message(msgspec.Struct):
        kind: str
        payload: RegistrationMessage | SensorReading
        sequence_src: str
        sequence_nr: int

def time_loop(fn, label, items):
    # warmup
    end = time.perf_counter() + WARMUP_S
    i = 0
    while time.perf_counter() < end:
        fn(items[i % len(items)])
        i += 1
    gc.collect()
    # measure
    count = 0
    start = time.perf_counter()
    end = start + RUN_S
    i = 0
    while time.perf_counter() < end:
        fn(items[i % len(items)])
        i += 1
        count += 1
    elapsed = time.perf_counter() - start
    print(f"{label:26s} {count/elapsed:10.1f} items/s")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="/work/messages.ndjson")
    args = ap.parse_args()

    with open(args.file, "rb") as f:
        lines = f.read().splitlines()

    time_loop(lambda b: json.loads(b), "py json.loads", lines)

    if orjson:
        time_loop(lambda b: orjson.loads(b), "py orjson.loads", lines)

    if msgspec:
        dec = msgjson.Decoder()
        time_loop(lambda b: dec.decode(b), "py msgspec.json decode", lines)

    if pyrapidjson:
        time_loop(lambda b: pyrapidjson.loads(b), "py rapidjson.loads", lines)

    print(f"dataset: {len(lines)} items")

if __name__ == "__main__":
    main()
