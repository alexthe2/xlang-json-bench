use std::fs::File;
use std::io::{BufRead, BufReader};
use std::time::{Duration, Instant};

fn load_lines(path: &str) -> Vec<String> {
    let f = File::open(path).expect("open");
    let r = BufReader::new(f);
    r.lines().map(|l| l.unwrap()).collect()
}

fn bench<F: Fn(usize)>(label: &str, n: usize, secs: f64, f: F) {
    // warmup
    let warm_end = Instant::now() + Duration::from_secs(1);
    let mut i = 0usize;
    while Instant::now() < warm_end { f(i % n); i += 1; }
    // measure
    let end = Instant::now() + Duration::from_secs_f64(secs);
    let mut count = 0usize;
    while Instant::now() < end { f(count % n); count += 1; }
    println!("{:<22} {:>10.1} items/s", label, (count as f64)/secs);
}

fn main() {
    let path = std::env::args().nth(1).unwrap_or("/work/messages.ndjson".into());
    let lines = load_lines(&path);
    println!("dataset: {} items", lines.len());

    bench("rs serde_json parse", lines.len(), 3.0, |i| {
        let v: serde_json::Value = serde_json::from_str(&lines[i]).unwrap();
        std::hint::black_box(&v);
    });

    bench("rs simd-json parse ", lines.len(), 3.0, |i| {
        let mut bytes = lines[i].as_bytes().to_vec();
        let v: simd_json::BorrowedValue = simd_json::to_borrowed_value(&mut bytes).unwrap();
        std::hint::black_box(&v);
    });
}
