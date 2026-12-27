use clap::Parser;
use series_server::{run_server, ServeConfig};
use tracing_subscriber::EnvFilter;

#[derive(Parser)]
#[command(name = "series-server")]
struct Args {
    #[command(flatten)]
    serve: ServeConfig,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    tracing_subscriber::fmt()
        .with_env_filter(EnvFilter::from_default_env().add_directive("series_server=info".parse()?))
        .init();

    rustls::crypto::ring::default_provider()
        .install_default()
        .map_err(|_| anyhow::anyhow!("rustls crypto provider already installed"))?;

    let stop = async {
        shutdown_signal().await;
        tracing::info!("shutdown signal received");
    };
    run_server(Args::parse().serve, stop).await?;
    // Lab builds: write the telemetry report before the process goes away. The harvest
    // sends SIGTERM between runs; without this the drain thread dies with its rows.
    #[cfg(feature = "telemetry")]
    series_server::record::flush_on_exit();
    Ok(())
}

/// Resolves on SIGINT or SIGTERM.
async fn shutdown_signal() {
    use tokio::signal::unix::{signal, SignalKind};
    let mut term = match signal(SignalKind::terminate()) {
        Ok(stream) => stream,
        Err(err) => {
            tracing::warn!(%err, "SIGTERM handler unavailable; SIGINT only");
            let _ = tokio::signal::ctrl_c().await;
            return;
        }
    };
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {}
        _ = term.recv() => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use series_server::{Congestion, TransportTuning};

    fn parse(flags: &[&str]) -> ServeConfig {
        Args::try_parse_from([&["series-server", "--series", "s.sbnd"], flags].concat()).expect("parses").serve
    }

    /// BBR is the default controller; the restart after a silence stays a flag. docs/adr/stream-shape.md §Adopted.
    #[test]
    fn the_default_controller_is_bbr() {
        assert_eq!(parse(&[]).tuning.congestion, Congestion::Bbr);
        assert_eq!(parse(&["--congestion", "cubic-restart"]).tuning.congestion, Congestion::CubicRestart);
        assert_eq!(parse(&["--congestion", "cubic"]).tuning.congestion, Congestion::Cubic);
        assert_eq!(parse(&["--congestion", "bbr-bound"]).tuning.congestion, Congestion::BbrBound);
    }

    /// `cubic-classify-bound` is the lab's: a build without `lab-levers` refuses the flag.
    #[cfg(not(feature = "lab-levers"))]
    #[test]
    fn the_default_build_has_no_cubic_classify_bound() {
        let flags = ["series-server", "--series", "s.sbnd", "--congestion", "cubic-classify-bound"];
        assert!(Args::try_parse_from(flags).is_err());
    }

    /// Under `lab-levers` the flag names the candidate.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn cubic_classify_bound_parses_under_lab_levers() {
        assert_eq!(parse(&["--congestion", "cubic-classify-bound"]).tuning.congestion, Congestion::CubicClassifyBound);
    }

    /// The BDP caps are the lab's: a build without `lab-levers` refuses both.
    #[cfg(not(feature = "lab-levers"))]
    #[test]
    fn the_default_build_has_no_bdp_cap() {
        for arm in ["cubic-bdp2", "cubic-bdp3"] {
            assert!(Args::try_parse_from(["series-server", "--series", "s.sbnd", "--congestion", arm]).is_err(), "{arm}");
        }
    }

    /// Under `lab-levers` each gain is its own `--congestion` value.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn the_bdp_caps_parse_under_lab_levers() {
        assert_eq!(parse(&["--congestion", "cubic-bdp2"]).tuning.congestion, Congestion::CubicBdp2);
        assert_eq!(parse(&["--congestion", "cubic-bdp3"]).tuning.congestion, Congestion::CubicBdp3);
    }

    /// A server serves `--series` or `--root`, never both and never neither; `--root` takes no
    /// flag that sizes itself to one series.
    #[test]
    fn root_and_series_are_exclusive_and_one_is_required() {
        let args = |flags: &[&str]| Args::try_parse_from([&["series-server"], flags].concat());
        assert_eq!(args(&["--root", "r"]).expect("parses").serve.root.as_deref(), Some(std::path::Path::new("r")));
        assert!(args(&["--series", "s.sbnd", "--root", "r"]).is_err(), "both parsed");
        assert!(args(&[]).is_err(), "neither parsed");
        assert!(args(&["--root", "r", "--force-pool-reads"]).is_err(), "a per-series flag parsed under --root");
    }

    /// Every transport flag `lab/` passes still parses, under its old name, into its field.
    #[test]
    fn every_transport_flag_the_lab_passes_parses() {
        let flags = [
            "--max-idle-timeout-ms", "2",
            "--keep-alive-interval-ms", "3",
            "--congestion", "bbr",
            "--initial-window-bytes", "4",
        ];
        let tuning = TransportTuning {
            send_window: None,
            max_idle_timeout_ms: Some(2),
            keep_alive_interval_ms: Some(3),
            congestion: Congestion::Bbr,
            initial_window: Some(4),
            initial_rtt_ms: None,
            segmentation_offload: true,
            packet_threshold: None,
            time_threshold: None,
            peer_ack_every: None,
        };
        assert_eq!(parse(&flags).tuning, tuning);
    }

    /// A build without `lab-levers` refuses each of its flags.
    #[cfg(not(feature = "lab-levers"))]
    #[test]
    fn the_default_build_refuses_every_lab_lever() {
        let flags = [
            &["--force-pool-reads"][..], &["--hold-sessions"], &["--segmentation-offload", "false"],
            &["--send-window-follows-cwnd"],
            &["--advise-tile-names"],
            &["--send-window-bytes", "1"], &["--initial-rtt-ms", "5"],
            &["--packet-threshold", "6"], &["--time-threshold", "1.25"],
        ];
        for flag in flags {
            assert!(Args::try_parse_from([&["series-server", "--series", "s.sbnd"], flag].concat()).is_err(), "{flag:?} parsed");
        }
    }

    /// The flags lab/host/arms.sh switches parse under `--root`, the lab host's deploy, on a `lab-levers` build.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn lab_lever_arms_parse_under_root() {
        let flags = ["--send-window-follows-cwnd", "--congestion", "bbr", "--initial-window-bytes", "38400"];
        let serve = Args::try_parse_from([&["series-server", "--root", "r"][..], &flags].concat()).expect("parses").serve;
        assert!(serve.lab.send_window_follows_cwnd);
        assert_eq!((serve.tuning.congestion, serve.tuning.initial_window), (Congestion::Bbr, Some(38400)));
    }

    /// Under `lab-levers` every lever the lab passes parses into its field.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn every_lab_lever_parses_under_its_feature() {
        use series_server::LabLevers;
        assert_eq!(parse(&[]).lab, LabLevers::default());
        let flags = [
            "--force-pool-reads", "--hold-sessions", "--segmentation-offload", "false",
            "--send-window-follows-cwnd",
            "--advise-tile-names",
            "--send-window-bytes", "1", "--initial-rtt-ms", "5",
            "--packet-threshold", "6", "--time-threshold", "1.25", "--peer-ack-every", "10",
        ];
        let lab = LabLevers {
            force_pool_reads: true,
            hold_sessions: true,
            segmentation_offload: false,
            send_window_follows_cwnd: true,
            advise_tile_names: true,
            send_window_bytes: Some(1),
            initial_rtt_ms: Some(5),
            packet_threshold: Some(6),
            time_threshold: Some(1.25),
            peer_ack_every: Some(10),
        };
        let args = parse(&flags);
        assert_eq!(args.lab, lab);
    }
}
