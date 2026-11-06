---
title: "Entities Graphicsの適用条件・BatchRendererGroup・URP互換性"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
  - hdrp
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities.graphics@1.5/manual/requirements-and-compatibility.html"
  - "https://docs.unity3d.com/Packages/com.unity.entities.graphics@1.5/manual/overview.html"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe"
tested_editor_versions: []
---

# Entities Graphicsの適用条件・BatchRendererGroup・URP互換性

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.9, 25。2026-11-07にUnity 6000.3関連資料・Entities 1.5の公式条件を別途確認。

## 原典に書かれた機構

eBook p.25はEntities Graphicsが**URP/HDRPを介してEntityを描画**し、`BatchRendererGroup`を中心に実装されること、LOD・Lightmap・Material Property Overrideのサンプルを含むことを説明する。**ECSにデータを置くことと、Entities Graphicsに描画させることは別の選択**。

## Unity 6000.3 / Entities Graphics 1.5の公式対応条件

| 項目 | 公式資料の内容 | 採用上の意味 |
| --- | --- | --- |
| Render Pipeline | SRP必須。Built-in RP非対応 | URP/HDRP依存を明示 |
| URP Rendering Path | **Forward+のみ**（1.5 Requirements） | Forwardを維持するプロジェクトで直接導入しない |
| Nintendo Switch | URP: **Supported** | 実機SDK・Graphics API・Quality/Render Pathを別検証 |
| PS4/PS5 | URP: Supported | 通常のRenderer負荷・GPUメモリも測る |
| Desktop | URP: Supported | GPUだけでなくCPU Render Threadを測る |
| ECS World | 複数Worldの描画に非対応（1.5記載） | Game Logic World分割時は描画設計を要検証 |

**「Switch Supported」≠「現在のForwardのままで動作保証」**。まずURP Forward+へ切り替え可能かと画質・ライト・CPU/GPU差を確認すること。Versionの対応表はPackage 1.5のページを根拠として記録したものであり、他Versionへ自動外挿しない。

## RuntimeとBaking

Entities Graphics 1.5のOverviewはSubScene内のGameObjectのRenderer・LODGroup等をBakingしてECS描画に利用する仕組みを説明する。ECS Mesh描画とGameObjectの`SkinnedMeshRenderer`やAnimator/Particle/VFXの互換性は**個別のFeature Matrixで確認**し、同等機能を自動的に代替するとは見なさない。

Runtimeに複雑なEntityを作るときはBaked Prefabが公式に推奨される。Programmatic作成には`RenderMeshUtility.AddComponents`があるが、Componentを手作業で一つずつ足す方法はStructural Changeや将来互換性で不利と公式説明がある。

## 小規模評価

1. 同一Mesh/Material、描画体数・カメラ・LOD・Animation条件のBaselineをGameObject/URP Forwardで収録。
2. 比較対象を二段階に分ける：**(A) Forward→Forward+差分**、**(B) Forward+で通常Renderer→Entities Graphics差分**。AとBを混ぜると高速化の原因が分からない。
3. CPU Main/Render Thread、Draw/SetPass、GPU Frame、Native/Graphics Memory、Culling、Frame Spike、画質を実機で測定。
4. `BRG`・Batching結果はFrame DebuggerとProfiler、GPU時間は対象PlatformのGPUツールで確認。
5. Entities Graphicsが不要ならECSをSimulation/データ管理に限定し、GameObject描画を維持する構成も比較。

関連：[URP Rendering Paths](../../rendering/urp/core/rendering-paths.md)／[URP最適化](../../rendering/urp/performance/urp-performance-profiling.md)／[採用判断](../adoption/adoption-decision-and-benchmark.md)


## 検証範囲

- Source：原典PDFとProperties記載の一次資料。作品例・Roadmapは2024年時点の資料とする。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。SDK実機・Platform固有制約は追加検証が必要。
