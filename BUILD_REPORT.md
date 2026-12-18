# Minimal ONNX Runtime Android build

Completed on Windows. The three requested deliverables are in `output/`.

| Item | Exact bytes |
| --- | ---: |
| onnxruntime-android-minimal.aar | 1,410,321 |
| jni/arm64-v8a/libonnxruntime.so inside the AAR | 3,227,600 |
| jni/arm64-v8a/libonnxruntime4j_jni.so inside the AAR | 73,432 |
| cavaalign.ort | 15,777,504 |
| cavaalign.required_operators.config | 496 |

Python ONNX Runtime and native source: **1.20.1**, tag `v1.20.1`, commit `5c1b7ccbff7e5141c1da7a9d963d660e5741c319`. Python 3.11.18, ONNX 1.17.0, JDK 17.0.13, CMake 3.31.6, Gradle 8.7, Android NDK 27.0.12077973. Android SDK: `E:/android_studio_stuff/sdk`.

Build: `arm64-v8a`, Android API 24, MinSizeRel, extended minimal, operator configuration enabled, ML operators and RTTI disabled, native unit tests disabled. No fallback to a full-operator runtime was used. The CMake cache confirms MINIMAL_BUILD, EXTENDED_MINIMAL_BUILD and REDUCED_OPS_BUILD are ON. Both native libraries have ELF load segment alignment of 16 KiB.

Conversion used `--optimization_style Fixed --target_platform arm` to produce the exact requested model/config names and avoid x86-specific NCHWc optimization.

## Verification

- The original ONNX and converted ORT model produced identical outputs on Windows for one seeded 16,000-sample input: maximum absolute error 0.
- The final release AAR passed ZIP integrity, manifest, ABI, Java classes, JNI library and consumer R8 rule checks. Manifest minSdkVersion is 24. Only arm64-v8a JNI libraries are present.
- Java classes and both libraries extracted from the final AAR loaded on the connected ARM64 Android device. The model executed successfully, with log_probs shape `[1, 49, 29]`, out_lengths 49 and finite outputs.
- A separate ORT model using unrequested `Sin` was rejected with `ORT_NOT_IMPLEMENTED`, confirming that the operator reduction is effective.
- Android/Windows comparison on the same input: maximum absolute log-probability difference 0.15265465; mean 0.02780211. Maximum absolute probability difference 0.0003550053; mean 0.0000026396. Argmax agreed for all 49 frames. A strict log-probability allclose check (rtol=0.01, atol=0.02) did not pass for 3/1421 elements; numerical identity across these platforms is not claimed. A full Android 1.20.1 reference AAR was unavailable in official Maven Central, so same-version full/minimal Android numerical parity was not established. These checks use synthetic input, not speech accuracy evaluation.

## Build and source notes

All native compilation, Python environments and usable sources are in `C:/ort`. No Android application repository was modified. Initial temporary attempts in the original workspace were retained after automatic tool approval review blocked their optional deletion.

Git/source archive transfers repeatedly stalled. Required source files were obtained from the official repositories at the specified tags/commit and checked against Git blob hashes. Required dependency sources were fetched at the exact versions in upstream deps.txt and checked against Git blob hashes. Standard upstream dependency patches were applied manually for dependency source overrides. The Eigen archive differed from the old ZIP checksum; its complete Eigen and unsupported header trees were independently matched to the GitLab commit's Git tree hashes before use.

Host/build adjustments: Windows Gradle batch launcher with cached Gradle 8.7, explicit NDK r27 for Android packaging, JNI ELF load alignment of 16 KiB, and consumer R8 rules preserving JNI class names. CMake's Android packaging task is now assembleRelease for future rebuilds. The completed build also passed the upstream Java Gradle build/check tasks before this packaging-only task adjustment.

Rebuild: `C:/ort/run-build.cmd`. Incremental native build: `C:/ort/resume-build.cmd`. Logs: `C:/ort/build.log`, `C:/ort/resume-build.log`, `C:/ort/final-build.log`. Source verification logs: `C:/ort/fetch-source.log`, `C:/ort/fetch-deps-source.log`. Device smoke test source/log/results: `C:/ort/smoke/`. Dependency source provenance: `C:/ort/deps/manifest.json`.

Integration instructions: [INTEGRATION.md](INTEGRATION.md). Machine-readable sizes, SHA-256 values and verification results: [build-result.json](build-result.json).
