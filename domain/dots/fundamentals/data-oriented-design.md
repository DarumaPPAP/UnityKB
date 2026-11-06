---
title: "データ指向設計（DOD）と処理パイプライン"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/performance-chunk-allocations.html"
tested_editor_versions: []
---

# データ指向設計（DOD）と処理パイプライン

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行、**Unity 2022 LTS版**）、PDF p.6–8, 37–48。2026-11-07にUnity 6000.3 / Entities 1.5の公式資料と照合。原典の事例・コードは当時の条件。

## 概念：原典が主張すること

p.45は「コードの前にデータを設計する」こと、p.46は処理を**入力データ→中間表現→出力**への変換パイプラインとして捉えることを重視する。段階ごとの使用データを明示すると、無駄な変換・再計算・ランダムアクセスが可視化される。p.47–48は早期の性能計測と、過度な抽象化を避けることを提案する。

- 「DOD = ECSを採用すること」ではない。`NativeArray` + Jobsだけでも連続メモリ・処理の一括化を実現できる。
- 「OOPは常に遅い」ではない。問題は**熱いループの実データ配置・呼出し頻度・キャッシュ・同期**であり、冷たい経路のOOPは保守性を優先し得る。
- ECSに移すとデータ変換・Entity-GameObject同期・Baking管理が増えることがある。削減効果が移行コストを超えるかを測る。

## 具体的な設計手順

1. ホットパスの**入力・出力・更新頻度・最大要素数**を列挙する。
2. 同じタイミングで使う値をまとめ、参照が不要な値は分離する。大きいEntityに全責務を詰めない。
3. パイプラインの各Stageの読み取り・書き込み集合を定義し、並列化できる部分と同期が必要な部分を判定する。
4. Baseline（通常C#）→連続配列→Jobs→Burst→必要ならECSの順に段階評価する。すべて同時に変更しない。

## 有効な場合・逆効果

| 状況 | 期待 | 注意 |
| --- | --- | --- |
| 多数の独立NPCの数値更新 | データ局所性・SIMD・並列化 | Animator・Transformへの反映が主コストだと改善限定 |
| 少数のロジック／イベント駆動 | 構造はシンプル | ECS導入で構造変換コストが増える可能性 |
| 頻繁なEntity再構成 | 系列化しやすい | Structural Change・Chunk断片化 |
| 大量のGPU描画 | 描画側の最適化余地 | ECSデータ化だけでDraw/SetPassは減らない |

## 測定

Pipeline各段階のCPU時間、メモリ使用量、Cache Missを取得可能なら比較。Job Scheduling/Completeを含む**全体時間**で判断。[測定ガイド](../../performance/profiler/profiling-workflow.md)と[採用判断](../adoption/adoption-decision-and-benchmark.md)を参照。


## 検証範囲

- Source：原典PDF該当箇所とPropertiesの公式URLを照合。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。`status: reviewed`は実機テスト済みを意味しない。
