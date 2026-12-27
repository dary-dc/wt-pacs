plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "net.wtpacs.pagewhole"
    compileSdk { version = release(37) { minorApiLevel = 0 } }
    defaultConfig {
        applicationId = "net.wtpacs.pagewhole"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "1"
    }
    // SITE: the page's tree and its transport file (lab/page-whole/android/run.sh); LAB: the lab's scripts.
    sourceSets["main"].assets.srcDirs(System.getenv("SITE") ?: "site", System.getenv("LAB") ?: "lab")
    androidResources { noCompress += listOf("wasm") }
    // lab/loopback-relay and lab/viewer-shell/android/carrier as cdylibs, each linked for 16 KB pages by the workflow.
    sourceSets["main"].jniLibs.srcDirs("jniLibs")
    // The carrier's Kotlin face, beside its Rust.
    sourceSets["main"].java.srcDirs("../../../viewer-shell/android/carrier/kotlin")
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.webkit:webkit:1.19.0-alpha04")
}
