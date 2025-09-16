# Dockerfile.cpp
FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    g++ make python3 ca-certificates \
    nlohmann-json3-dev rapidjson-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /work
COPY data/generate.py /work/data/generate.py
COPY cpp/bench.cpp /work/cpp/bench.cpp

RUN g++ -O3 -march=native -pipe /work/cpp/bench.cpp -o /work/cpp/bench

ENV N=200000 FILE=/work/messages.ndjson
CMD bash -lc '[[ -f "$FILE" ]] || python3 /work/data/generate.py --n "$N" --out "$FILE"; \
              /work/cpp/bench "$FILE"'
