plugins {
    id("com.android.application")
    kotlin("android")
}

android {
    namespace = "net.wtpacs.chosenquic"
    compileSdk = 36
    defaultConfig {
        applicationId = "net.wtpacs.chosenquic"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1"
        ndk { abiFilters += "x86_64" }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin { jvmToolchain(17) }

dependencies {
    implementation("dev.moq:web-transport:0.4.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.11.0")
}
