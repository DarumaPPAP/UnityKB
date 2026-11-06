---
title: "ProfilerRecorder・Performance Testing・定期性能回帰検査"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/script-reference/unity/profiling/profilerrecorder"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-test-framework-performance"
  - "https://docs.unity3d.com/6000.3/Documentation/Manual/test-framework/course/LostCrypt/performance-tests.html"
tested_editor_versions: []
---

# ProfilerRecorder・Performance Testing・定期性能回帰検査

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

eBook p.84–88はリリースごとにCPU/GPU/Memory/Renderingの指標を収集し、履歴比較と回帰を行うワークフローを提案する。実装の入口は**ProfilerRecorderによる指標取得**と**Unity Performance Testingパッケージ**。装置が異なる測定値を同一の合否判定に混ぜない。

## 2つの収集方式

| 方式 | 得意な用途 | 制約 |
| --- | --- | --- |
| `Unity.Profiling.ProfilerRecorder` | Unityが公開するCounter/Markerの収集、CSVや独自ダッシュボードへの転送 | 取得可能なCounterやMarkerと実機の計測条件に依存 |
| `com.unity.test-framework.performance` | Test Runner上のPerformance Test、繰返し測定と設定メタデータ | Test Frameworkとは別Package、テスト環境・分散の管理が必要 |

## 最小の回帰検出設計

1. **Baseline**を機種・Build・Quality・Scene・カメラで分ける。
2. 初期化・ウォームアップ・Measurement・終了処理をTest Case内で分離。
3. フレーム時間（中央値＋長いフレーム群）、CPU Main/Render、GPU、GC Alloc、Memory、Draw/SetPassなど**採れる指標だけ**を記録。
4. 施策の効果だけでなくリグレッションを測る。しきい値は機種固有の複数回Baselineから定める。
5. 結果のArtifactはRun/Commit/Unity Version/Device/Graphics API/時刻と関連付ける。
6. 取得できない・Profiler非対応の環境は「0」ではなく**未計測**と記録する。

## エディターテストと実機の分離

エディターで実行するPerformance Testはアルゴリズム比較や簡易回帰検査に有効だが、SwitchやPS5のFrame Timeの証明には使えない。CIに実機接続がない段階では静的チェックとローカルPlayer計測を区別する。ベンチマークの合否判定を硬直した固定ミリ秒にせず、Device Tierと分散に基づき設定。

## eBookの自動化例

- p.86–87はRecorder／生ProfilerデータのCSV化・Grafana等のトレンド可視化、Build Automation等の連携を紹介している。
- p.88のPerformance Testing packageはProfiler MarkerやカスタムPerformance Metricを収集でき、EditorとPlayerの両方で使用できると説明する。プラットフォームサポートは実行環境ごとに確認する。

## 関連

[Profile Analyzer](profile-analyzer.md) / [計測フロー](profiling-workflow.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
