# 技術索引

## 技術分野

### DOTS / ECS — 2022 LTS公式eBookをUnity 6.3と照合

- [DOTS公式eBookの索引・2022/Unity 6差分](domain/dots/index.md)
- [データ指向設計・処理パイプライン](domain/dots/fundamentals/data-oriented-design.md)
- [Memory・CPU Cache・Threading](domain/dots/fundamentals/cache-memory-and-parallelism.md)
- [C# Job Systemと依存・同期](domain/dots/jobs/job-system-and-dependencies.md)
- [Burst・Collections・Mathematics](domain/dots/jobs/burst-collections-and-mathematics.md)
- [Archetype・Chunk・Query](domain/dots/ecs/archetypes-chunks-and-queries.md)
- [ISystem・IJobEntity・IJobChunk](domain/dots/ecs/systems-and-entity-jobs.md)
- [Structural Change・Chunk断片化](domain/dots/ecs/structural-changes-and-fragmentation.md)
- [Baker・SubScene・Streaming](domain/dots/ecs/baking-and-streaming.md)
- [Entities Graphics・Forward+・Switch条件](domain/dots/graphics/entities-graphics.md)
- [Unity Physics・Netcode・Character Controller](domain/dots/integrations/unity-physics-and-netcode.md)
- [段階的なDOTS採用判断とBenchmark](domain/dots/adoption/adoption-decision-and-benchmark.md)
- [DOTS事例・公式サンプル](domain/dots/adoption/case-studies-and-samples.md)

### Rendering / URP — Unity 6公式eBookの知識

- [eBookの主題・原典ページ・検証範囲](domain/rendering/urp/index.md)
- [URP Assetと品質設定](domain/rendering/urp/core/overview-and-quality.md)
- [Forward・Forward+・Deferred](domain/rendering/urp/core/rendering-paths.md)
- [ライト・影・Rendering Layers](domain/rendering/urp/lighting/lighting-and-shadows.md)
- [Light Probe / APV / Reflection Probe](domain/rendering/urp/lighting/probe-lighting.md)
- [Custom HLSL Shaderの移植](domain/rendering/urp/shaders/custom-shaders.md)
- [Render Graph](domain/rendering/urp/pipeline/render-graph.md)
- [Renderer Feature](domain/rendering/urp/pipeline/renderer-features.md)
- [Volume / Post-processing / Camera Stacking](domain/rendering/urp/effects/post-processing-and-cameras.md)
- [GPU Resident Drawer / GPU Occlusion](domain/rendering/urp/performance/gpu-resident-drawer.md)
- [SRP Batcher：Draw Call削減との違い](domain/rendering/urp/performance/srp-batcher.md)
- [PSO Trace / Warmup](domain/rendering/urp/shaders/pso-tracing-and-warmup.md)
- [Shader Graph / VFX Graph / STP / HDR等の入口](domain/rendering/urp/effects/visual-tools-and-upscaling.md)
- [URP描画性能診断](domain/rendering/urp/performance/urp-performance-profiling.md)


その他の対象分類（記事未登録）：OOD / Editor / Rendering（common・brp・hdrp） / Animation / Unity Version差分。

### Performance / Profiler — Unity 6公式eBookの知識

- [Performance全体の索引](domain/performance/index.md)
- [プロファイリング全体の索引](domain/performance/profiler/index.md)
- [フレーム予算とCPU/GPU律速](domain/performance/profiler/frame-budget-and-bottleneck.md)
- [測定ワークフローとBaseline](domain/performance/profiler/profiling-workflow.md)
- [Main・Render・Worker Thread](domain/performance/profiler/cpu-thread-diagnostics.md)
- [GPUの負荷診断](domain/performance/profiler/gpu-profiling.md)
- [デバイス予算・熱](domain/performance/device-budgets-and-thermal.md)
- [Memory ProfilerとSnapshot](domain/performance/profiler/memory-profiler.md)
- [GC・Managed Allocation](domain/performance/profiler/managed-allocations-and-gc.md)
- [ProfilerMarker・Deep Profiling](domain/performance/profiler/markers-and-deep-profiling.md)
- [Profile Analyzer比較](domain/performance/profiler/profile-analyzer.md)
- [Frame Debugger等の描画診断](domain/performance/profiler/render-debugging-tools.md)
- [Project Auditor](domain/performance/project-auditor.md)
- [ProfilerRecorder・Performance Testing](domain/performance/profiler/profiling-automation.md)

### UI Toolkit — Unity 6公式eBookの知識

- [UI Toolkit全体索引](domain/ui-toolkit/index.md)
- [UXML・UI Builder・Flexbox](domain/ui-toolkit/structure-and-layout.md)
- [USS・Theme・Selector](domain/ui-toolkit/styling-and-themes.md)
- [Sprite・Dynamic Atlas・Font](domain/ui-toolkit/assets-and-text.md)
- [Runtime Data Binding](domain/ui-toolkit/runtime-data-binding.md)
- [Localization・Smart Strings](domain/ui-toolkit/localization.md)
- [UxmlElement・UxmlAttribute](domain/ui-toolkit/custom-controls.md)
- [UI Batch・Mask・Vertex Budget](domain/ui-toolkit/rendering-and-performance.md)
- [UI Profiler・Benchmark](domain/ui-toolkit/profiling-and-benchmark.md)
- [uGUI・IMGUIとの採用比較](domain/ui-toolkit/adoption-and-migration.md)

## 開発規約（全文をローカル配置・採用レビュー待ち）

- [development/ 規約索引](development/README.md)
- [設計原則](development/engineering-design-principles.md)
- [C#規約](development/coding-standards.md)
- [C#書式](development/code-formatting-standards.md)
- [命名](development/type-naming-standards.md)
- [日本語コメント](development/japanese-code-comment-standards.md)
- [Rendering](development/rendering-standards.md)
- [Shader Performance](development/shader-performance-standards.md)
- [レビューChecklist](development/review-checklist.md)

## 運用

- [分類ルール](meta/folder-rules.md)
- [移植元と採否](meta/provenance/unityagent-policy-import.md)
