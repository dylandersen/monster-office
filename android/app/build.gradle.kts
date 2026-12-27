plugins {
    id("com.android.application") version "9.5.3"
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.21"
}
android {
    namespace = "office.monster"
    compileSdk { version = release(37) { minorApiLevel = 1 } }
    defaultConfig {
        applicationId = "office.monster"
        minSdk = 29
        targetSdk = 37
        versionCode = 1
        versionName = "0.4.0"
    }
    buildFeatures { compose = true }
    sourceSets["main"].assets.directories.add("build/clay")
}
val makeClay=tasks.register<Exec>("makeClay") {
    workingDir(rootDir)
    commandLine("node", "sculpt.mjs")
    inputs.files(fileTree("../..") { include("3d/*.js", "3d/models/**/*.glb", "avatar/*.js", "office/*.js", "android/*.mjs", "android/art/*.json", "android/art/**/*.webp") })
    outputs.dir(layout.buildDirectory.dir("clay"))
    outputs.file("build/loft.tsv")
    outputs.file("build/routes.tsv")
    outputs.file("build/loft-v5.json")
    outputs.file("build/rooms-v6.json")
}
tasks.named("preBuild") { dependsOn(makeClay) }
dependencies {
    implementation("androidx.activity:activity-compose:1.13.0")
    implementation("androidx.compose.material3:material3:1.5.0")
    implementation("androidx.compose.foundation:foundation:1.13.0")
    implementation("androidx.window:window:1.5.1")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20250517")
}
