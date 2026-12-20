# Android integration: CavaAlign + compact SCNet

One `onnxruntime-android-minimal.aar` supports both models, with ONNX Runtime 1.20.1, arm64-v8a, API 24+ and 16 KiB ELF LOAD alignment.

1. Replace the **entire AAR** in `app/libs/` with `output/onnxruntime-android-minimal.aar`. The compact SCNet graph needs an additional operator; replacing only the model or the standalone JNI wrapper is insufficient.
2. Remove the Maven dependency `com.microsoft.onnxruntime:onnxruntime-android` and configure:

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

3. Use the paired **ORT-format** model files:

| Model | File | Input | Output |
| --- | --- | --- | --- |
| CavaAlign | `output/cavaalign.ort` | waveform `[batch,samples]` float32, lengths `[batch]` int64 | log_probs and out_lengths |
| SCNet | `output/scnet.int8.ort` | mix_spec `[1,4,2049,476]` float32 | stems_spec `[1,16,2049,476]` float32 |

CavaAlign's file is unchanged. The SCNet file is now **13,379,744 bytes**, replacing the previous 45,796,768-byte export. Keep the existing spectrogram preprocessing/postprocessing; this model does not take raw PCM. The updated AAR also accepts the prior expanded ORT export.

For downloaded model files:

```kotlin
val environment = OrtEnvironment.getEnvironment()
val scnetSession = environment.createSession(scnetOrtFile.absolutePath)
val cavaalignSession = environment.createSession(cavaalignOrtFile.absolutePath)
```

For an asset:

```kotlin
val modelBytes = context.assets.open("scnet.int8.ort").use { it.readBytes() }
val session = environment.createSession(modelBytes, sessionOptions)
```

The compact export retains INT8 weight storage without a new quantization pass. Numerical checks passed on three inputs. In the small paired benchmark it was about 1.8% slower than the expanded ORT on Android and 5.2% slower than the original ONNX on Windows; it is not guaranteed to have exactly identical speed or output bits. See BUILD_REPORT.md.

For future compact conversions, use `tools/convert_scnet_compact.py` with onnxruntime==1.20.1 and onnx==1.17.0. Default conversion re-enables constant folding and can expand the file again. Rebuild the shared AAR with `output/required_operators.config`. Per-model configs remain available for single-model libraries. Build workspace: `C:/ort`; command: `C:/ort/run-build.cmd`.
