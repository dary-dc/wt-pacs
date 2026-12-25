//! The system's word on the network path on iOS: Network.framework's C interface, its handler a block.

use block2::RcBlock;
use std::ffi::c_void;
use std::sync::atomic::{AtomicBool, Ordering};

#[link(name = "Network", kind = "framework")]
extern "C" {
    fn nw_path_monitor_create() -> *mut c_void;
    fn nw_path_monitor_set_update_handler(monitor: *mut c_void, handler: &block2::Block<dyn Fn(*mut c_void)>);
    fn nw_path_monitor_set_queue(monitor: *mut c_void, queue: *mut c_void);
    fn nw_path_monitor_start(monitor: *mut c_void);
}

extern "C" {
    fn dispatch_get_global_queue(identifier: isize, flags: usize) -> *mut c_void;
}

/// Every path update after the first is a change; the monitor lives as long as the app.
pub fn listen() {
    let first = AtomicBool::new(true);
    let handler = RcBlock::new(move |_path: *mut c_void| {
        let changed = !first.swap(false, Ordering::AcqRel);
        crate::heard(if changed { "the path changed" } else { "the first path" }, changed);
    });
    // SAFETY: the monitor is never released; the handler block is copied by nw_path_monitor_set_update_handler.
    unsafe {
        let monitor = nw_path_monitor_create();
        nw_path_monitor_set_update_handler(monitor, &handler);
        nw_path_monitor_set_queue(monitor, dispatch_get_global_queue(0, 0));
        nw_path_monitor_start(monitor);
    }
}
