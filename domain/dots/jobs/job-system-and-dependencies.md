---
title: "C# Job SystemのScheduling・依存・Complete"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/scripting/programming-distribute-work-threads/job-system"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/scripting/programming-distribute-work-threads/job-system/jobs"
tested_editor_versions: []
---

# C# Job SystemのScheduling・依存・Complete

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行、**Unity 2022 LTS版**）、PDF p.9–12。2026-11-07にUnity 6000.3 / Entities 1.5の公式資料と照合。原典の事例・コードは当時の条件。

## 事実

原典p.9–12は、Job SystemをUnity Coreに含まれる並列データ処理基盤として説明する。`IJob` / `NativeArray<T>` を使う典型例、`Schedule`後に`Complete`で結果アクセスを安全にする仕組み、依存JobとSafety Checkを扱う。

**Job Systemを使うためにEntitiesをインストールする必要はない**。単一の独立した大量計算ならGameObjectを維持したままJobs/Burstを導入できる。

## 依存・スケジューリングの判断

1. Inputは可能ならReadOnly、Outputは書き込み先を明確にする。同じ`NativeArray`を複数Jobが同時書込しない。
2. `JobHandle`で依存関係を表現し、結果が必要になる直前まで`Complete()`を遅らせる。
3. `Schedule`直後に`Complete`すると並列性が失われやすい。小Job乱立もScheduling Overheadを生む。
4. `NativeArray`のAllocatorと寿命を管理し、Disposeは処理完了と所有権を確認して行う。
5. Unity Engineの多くのObject APIはMain Thread制約。GameObjectからの抽出と反映が多いと全体性能は改善しない。

## eBookとの時代差

p.10の「8コアなら7 Worker」は原典の**説明用例**。実際のWorker数はPlatform、Job Worker設定、実行環境等に依存し、必ずその数になるとは保証しない。p.11の「Schedule/CompleteはMain Threadのみ」は、Unity 6000.3の公式**Jobs overview**でも通常のC# Job Systemの制約として記載されている。Job本体の実行スレッドと、`Schedule()` / `Complete()`を呼び出すスレッドを混同しない。特殊なJob APIや別の非同期APIについては個別リファレンスで確認する。

## 失敗条件と検証

- `JobHandle.Complete` / `WaitForJobGroupID`に高い待機が出る場合はJob実行区間と依存をTimelineで追う。
- Before/Afterは抽出→`Schedule`→Worker処理→`Complete`→結果反映の合計で比較。
- データレースは「速いから許す」ではなくSafety Checksを有効にしたEditorテストで検出する。
- Job/Burst単独がBaselineとして十分ならECS全面移行は不要。

関連：[Burst](burst-collections-and-mathematics.md)／[採用判断](../adoption/adoption-decision-and-benchmark.md)／[CPU Thread](../../performance/profiler/cpu-thread-diagnostics.md)


## 検証範囲

- Source：原典PDF該当箇所とPropertiesの公式URLを照合。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。`status: reviewed`は実機テスト済みを意味しない。
