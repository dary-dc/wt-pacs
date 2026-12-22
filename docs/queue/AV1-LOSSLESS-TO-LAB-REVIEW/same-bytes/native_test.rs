
#[cfg(test)]
mod same_bytes_review {
    use super::Decoder;
    #[test]
    fn same_bytes_dump() {
        let Ok(list) = std::env::var("SAMEBYTES") else { return };
        let out = std::path::PathBuf::from(std::env::var("SAMEBYTES_OUT").unwrap());
        std::fs::create_dir_all(&out).unwrap();
        for line in std::fs::read_to_string(list).unwrap().lines() {
            let mut it = line.split(' ');
            let name = it.next().unwrap();
            let meta = std::fs::read_to_string(it.next().unwrap()).unwrap();
            let mut d = match Decoder::new(&meta) {
                Ok(d) => d,
                Err(e) => { std::fs::write(out.join(format!("{name}.new.err")), format!("{e:#}")).unwrap(); continue }
            };
            for (i, f) in it.enumerate() {
                match d.decode(&std::fs::read(f).unwrap()) {
                    Ok(v) => std::fs::write(out.join(format!("{name}.{i:03}.bin")), v).unwrap(),
                    Err(e) => std::fs::write(out.join(format!("{name}.{i:03}.err")), format!("{e:#}")).unwrap(),
                }
            }
        }
    }
}
