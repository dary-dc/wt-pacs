plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "net.wtpacs.appshellprobe"
    compileSdk { version = release(37) { minorApiLevel = 0 } }
    defaultConfig {
        applicationId = "net.wtpacs.appshellprobe"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "1"
    }
    flavorDimensions += "cleartext"
    productFlavors {
        create("cleartextAllowed") {
            dimension = "cleartext"
            manifestPlaceholders["label"] = "App shell probe"
        }
        create("cleartextDefault") {
            dimension = "cleartext"
            applicationIdSuffix = ".cleartextdefault"
            manifestPlaceholders["label"] = "App shell probe, cleartext default"
        }
    }
    sourceSets["main"].assets.srcDirs("../page")
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.webkit:webkit:1.19.0-alpha04")
    testImplementation("junit:junit:4.13.2")
}
