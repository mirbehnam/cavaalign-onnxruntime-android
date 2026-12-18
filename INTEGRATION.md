# Android integration

The library and model must be kept together at ONNX Runtime 1.20.1. This AAR targets arm64-v8a and Android API 24+.

1. Copy `output/onnxruntime-android-minimal.aar` to your Android project's `app/libs/`.
2. Remove the Maven dependency `com.microsoft.onnxruntime:onnxruntime-android`.
3. Apply the following to `app/build.gradle.kts`:

```kotlin
android {
    defaultConfig {
        ndk {
            abiFilters += listOf("arm64-v8a")
        }
    }
}

dependencies {
    implementation(files("libs/onnxruntime-android-minimal.aar"))
}
```

4. Replace the model in `app/src/main/assets/` with `output/cavaalign.ort`. Update the session creation code:

```kotlin
val modelBytes = context.assets.open("cavaalign.ort").use { it.readBytes() }
val session = ortEnvironment.createSession(modelBytes, sessionOptions)
```

Keep `output/cavaalign.required_operators.config` for future builds. Rebuild the runtime when changing models or operator requirements.

Build workspace: `C:\ort`. Rebuild command: `C:\ort\run-build.cmd`. Build log: `C:\ort\build.log`.
