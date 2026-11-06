---
title: "Unity Physics・Netcode for Entities・Character Controller"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-physics"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-netcode"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-charactercontroller"
tested_editor_versions: []
---

# Unity Physics・Netcode for Entities・Character Controller

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.26–29。2026-11-07にUnity 6000.3関連資料・Entities 1.5の公式条件を別途確認。

## eBookの説明

| 機能 | eBookの説明 | 用途・判断 |
| --- | --- | --- |
| Unity Physics（p.26） | ECS向けRigid Body/Collisionの処理とJob化。Havok等のBackendの話題 | Physics StepのCPU時間、同期、現行依存Package |
| Netcode for Entities（p.26–28） | Authoritative Server、Ghost Snapshot、Client-side Predictionを概説 | ネットワーク遅延、Prediction/Resimulation、帯域幅 |
| Character Controller（p.28–29） | ECSベースのKinematic Characterの仕組みとサンプル | 当たり判定・地形・Animation連携 |

Unity 6000.3の公式Released Packages一覧には`com.unity.physics`、`com.unity.netcode`、`com.unity.charactercontroller`が存在する。ただし**互換Package VersionとサポートPlatformをプロジェクト側で固定**してからAPI検証する。

## Physicsの注意点

eBook p.26はUnity Physicsの同一初期条件・入力による再現性を説明するが、**異なるCPU/Platform間のビット一致やHavokとの結果一致をこの文章から保証しない**。Determinism、Solver設定、Step Rate、Collision World更新、Job同期を分けて評価する。

## Netcodeの注意点

eBook p.26–27はAuthority ServerにInputを送り状態Snapshotを受け、必要なEntityをClient Predictionで前もって動かすことを説明する。Predictionは即時反応の代償として**Rollback・Resimulation・CPU/Memory/Bandwidth増加**を伴うことがある。ボトルネックがRenderingだけならNetcode導入は解決策ではない。

## GameObjectとのハイブリッド

全てをEntitiesへ変換する必要はない。例えばNPCの行動決定・集計はECSで、既存Animator/Renderer/Audio/AI NavigationのGameObjectを保持する。ただし橋渡しに同期/コピー費用があるため、境界を分離しFrame Rateと操作レスポンスを測る。

## 本文の現在性

eBook p.29のAnimation等のRoadmapは**2024年春時点**の予定。2026年の正式なECS Animation機能実装状況を示す一次資料にはしない。機能ごとに現行Package Changelogと対応マトリクスを確認する。

関連：[Baking](../ecs/baking-and-streaming.md)／[DOTS採用判断](../adoption/adoption-decision-and-benchmark.md)


## 検証範囲

- Source：原典PDFとProperties記載の一次資料。作品例・Roadmapは2024年時点の資料とする。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。SDK実機・Platform固有制約は追加検証が必要。
