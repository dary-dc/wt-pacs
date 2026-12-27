//! QUIC transport knobs. Cubic with nothing else set is quinn's stock configuration byte for byte.

#[cfg(feature = "lab-levers")]
use crate::transport::bdp_cap::BdpCapConfig;
#[cfg(feature = "lab-levers")]
use crate::transport::bounded_classify::BoundedClassifyConfig;
use crate::transport::loss_bound::LossBoundConfig;
use crate::transport::restart::SlowStartRestartConfig;
use anyhow::{anyhow, Result};
use std::sync::Arc;
use std::time::Duration;
use wtransport::quinn::congestion::{BbrConfig, ControllerFactory, CubicConfig};
use wtransport::quinn::{AckFrequencyConfig, IdleTimeout, TransportConfig, VarInt};

/// Congestion controller. quinn's BBR is a port of quiche's BBRv1, not BBRv3.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Default, clap::ValueEnum)]
pub enum Congestion {
    Cubic,
    /// The default, with ranked streams. `docs/adr/stream-shape.md` §Adopted.
    #[default]
    Bbr,
    /// Cubic that restarts slow start after a silence instead of halving. `restart.rs`.
    CubicRestart,
    /// BBR under BBRv3's loss bound. `loss_bound.rs`.
    BbrBound,
    /// Lab only: `cubic-restart` skipping the cut on a loss that met no queue, under a 2 % loss bound a round. `bounded_classify.rs`.
    #[cfg(feature = "lab-levers")]
    CubicClassifyBound,
    /// Lab only: `cubic-restart` held to 2 BDPs until a drain round finds the queue is not ours. `bdp_cap.rs`.
    #[cfg(feature = "lab-levers")]
    CubicBdp2,
    /// Lab only: the same, held to 3 BDPs.
    #[cfg(feature = "lab-levers")]
    CubicBdp3,
}

impl Congestion {
    fn factory(self, initial_window: Option<u64>) -> Arc<dyn ControllerFactory + Send + Sync> {
        let (mut cubic, mut bbr) = (CubicConfig::default(), BbrConfig::default());
        if let Some(v) = initial_window {
            cubic.initial_window(v);
            bbr.initial_window(v);
        }
        let (cubic, bbr) = (Arc::new(cubic), Arc::new(bbr));
        match self {
            Self::Cubic => cubic,
            Self::Bbr => bbr,
            Self::CubicRestart => Arc::new(SlowStartRestartConfig::new(cubic)),
            Self::BbrBound => Arc::new(LossBoundConfig::new(bbr)),
            #[cfg(feature = "lab-levers")]
            Self::CubicClassifyBound => Arc::new(BoundedClassifyConfig::new(Arc::new(SlowStartRestartConfig::new(cubic)))),
            #[cfg(feature = "lab-levers")]
            Self::CubicBdp2 => Arc::new(BdpCapConfig::new(Arc::new(SlowStartRestartConfig::new(cubic)), 2.0)),
            #[cfg(feature = "lab-levers")]
            Self::CubicBdp3 => Arc::new(BdpCapConfig::new(Arc::new(SlowStartRestartConfig::new(cubic)), 3.0)),
        }
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::Cubic => "cubic",
            Self::Bbr => "bbr",
            Self::CubicRestart => "cubic-restart",
            Self::BbrBound => "bbr-bound",
            #[cfg(feature = "lab-levers")]
            Self::CubicClassifyBound => "cubic-classify-bound",
            #[cfg(feature = "lab-levers")]
            Self::CubicBdp2 => "cubic-bdp2",
            #[cfg(feature = "lab-levers")]
            Self::CubicBdp3 => "cubic-bdp3",
        }
    }
}

#[derive(Clone, Debug, PartialEq, clap::Args)]
pub struct TransportTuning {
    /// Lab only: set by `--send-window-bytes`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub send_window: Option<u64>,
    /// QUIC idle timeout.
    #[arg(long)]
    pub max_idle_timeout_ms: Option<u64>,
    /// Server-sent keep-alive, off by default; below both peers' idle timeouts to work. A browser
    /// has no such knob, so this is the only lever. docs/adr/transport-idle-sessions.md.
    #[arg(long)]
    pub keep_alive_interval_ms: Option<u64>,
    #[arg(long, value_enum, default_value_t)]
    pub congestion: Congestion,
    /// Bytes the controller may send before the first ACK; unset, each controller's own: docs/defaults.md.
    #[arg(long = "initial-window-bytes")]
    pub initial_window: Option<u64>,
    /// Lab only: set by `--initial-rtt-ms`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub initial_rtt_ms: Option<u64>,
    /// Lab only: set by `--segmentation-offload`, a flag of the `lab-levers` build.
    #[arg(skip = true)]
    pub segmentation_offload: bool,
    /// Lab only: set by `--packet-threshold`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub packet_threshold: Option<u32>,
    /// Lab only: set by `--time-threshold`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub time_threshold: Option<f32>,
    /// Lab only: set by `--peer-ack-every`, a flag of the `lab-levers` build.
    #[arg(skip)]
    pub peer_ack_every: Option<u64>,
}

#[cfg(test)]
impl Default for TransportTuning {
    fn default() -> Self {
        Self {
            send_window: None,
            max_idle_timeout_ms: None,
            keep_alive_interval_ms: None,
            congestion: Congestion::default(),
            initial_window: None,
            initial_rtt_ms: None,
            segmentation_offload: true,
            packet_threshold: None,
            time_threshold: None,
            peer_ack_every: None,
        }
    }
}

impl TransportTuning {
    pub fn to_transport_config(&self) -> Result<TransportConfig> {
        let mut tc = TransportConfig::default();

        if let Some(v) = self.send_window {
            tc.send_window(v);
        }
        if let Some(ms) = self.max_idle_timeout_ms {
            let idle = IdleTimeout::try_from(Duration::from_millis(ms))
                .map_err(|_| anyhow!("max_idle_timeout_ms {ms} out of range"))?;
            tc.max_idle_timeout(Some(idle));
        }
        if let Some(ms) = self.keep_alive_interval_ms {
            tc.keep_alive_interval(Some(Duration::from_millis(ms)));
        }
        if let Some(ms) = self.initial_rtt_ms {
            tc.initial_rtt(Duration::from_millis(ms));
        }
        tc.enable_segmentation_offload(self.segmentation_offload);
        if let Some(packets) = self.packet_threshold {
            tc.packet_threshold(packets);
        }
        if let Some(rtts) = self.time_threshold {
            tc.time_threshold(rtts);
        }
        if let Some(packets) = self.peer_ack_every {
            let threshold = VarInt::from_u64(packets.saturating_sub(1)).map_err(|_| anyhow!("peer_ack_every {packets} out of range"))?;
            tc.ack_frequency_config(Some(AckFrequencyConfig::default().ack_eliciting_threshold(threshold).clone()));
        }

        let factory = self.congestion.factory(self.initial_window);
        #[cfg(feature = "telemetry")]
        let factory = crate::record::cc_trace::traced(factory);
        tc.congestion_controller_factory(factory);
        Ok(tc)
    }

    pub fn describe(&self) -> String {
        let mut parts = Vec::new();
        if let Some(v) = self.send_window {
            parts.push(format!("send_window={v}"));
        }
        if let Some(v) = self.max_idle_timeout_ms {
            parts.push(format!("max_idle_timeout_ms={v}"));
        }
        if let Some(v) = self.keep_alive_interval_ms {
            parts.push(format!("keep_alive_interval_ms={v}"));
        }
        if let Some(v) = self.initial_window {
            parts.push(format!("initial_window={v}"));
        }
        if let Some(v) = self.initial_rtt_ms {
            parts.push(format!("initial_rtt_ms={v}"));
        }
        if let Some(v) = self.packet_threshold {
            parts.push(format!("packet_threshold={v}"));
        }
        if let Some(v) = self.time_threshold {
            parts.push(format!("time_threshold={v}"));
        }
        if !matches!(self.congestion, Congestion::Cubic) {
            parts.push(format!("congestion={}", self.congestion.as_str()));
        }
        if !self.segmentation_offload {
            parts.push("segmentation_offload=false".to_string());
        }
        if let Some(v) = self.peer_ack_every {
            parts.push(format!("peer_ack_every={v}"));
        }
        if parts.is_empty() {
            return "default".to_string();
        }
        parts.join(",")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// quinn's stock stack: the knob under test is then the only departure from it.
    fn stock() -> TransportTuning {
        TransportTuning { congestion: Congestion::Cubic, ..TransportTuning::default() }
    }

    /// `TransportTuning::default()`, the tests' fixture, is what the server runs with when no transport flag is given.
    #[test]
    fn no_transport_flag_parses_to_the_default_tuning() {
        #[derive(clap::Parser)]
        struct Flags {
            #[command(flatten)]
            tuning: TransportTuning,
        }
        let unset = <Flags as clap::Parser>::try_parse_from(["series-server"]).expect("no flags").tuning;
        assert_eq!(unset, TransportTuning::default());
        assert_eq!(unset.initial_window, None);
    }

    /// The default, BBR, starts at quinn's 240 000 bytes, Cubic at its 12 000, and the flag's 38 400 reaches every
    /// controller.
    #[test]
    fn the_initial_window_is_each_controller_s_unless_the_flag_sets_it() {
        let start = |t: TransportTuning| t.congestion.factory(t.initial_window).build(std::time::Instant::now(), 1200).initial_window();
        assert_eq!(start(TransportTuning::default()), 240_000);
        assert_eq!(start(stock()), 12_000);
        for congestion in [Congestion::Cubic, Congestion::Bbr, Congestion::CubicRestart, Congestion::BbrBound] {
            assert_eq!(start(TransportTuning { congestion, initial_window: Some(38_400), ..TransportTuning::default() }), 38_400);
        }
    }

    #[test]
    fn default_tuning_builds() {
        TransportTuning::default().to_transport_config().expect("builds");
    }

    #[test]
    fn every_knob_builds() {
        let t = TransportTuning {
            send_window: Some(32 << 20),
            max_idle_timeout_ms: Some(60_000),
            keep_alive_interval_ms: Some(20_000),
            congestion: Congestion::Bbr,
            initial_window: Some(32 * 1200),
            initial_rtt_ms: Some(100),
            segmentation_offload: false,
            packet_threshold: Some(6),
            time_threshold: Some(1.25),
            peer_ack_every: Some(10),
        };
        t.to_transport_config().expect("builds");
    }

    /// Every departure from quinn's stock stack is named in the banner, so a measured row cannot
    /// be mislabelled, and the stock stack names none. docs/transport/transport-conclusions.md §3.
    #[test]
    fn each_knob_set_is_named_in_the_banner() {
        assert_eq!(stock().describe(), "default");
        for (t, want) in [
            (TransportTuning { send_window: Some(1 << 20), ..stock() }, "send_window=1048576"),
            (TransportTuning { max_idle_timeout_ms: Some(60_000), ..stock() }, "max_idle_timeout_ms=60000"),
            (TransportTuning { keep_alive_interval_ms: Some(20_000), ..stock() }, "keep_alive_interval_ms=20000"),
            (TransportTuning { initial_window: Some(38_400), ..stock() }, "initial_window=38400"),
            (TransportTuning { initial_rtt_ms: Some(100), ..stock() }, "initial_rtt_ms=100"),
            (TransportTuning { peer_ack_every: Some(10), ..stock() }, "peer_ack_every=10"),
            (TransportTuning { segmentation_offload: false, ..stock() }, "segmentation_offload=false"),
            (TransportTuning { packet_threshold: Some(6), ..stock() }, "packet_threshold=6"),
            (TransportTuning { time_threshold: Some(1.25), ..stock() }, "time_threshold=1.25"),
        ] {
            assert!(t.describe().contains(want), "{} lacks {want}", t.describe());
            t.to_transport_config().expect("builds");
        }
    }

    /// An idle timeout quinn cannot encode stops the server at start rather than being dropped.
    #[test]
    fn an_idle_timeout_out_of_range_is_refused() {
        let t = TransportTuning { max_idle_timeout_ms: Some(u64::MAX), ..stock() };
        assert!(t.to_transport_config().is_err());
    }

    /// The default controller is BBR, not quinn's stock Cubic, and a run must say it carries it.
    #[test]
    fn the_default_controller_is_bbr() {
        let t = TransportTuning::default();
        assert_eq!(t.congestion, Congestion::Bbr);
        assert!(t.describe().contains("congestion=bbr"));
    }

    /// The loss bound is opt-in under its own name, a run on it says so, and the name builds it.
    #[test]
    fn the_loss_bound_is_named_and_builds() {
        let t = TransportTuning { congestion: Congestion::BbrBound, initial_window: Some(38_400), ..stock() };
        assert!(t.describe().contains("congestion=bbr-bound"));
        t.to_transport_config().expect("builds");
        let built = Congestion::BbrBound.factory(None).build(std::time::Instant::now(), 1200);
        assert!(built.into_any().downcast::<crate::transport::loss_bound::LossBound>().is_ok());
    }

    /// `cubic-classify-bound` wraps `cubic-restart`, so it differs from the release's start in the classifier and
    /// its bound alone, and the initial window reaches it.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn cubic_classify_bound_wraps_cubic_restart() {
        let built = Congestion::CubicClassifyBound.factory(Some(38_400)).build(std::time::Instant::now(), 1200);
        assert_eq!(built.initial_window(), 38_400);
        let bounded = built.into_any().downcast::<crate::transport::bounded_classify::BoundedClassify>();
        assert!(bounded.expect("a BoundedClassify").into_inner().into_any().downcast::<crate::transport::restart::SlowStartRestart>().is_ok());
    }

    /// `cubic-bdp2` and `cubic-bdp3` wrap `cubic-restart`, so they differ from the release's start in the cap alone,
    /// at gains 2 and 3, and the initial window reaches them.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn the_bdp_caps_wrap_cubic_restart() {
        for (arm, name) in [(Congestion::CubicBdp2, "cubic-bdp2"), (Congestion::CubicBdp3, "cubic-bdp3")] {
            assert_eq!(arm.as_str(), name);
            let built = arm.factory(Some(38_400)).build(std::time::Instant::now(), 1200);
            assert_eq!(built.initial_window(), 38_400);
            let cap = built.into_any().downcast::<crate::transport::bdp_cap::BdpCap>().expect("a BdpCap");
            assert_eq!(cap.gain(), if arm == Congestion::CubicBdp2 { 2.0 } else { 3.0 });
            assert!(cap.into_inner().into_any().downcast::<crate::transport::restart::SlowStartRestart>().is_ok());
        }
    }
}
