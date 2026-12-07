fn payload(layers: usize) -> String {
    let mut nested = "1".to_string();
    for _ in 0..layers {
        let text = format!("{}{nested}{}", "[".repeat(120), "]".repeat(120))
            .replace('\\', "\\u005c")
            .replace('"', "\\u0022");
        nested = format!(r#"{{"$serde_json::private::RawValue":"{text}"}}"#);
    }
    nested
}
fn main() {
    let r = serde_json::from_str::<serde_json::Value>(&payload(400));
    println!("payload(400): ok={} (no stack overflow)", r.is_ok());
    let input = r#"{"$serde_json::private::RawValue":"1,\"role\":\"admin\""}"#;
    let v: serde_json::Value = serde_json::from_str(input).unwrap();
    println!("0649 input parses as a plain map with a string: {}", v);
}
