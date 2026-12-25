//! The app's start on Android, and the system's word on the default network: `NetworkCallback` is a Java class to
//! extend (`android/NetworkWord.java`), loaded from the APK and given its native method here.

use jni::objects::{JClass, JObject};
use jni::{JNIEnv, JavaVM, NativeMethod};
use std::ffi::c_void;

#[no_mangle]
fn android_main(app: slint::android::AndroidApp) {
    let files = app.internal_data_path().unwrap_or_else(|| "/data/local/tmp".into());
    let (vm, activity) = (app.vm_as_ptr(), app.activity_as_ptr());
    let started = slint::android::init(app).map_err(anyhow::Error::from).and_then(|_| {
        listen(vm, activity).map_err(|e| anyhow::anyhow!("the network's word: {e}"))?;
        crate::run(files.clone())
    });
    if let Err(e) = started {
        let _ = std::fs::write(files.join("error.txt"), format!("{e:#}"));
    }
}

fn listen(vm: *mut c_void, activity: *mut c_void) -> jni::errors::Result<()> {
    // SAFETY: android-activity's JavaVM and its global reference to the activity, both alive for the process.
    let vm = unsafe { JavaVM::from_raw(vm.cast()) }?;
    let mut env = vm.attach_current_thread()?;
    let activity = unsafe { JObject::from_raw(activity.cast()) };
    let loader = env.call_method(&activity, "getClassLoader", "()Ljava/lang/ClassLoader;", &[])?.l()?;
    let name = env.new_string("net.wtpacs.rustapp.NetworkWord")?;
    let class: JClass = env.call_method(&loader, "loadClass", "(Ljava/lang/String;)Ljava/lang/Class;", &[(&name).into()])?.l()?.into();
    let method = NativeMethod { name: "changed".into(), sig: "()V".into(), fn_ptr: changed as *mut c_void };
    env.register_native_methods(&class, &[method])?;
    let word = env.new_object(&class, "()V", &[])?;
    let service = env.new_string("connectivity")?;
    let manager = env.call_method(&activity, "getSystemService", "(Ljava/lang/String;)Ljava/lang/Object;", &[(&service).into()])?.l()?;
    let signature = "(Landroid/net/ConnectivityManager$NetworkCallback;)V";
    env.call_method(&manager, "registerDefaultNetworkCallback", signature, &[(&word).into()])?;
    Ok(())
}

extern "system" fn changed(_env: JNIEnv, _class: JClass) {
    crate::heard("the default network is another", true);
}
