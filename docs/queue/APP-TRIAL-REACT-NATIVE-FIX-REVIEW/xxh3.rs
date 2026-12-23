fn main() { for p in std::env::args().skip(1) { let b = std::fs::read(&p).unwrap(); println!("{:016x} {}", xxhash_rust::xxh3::xxh3_64(&b), p); } }
