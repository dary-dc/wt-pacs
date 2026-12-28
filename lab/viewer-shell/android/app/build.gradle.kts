plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "net.wtpacs.viewershell"
    compileSdk { version = release(37) { minorApiLevel = 0 } }
    defaultConfig {
        applicationId = "net.wtpacs.viewershell"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "1"
    }
    // SITE: the tree lab/viewer-shell/serve.sh writes; DRIVE: a folder holding drive.js alone (android/run.sh).
    sourceSets["main"].assets.srcDirs(System.getenv("SITE") ?: "site", System.getenv("DRIVE") ?: "drive")
    androidResources { noCompress += listOf("wasm") }
    // The native part, lab/viewer-shell/android/carrier, built for the ABI by the workflow.
    sourceSets["main"].jniLibs.srcDirs("jniLibs")
    // The native part's Kotlin face, beside its Rust and shared with lab/page-whole/android.
    sourceSets["main"].java.srcDirs("../carrier/kotlin")
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.webkit:webkit:1.19.0-alpha04")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
}
