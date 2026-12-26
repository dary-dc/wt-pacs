// Appended to the template's app/build.gradle.kts by android/run.sh: what the plain shell's build adds
// (lab/page-whole/android/app/build.gradle.kts). SITE: the page's tree and transport file; LAB: the lab's scripts.
android {
    defaultConfig { minSdk = 26 }
    sourceSets["main"].assets.srcDirs(System.getenv("SITE") ?: "site", System.getenv("LAB") ?: "lab")
    androidResources { noCompress += listOf("wasm") }
}

dependencies {
    implementation("androidx.webkit:webkit:1.19.0-alpha04")
}
