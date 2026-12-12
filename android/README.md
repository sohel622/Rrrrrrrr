# Video Gallery — Android app

An offline Android app with its own video list. No internet permission: every clip
is bundled in `app/src/main/assets/videos/` and copied to internal storage on first
launch.

## What is in here

```
android/
  settings.gradle.kts        module setup and repositories
  build.gradle.kts           plugin versions (AGP 8.5.2, Kotlin 1.9.24)
  gradle.properties          AndroidX and Gradle settings
  app/build.gradle.kts       app config, dependencies
  app/src/main/AndroidManifest.xml
  app/src/main/java/ai/sarvam/videogallery/
    MainActivity.kt          gallery list
    PlayerActivity.kt        full screen player
    VideoAdapter.kt          list rows with generated thumbnails
    VideoRepository.kt       reads assets/videos.json, copies clips to storage
    Video.kt                 data class
  app/src/main/res/          layouts, colours, theme, icons
  app/src/main/assets/videos.json
  app/src/main/assets/videos/sample.mp4
```

## Adding a video

1. Drop the clip into `android/app/src/main/assets/videos/` (MP4, H.264).
2. Add an entry to `android/app/src/main/assets/videos.json`:

```json
{ "title": "My clip", "description": "What it shows", "file": "videos/my-clip.mp4" }
```

3. Commit and push — the workflow rebuilds the APK.

## Building the APK with GitHub Actions

The workflow `.github/workflows/android-apk.yml` builds on every push that touches
`android/`, and can be started by hand.

1. Open the **Actions** tab of the repository.
2. Pick **Build Android APK** on the left.
3. Press **Run workflow** → **Run workflow** (branch `main`).
4. When the run finishes, open it and download **video-gallery-apk** from the
   *Artifacts* section at the bottom.
5. Unzip the download and install `app-debug.apk` on the phone. Android will ask you
   to allow installing from unknown sources, because the APK is signed with a debug
   key.

Build settings used by the workflow: JDK 17 (Temurin), Gradle 8.7, `gradle assembleDebug`.

## Building locally

```bash
cd android
gradle assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

Requires JDK 17 and the Android SDK (compileSdk 34).
