# Cassette 90 — Mixtape Label
**D.A PRODUCTION** · v1.0.0 source candidate

Original, three-control cassette-style audio effect. This package contains source code and artwork, not installed or verified plug-in binaries.

## Controls
| Parameter ID | Visible scale | Default | DSP |
|---|---|---|---|
| `wear` | 0–10 | 2.5 | Shared wow, flutter and slow drift, darker bandwidth, randomized soft dropouts, gated stereo hiss |
| `warmth` | 0–10 | 3.5 | Gradually blended soft saturation and tonal loss |
| `mix` | Dry–Wet (0–100%) | 70% | Smoothed linear blend with latency-aligned dry path |

Drag the knobs or slider, use the mouse wheel or keyboard, and double-click to return to default. Host automation and state recall use stable JUCE APVTS parameter IDs. The engine is designed for mono and stereo, processes float audio, and allocates its delay memory only during preparation. Nominal latency is 12 ms rounded to whole samples, reported to the host. Both dry and wet paths share the nominal delay; intentional tape-speed deviations are preserved. The effect is algorithmic, not a measured model of a specific machine. The saturation is not oversampled; high-frequency aliasing, CPU consumption, and perceptual quality require listening and host evaluation.

## Build
Requires CMake 3.22+, C++17, internet access to fetch JUCE 8.0.6 (pinned), Windows Visual Studio 2022 with Desktop C++ tools or macOS Xcode. To use a local JUCE checkout, set `-DCASSETTE_JUCE_SOURCE=/path/to/JUCE`.

Windows x64:
```powershell
cmake -S . -B build -A x64
cmake --build build --config Release --parallel 2 --target Cassette90DSPTests Cassette90_VST3
ctest --test-dir build -C Release --output-on-failure
```
macOS universal:
```sh
cmake -S . -B build -G Xcode '-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64' -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0
cmake --build build --config Release --parallel 2 --target Cassette90DSPTests Cassette90_AU
ctest --test-dir build -C Release --output-on-failure
```
The `.github/workflows/build.yml` workflow configures those two native jobs, runs tests, checks PE architecture or Mach-O slices, and on macOS installs an ad-hoc-signed AU for `auval -v aufx Cs90 Dapr`. The workflow archives complete bundles and publishes artifacts. No workflow run has been verified. Developer ID signing and notarization are separate distribution steps; the AU ad-hoc signature is not notarization. Windows code signing is not included.

## Installation (once built)
- Windows: copy the entire `Cassette 90.vst3` bundle to `C:\Program Files\Common Files\VST3\`.
- macOS: copy the entire `Cassette 90.component` bundle to `~/Library/Audio/Plug-Ins/Components/` (per-user) or `/Library/Audio/Plug-Ins/Components/` (system-wide). Re-scan in your AU host.

## Independent DSP checks
```sh
cmake -S . -B dsp-build -DCASSETTE_DSP_ONLY=ON -DCMAKE_BUILD_TYPE=Release
cmake --build dsp-build
ctest --test-dir dsp-build --output-on-failure
```
Executed successfully in the Linux authoring environment: 32 checks across 44.1, 48, 96 and 192 kHz. See `Docs/dsp-test-results.txt`. Tests verify aligned transparency, silence, bandwidth loss, pitch movement, harmonic generation, stereo bounds during automation, and block-size determinism. They do not prove audibility, host compatibility, or final subjective quality.

## Artwork and implementation
`Assets/` contains separate original 2x masters, including paper, stripes, title, labels, hardware, reel, glass, knobs, pointer, slider, shadow, and derived fixed composite. 1536 × 1024 logical coordinates preserve the approved 3:2 aspect. Full-panel raster layers are 3072 × 2048. All runtime images are embedded as JUCE BinaryData. `Artwork/generate.py` is the editable procedural master; requires Pillow, NumPy, URW Base35 and PT Sans Narrow system fonts (font files are not included; use system font paths or set the environment variables at the top of the script). To regenerate: `python Artwork/generate.py`. See `Docs/layout.json`, `Docs/asset-manifest.json`, and `Docs/visual-review.md`. `Preview/assembled.png` is a static layer composite, not a host screenshot. `Docs/approved-reference.png` is included solely for comparison and never used by the renderer.

## Verification status
- Original layer export and manifest verification: complete.
- Standalone C++ DSP compilation and test run: complete.
- Native JUCE compilation on Windows/macOS: not performed; network access to GitHub was unavailable in the authoring environment.
- DAW loading, automation UI, state recall in a host, AU validation, architecture verification of actual binaries, subjective listening and visual sign-off: pending.
- Visual match: layout and main visual identity are retained, but photorealistic depth and the original lettering have not been exactly matched. See the visual review.

Upload repository contents (including hidden `.github` directory) to a GitHub repository, then use Actions → Cassette 90 — native builds → Run workflow. Inspect both jobs and download artifacts only after success.
