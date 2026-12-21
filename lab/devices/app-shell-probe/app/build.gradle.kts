plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "net.wtpacs.appshellprobe"
    compileSdk = 36
    defaultConfig {
        applicationId = "net.wtpacs.appshellprobe"
        minSdk = 26
        targetSdk = 36
        versionCode = 1
        versionName = "1"
    }
    sourceSets["main"].assets.srcDirs("../page")
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.webkit:webkit:1.18.0")
    testImplementation("junit:junit:4.13.2")
}
