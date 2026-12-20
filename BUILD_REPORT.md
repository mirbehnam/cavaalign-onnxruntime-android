# Minimal ONNX Runtime Android: CavaAlign + compact SCNet

The shared Android AAR supports **CavaAlign, compact SCNet, and the previous expanded SCNet ORT model**. Built on Windows on 2026-12-21 with Python/native ONNX Runtime **1.20.1**, tag `v1.20.1`, source commit `5c1b7ccbff7e5141c1da7a9d963d660e5741c319`.

| Deliverable | Exact bytes |
| --- | ---: |
| output/onnxruntime-android-minimal.aar | 1,512,922 |
| jni/arm64-v8a/libonnxruntime.so inside AAR | 3,529,408 |
| jni/arm64-v8a/libonnxruntime4j_jni.so inside AAR | 73,432 |
| output/cavaalign.ort | 15,777,504 |
| output/scnet.int8.ort (compact) | 13,379,744 |
| scnet.int8.onnx (original) | 12,900,277 |
| previous expanded SCNet ORT (backup under C:/ort) | 45,796,768 |

The compact ORT is about **70.8% smaller** than the expanded ORT and about **3.7% larger** than the original ONNX because of format/graph overhead. Both model files and their per-model configs, the shared `required_operators.config`, and the extracted JNI wrapper are in `output/`.

## Compact conversion

The source stores weights as INT8 and uses Cast/scaling operations before floating-point layers. Default fixed optimization folded those operations into FLOAT32 initializers, enlarging the first ORT export. The current conversion disables **ConstantFolding** and the x86-specific **NchwcTransformer**, while retaining other optimizations. All 10,432,512 bytes of INT8 initializer storage and the source FLOAT16 initializers remain preserved. No new quantization or reduced arithmetic precision was introduced.

The AAR was rebuilt with the actual compact-model requirements, including ConstantOfShape. Use **the updated model and AAR together**: the earlier shared AAR did not contain that extra kernel. The current allowlist is exactly the union of CavaAlign and compact SCNet requirements; it also covers the old expanded SCNet graph. No full-operator fallback was used.

## Numerical and speed comparison

Three identical input tensors were evaluated: seeded Gaussian input, silence, and a normalized stereo STFT of synthetic 220/440 Hz and 330/660 Hz tones (44.1 kHz, FFT 4096, hop 1024). Every model input is float32 `[1,4,2049,476]`; output is `[1,16,2049,476]` (15,605,184 values per case).

| Platform and reference | Reference median | Compact median | Compact time difference |
| --- | ---: | ---: | ---: |
| Windows: original ONNX vs compact ORT | 2.482 s | 2.610 s | +5.2% |
| ARM64 Android: expanded ORT vs compact ORT | 5.168 s | 5.260 s | +1.8% |

Both comparisons used four intra-op threads, warm models, three timed runs per model, and alternating execution order. Android also used one explicit warm-up per model. The reported medians exclude model loading, preprocessing, output comparison and disk I/O. They describe this small benchmark, not a guarantee of identical speed on every device or input. Android load times in this run were 0.145 s expanded and 0.067 s compact.

All three numerical cases passed allclose with rtol 1e-4 and atol 1e-4. Maximum absolute differences on Windows vs the original ONNX were 1.015e-6 (Gaussian), 1.075e-6 (silence), and 1.907e-6 (stereo tones). On Android vs the expanded ORT, they were 1.336e-6, 1.090e-6, and 1.961e-6 respectively; none of the 46,815,552 compared values exceeded tolerance. These are tiny floating-point differences, not byte-identical SCNet outputs. The numerical difference SNR was about 98.5-122.5 dB; this is not a music-separation quality SDR score.

The Android reference is the previous expanded ORT, not direct ONNX loading: this minimal AAR accepts ORT models. The expanded export had previously matched the original ONNX exactly on Windows. The direct original-ONNX comparison was performed on Windows with ORT 1.20.1; compact loading disabled further graph optimization to preserve the same execution graph used by the minimal runtime.

Tests used synthetic inputs, not a real-music listening study or a separation-quality benchmark. The evidence supports close numerical equivalence with a small measured runtime cost; it does not prove bit-identical output or exactly equal speed for all media.

## CavaAlign and binary compatibility

- CavaAlign's ORT file and per-model operator config were retained byte-for-byte.
- CavaAlign ran through the new AAR on the same connected ARM64 device. Its `[1,49,29]` output with out_lengths 49 was byte-for-byte identical to the earlier CavaAlign-only Android AAR.
- The compact SCNet and old expanded SCNet ran through the Java/JNI libraries extracted from the new AAR.
- An ORT model requiring unrequested Sin was rejected with ORT_NOT_IMPLEMENTED.
- Both packaged native libraries have ELF LOAD alignment 0x4000 (16 KiB), with compatible offsets. ZIP integrity and the JNI consumer R8 rules passed. Only arm64-v8a libraries are packaged.
- Device: 2412DPC0AG, Android API 37, 4096-byte memory pages. A native 16 KiB-page device was not available; 16 KiB ELF alignment was checked statically.

## Build and reproducibility

Build settings remain arm64-v8a, API 24+, MinSizeRel, extended minimal, ML operators and RTTI disabled. Tools: Python 3.11.18, ONNX 1.17.0, JDK 17.0.13, CMake 3.31.6, Gradle 8.7 and Android NDK 27.0.12077973. Source, environments, dependencies and all ONNX Runtime compilation remain under `C:/ort`, outside Android app repositories.

The portable converter is [tools/convert_scnet_compact.py](tools/convert_scnet_compact.py). It pins the Python runtime version to 1.20.1, exports the compact model and its actual required operators, and can generate a shared config when given CavaAlign via --other-model. Its regenerated model produced exactly the same outputs as the validated compact export in the reproduction check; serialization layout need not be byte-identical.

```powershell
C:\ort\.venv\Scripts\python.exe tools/convert_scnet_compact.py scnet.int8.onnx --output-dir output --other-model output/cavaalign.ort
```

Rebuild the shared native library with `output/required_operators.config`, not the CavaAlign-only config. `C:/ort/run-build.cmd` is already configured for the shared allowlist. Expanded-model and prior-AAR backups are under `C:/ort/baseline-expanded-scnet-20261221`; the CavaAlign-only baseline is under `C:/ort/baseline-cavaalign-20261221`.

Build log: `C:/ort/compact-shared-build.log`. Conversion and preserved weight metadata: `C:/ort/scnet-compact/conversion.json`. Desktop benchmark: `C:/ort/scnet-compact/desktop-benchmark.json`. Android source/log/results: `C:/ort/compact-android-check/`. Temporary device files were removed after collecting results.

See [INTEGRATION.md](INTEGRATION.md) for app integration and [build-result.json](build-result.json) for exact hashes, timings and test metadata.
