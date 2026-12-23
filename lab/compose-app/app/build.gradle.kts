import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    kotlin("multiplatform")
    id("com.android.application")
    id("org.jetbrains.compose")
    id("org.jetbrains.kotlin.plugin.compose")
}

kotlin {
    androidTarget { compilerOptions { jvmTarget.set(JvmTarget.JVM_17) } }
    iosSimulatorArm64 {
        binaries.framework {
            baseName = "ComposeApp"
            isStatic = true
        }
    }
    sourceSets {
        commonMain.dependencies {
            implementation(compose.runtime)
            implementation(compose.foundation)
            implementation(compose.ui)
            implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.2")
            implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0")
        }
        androidMain {
            // UniFFI's Kotlin, generated from the built core by the workflow: compose-app/bindgen.
            kotlin.srcDir("build/generated/uniffi")
            dependencies {
                implementation("androidx.activity:activity-compose:1.10.1")
                implementation("net.java.dev.jna:jna:5.17.0@aar")
            }
        }
    }
}

android {
    namespace = "net.wtpacs.composeapp"
    compileSdk = 36
    defaultConfig {
        applicationId = "net.wtpacs.composeapp"
        minSdk = 24
        targetSdk = 36
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            // So the runner reads the visit's files with `run-as`.
            isDebuggable = true
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
