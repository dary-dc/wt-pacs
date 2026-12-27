//! The want order of `client/native/src/view.rs`, behind a Valdi Rust module.
use planner::__valdi_core::Array;
use planner::{PlannerModule, register_planner};

#[derive(Default)]
struct Planner;

impl PlannerModule for Planner {
    fn want(&self, shown: f64, count: f64) -> Result<Array<f64>, String> {
        let (shown, count) = (shown as i64, count.max(0.0) as i64);
        let mut order: Vec<i64> = (0..count).collect();
        order.sort_by_key(|&i| ((i - shown).abs(), i < shown));
        Ok(Array::from_vec(order.into_iter().map(|i| i as f64).collect()))
    }

    fn keep(&self, line: &str) -> Result<(), String> {
        let home = std::env::var("HOME").map_err(|e| e.to_string())?;
        std::fs::write(std::path::Path::new(&home).join("Documents/planner.txt"), line).map_err(|e| e.to_string())
    }
}

register_planner!(Planner::default);
