# H2B — Operation Eclipse: External Research

- **Milestone**: H2B-A (Operation Eclipse — Lighting Correctness, Flicker Investigation & Public Release Preparation)
- **Date**: `2026-12-05`
- **Target**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `v1.r49p1-03bet0`)
- **Primary Workload**: EA SPORTS FC 27 (`0100C49025D3E000`) — intermittent lighting flicker around stadium edges and during lighting/camera transitions.
- **Secondary Workloads**: Stray (`010075101EF84000`) overexposure; BOTW (`01007EF00011E000`) occasional overexposure.

---

## 1. BOTWRecompAndroid (`mamcjr/BOTWRecompAndroid`)

- **Reviewed**: Commit [`cdf114215eded19b89f847b923737656f0500b93`](https://github.com/mamcjr/BOTWRecompAndroid/commit/cdf114215eded19b89f847b923737656f0500b93) (H2A architectural context), `v0.6.3-beta` Mali fixes (`LARECOMP_MALI_TILE_SPLIT=1`, `LARECOMP_MALI_TRANSIENT_TRIM=1`, BC3/BC5 -> ASTC 4x4).
- **Transferable Findings**:
  - Mali's tile-based deferred renderer (TBDR) is sensitive to render-pass boundaries, depth/color load/store operations, and transient attachment handling.
  - Non-1:1 internal resolution scaling can break depth-equal lighting passes reading constant buffers; H2B baseline therefore mandates `1.0x` native resolution.

## 2. Eden, Yuzu & Ryujinx (Reactive Flushing & Coherency)

- **Reviewed**: Yuzu May 2023 Progress Report (Blinkhawk's **Reactive Flushing** / "Project Y.F.C."), Eden/Yuzu/Ryujinx EA Sports FC / FIFA rendering notes.
- **Transferable Findings**:
  - **Reactive Flushing / GPU-CPU Coherency**: Predictive flushing caused flickering shadows, lighting errors, and vertex explosions when CPU writes or GPU reads raced on shared memory pages. Reactive flushing registers CPU writes to GPU-active pages and invalidates only when necessary.
  - **EA Sports FC / FIFA (Frostbite) on Switch Emulators**: Lighting/shadow flicker is commonly associated with:
    1. Graphics accuracy / depth & render-target synchronization.
    2. Buffer reordering / async shader compilation (`DM_VK_PSO_ASYNC` already `0` in M5C, but `DM_VK_BAR_SCOPED` / `DM_VK_BAR_NARROW` / `DM_VK_MALI_READBACK_OPT` affect ordering).
    3. ASTC / BCn texture decoding & recompression under stadium lights.

## 3. ARM Mali Synchronization & PanVK / XenDroid

- **Reviewed**: ARM Developer Blog (*Vulkan Synchronization: How Pipeline Barriers Map to Mali GPU Hardware*), `panvk-kbase-android`, `xendroid-mali`, Mesa `freedreno`/Turnip docs.
- **Transferable Findings**:
  - **Mali CSF Dual-Slot Execution**: Mali Valhall/5th-Gen (including Mali-G925) schedules **Vertex/Compute** and **Fragment** workloads on separate hardware slots that run concurrently.
  - **Stage-Scoped Barriers (`vka_barrier_stages`)**: A narrow `srcStageMask` / `dstStageMask` or missing `VkAccessFlags` (e.g., `COLOR_ATTACHMENT_OUTPUT` -> `FRAGMENT_SHADER`, `COMPUTE_SHADER` -> `FRAGMENT_SHADER`, or `TRANSFER` -> `SHADER_READ`) can allow the Fragment slot to read stale L2/tile-cache contents before the Compute or prior Fragment pass flushes, manifesting as intermittent frame-to-frame lighting/exposure flicker.
  - **No Custom Driver Integration**: Per H2B rules, custom drivers (PanVK/Faux/XenDroid) are **not** integrated during H2B; only transferable correctness requirements apply.
