---
title: "公式DOTSサンプルと作品事例の読み方"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://github.com/Unity-Technologies/EntityComponentSystemSamples"
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
tested_editor_versions: []
---

# 公式DOTSサンプルと作品事例の読み方

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.22–24, 31–36。2026-11-07にUnity 6000.3関連資料・Entities 1.5の公式条件を別途確認。

## 目的

本書の作例は「DOTSの実利用が存在した」ことの証拠にはなるが、**特定の実装・FPS改善量・現行Unity 6.3での互換性を保証するものではない**。原典は2024年時点の説明であり、公開製品の内部実装の全容を推測しない。

## 公式サンプル（eBook p.22–24, 36）

| サンプル | 紹介内容 | 学習目的 |
| --- | --- | --- |
| HelloCube | Entity作成・破棄・Component追加 | Entity Lifecycle |
| Baking | GameObject→Entityの変換 | Authoring/Runtime境界 |
| Kickball | 多数のEntityの移動や相互作用 | 基本的なSystem更新 |
| Tanks | 大量の移動体・射撃・Job | Update構造と同期 |
| Firefighters | データとJobの比較的高度な例 | スケーリング・データ局所性 |
| Megacity Metro | URP、Entities、Netcode、Physicsを統合したモバイル向けデモ（2024年説明） | パッケージ統合と通信の参考 |

Repository： https://github.com/Unity-Technologies/EntityComponentSystemSamples

**注意**：RepoのDefault Branchは継続更新され、eBookのUnity 2022 LTS版と一致するとは限らない。SamplesのVersion/Package manifest/READMEを必ず確認してからUnity 6000.3へ持ち込む。

## eBookに紹介された商用作品（p.32–35）

- 『Bare Butt Boxing』（Tuatara）：DOTSを早期に使用し、ロジック/パフォーマンス設計に活用したというeBookの紹介。
- 『Histera』（StickyLock Games）：時代が変わるステージなど、スケールと処理を扱う事例として紹介。
- 『V Rising』（Stunlock Studios）：大規模世界・サーバーシミュレーションなどを扱う事例として紹介。
- 『Zenith: The Last City』（Ramen VR）：MonoBehaviourとECSを併用したActor管理の事例として紹介。

これらは**原典の制作者インタビューを要約した事実**であり、各作品が現在も同じBackendやEntity設計を使用するという意味ではない。システムごとの内部コード・具体的採用範囲・性能値は外部公開資料で立証された場合のみ追記する。

## UnityKBでの使い方

技術導入の成功例よりも、どの課題に何を適用したかを分類。サンプルで`RenderMesh`や`IJobEntity`が使われていてもプロジェクトへ直接複製しない。

関連：[Baking](../ecs/baking-and-streaming.md)／[Entities Graphics](../graphics/entities-graphics.md)／[採用判断](adoption-decision-and-benchmark.md)


## 検証範囲

- Source：原典PDFとProperties記載の一次資料。作品例・Roadmapは2024年時点の資料とする。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。SDK実機・Platform固有制約は追加検証が必要。
