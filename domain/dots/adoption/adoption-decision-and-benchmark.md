---
title: "DOTSの段階的採用とCPU/GPU性能比較計画"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/optimize-structural-changes.html"
  - "https://docs.unity3d.com/Packages/com.unity.entities.graphics@1.5/manual/requirements-and-compatibility.html"
tested_editor_versions: []
---

# DOTSの段階的採用とCPU/GPU性能比較計画

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.5–8, 29–30, 37–48。2026-11-07にUnity 6000.3関連資料・Entities 1.5の公式条件を別途確認。

## eBookが求めるDecision

p.30はCPUボトルネックに対して**Burst Jobs部分導入**を提案しつつ、ECS全面移行はゲームの特性と既存設計により判断すべきとする。p.45–48はデータ・処理Stage・計測・余計な抽象化の排除を重視する。

## 依存順に決める

| 段階 | 選択 | 採用条件 |
| --- | --- | --- |
| 0. 原因特定 | 既存構成のProfiler計測 | **実際にCPUで計算が律速**か |
| 1. データ局所化 | 通常C#の配列・Job非導入 | データ配置で改善するか |
| 2. Jobs + Burst | GameObject/Rendering構成を維持 | 大量の同型演算があり、同期/転送コストが少ない |
| 3. ECS Simulation | 一部NPC/群集の状態をECSへ | UpdateループのスケールとMemoryで有意な改善 |
| 4. ECS Rendering | Entities Graphicsを加える | **Forward+**に変更可能、対象Mesh/LODが対応し実機計測で利得 |
| 5. その他のDOTS | Physics/Netcode/Streaming | それぞれ独立の要件・費用・互換条件がある |

**この順序はUnityKBの提案**であり、eBookが明示する唯一の手順ではない。少人数の複雑Animatorが主コストなら、Jobs/ECSはAnimator自身の更新を自動では減らさない。

## 必須Baselineと比較条件

- Unity完全Version、Entities/Burst/URP版、Player Build、Quality、Graphics API、Resolution、Frame Cap、VSyncを固定。
- 例：同一NPC数（100/500/1000/2000）、同じScene/Camera/Animation/移動頻度で比較。
- 既存GameObject、Jobs/Burst、ECS Simulation、Entities Graphicsを**別々の構成**としてCPU Main/Render/Worker、GPU、SetPass/Draw、Managed/Native/Graphics Memory、起動/ロードSpikeを測る。
- 既存GameObjectとの橋渡し、Baking、メモリ所有権、Debug、移行・保守・Team学習コストも加算。
- フレーム時間中央値だけでなくP95/P99と最悪長Frame、モバイル/携帯機では持続性能を測る。

## 成功・失敗条件

**採用成功**：同一品質の全体フレーム時間/重要なCPU Markerが複数回測定で有意に改善し、Memory Budgetを守り、既存Gameplay/Animation/Renderingの振る舞いが変わらない。量産・保守可能なワークフローを作れる。

**撤退**：Simulationだけ速くてもFrame全体が変わらない、橋渡しで相殺される、GPU/Memory退行、Forward+移行の負担が重い、対象Platform固有の問題、複雑さが上回る。

関連：[DOD](../fundamentals/data-oriented-design.md)／[Jobs](../jobs/job-system-and-dependencies.md)／[Entities Graphics](../graphics/entities-graphics.md)／[Baseline計測](../../performance/profiler/profiling-workflow.md)


## 検証範囲

- Source：原典PDFとProperties記載の一次資料。作品例・Roadmapは2024年時点の資料とする。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。SDK実機・Platform固有制約は追加検証が必要。
