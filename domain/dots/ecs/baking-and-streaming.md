---
title: "Baker・SubScene・Entity Scene Streaming"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/baking-baking-systems-overview.html"
  - "https://docs.unity3d.com/Packages/com.unity.entities.graphics@1.5/manual/overview.html"
tested_editor_versions: []
---

# Baker・SubScene・Entity Scene Streaming

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.20–22。Unity 6000.3 / Entities 1.5の下記公式資料を2026-11-07に照合。

## AuthoringとRuntimeの分離

原典p.20–21は、GameObject/MonoBehaviourのAuthoring Dataを**Baker**でEntity/Component Dataへ変換し、SubSceneのEntity Sceneとして保存する流れを解説する。p.22はRuntimeでのStreamingと、Authoring=Runtimeの1対1関係が必須ではない点を重視。

**Bakerは基本的にEditor側の変換処理**。Runtime中にそのままMonoBehaviourをEntityへ自動変換する機能ではない。

## 処理の境界

```text
GameObject + Authoring MonoBehaviour
          ↓ Editor / Baking
Baker（Component変換・Entity作成）
          ↓
Entity Scene / Baked Data
          ↓ Build・Load
SubScene / Scene Streaming（Runtime）
          ↓
Entity + IComponentData + ECS System
```

p.21のEnergyShield例は`Baker<EnergyShieldAuthoring>`で`GetEntity(TransformUsageFlags.None)`し、設定値を`IComponentData`へ移す。**当時の説明例**であり、アセット参照、Transform利用、Entity依存を追加する際はEntities 1.5のBaking APIを確認。

## 設計・デバッグの注意

- BakerとBaking Systemは責務が異なる。Entities 1.5ではBaking SystemはBakerが作成したEntityをBatch処理し得るが、追加Entityの永続化や依存追跡は条件がある（公式Baking Systems Overview）。
- Sceneの大きさとロード境界を先に決める。エンティティ化だけで**Disk I/Oが無料**になるわけではない。
- Live Baking、Conversion時に変更されたEntity ID、Prefab Reference、UnityEngine.Object参照、LOD/GPU表示は別途検証。
- 変換後のGameObjectは原則Runtime Entityそのものではない。既存のGameObject Runtime API前提の参照を無条件に流用しない。
- Unloadで管理対象が解放されるか、アセット共有・Native Memory・Graphics Memoryも検証。

## 検証

Authoring変更→Baking→Play→Player Buildの同一結果、SubScene Load Time、Memory Before/After、Entity数、Bakingエラー/警告、Scene遷移Spikeを測る。Debug Windowの表示だけでは実機のStreaming性能を保証しない。

関連：[ECS構造](archetypes-chunks-and-queries.md) / [Entities Graphics](../graphics/entities-graphics.md)


## 検証範囲

- Source：原典PDFとPropertiesの公式資料を照合。eBookにない補足は「Entities 1.5資料」と明記。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。
