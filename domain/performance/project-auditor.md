---
title: "Project Auditorでの静的性能診断"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-project-auditor"
tested_editor_versions: []
---

# Project Auditorでの静的性能診断

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

Project AuditorはAssets / Settings / Scriptsなどを解析する**静的診断ツール**。ランタイムのProfiler測定を置き換えない。eBook p.78–80では未使用Asset、性能懸念コード、Project設定、Domain Reloadを点検する入口として紹介される。

## 主な利用方法

1. Unity 6000.3で利用可能な`com.unity.project-auditor`をPackage Managerから確認。
2. プロジェクトを解析し、Code / Settings Diagnostics、BuildReport、Asset情報を点検。
3. 警告をパターン・対象数・修正コストで分類する。
4. 修正候補ごとに対象Scene/PlayModeと実機ProfilerのBefore/Afterを測定。
5. 誤検知・プロジェクト固有の意図を区別し、ルールや例外を理由付きで管理する。

## Domain Reload

eBook p.79–80はDomain Reloadを無効化する前に静的フィールドやイベント購読、再生開始時初期化の問題を調べることを紹介。**Domain Reload OFFを無条件の速度最適化としない**。PlayMode移行速度の改善と、セッション間の状態汚染・テスト再現性の悪化を比較。

## 注意

- リリースされたPackage VersionはUnityのリリース時期とともに更新される。eBookの2025年時点のUI・VersionとUnity 6000.3現在のPackage一覧を区別。
- 「警告0件」を実行速度改善やメモリ削減の根拠としない。
- 大きいプロジェクトでは、Audit結果が古いImport設定やBuild構成を見ていないか確認。

## 関連

[プロファイリングワークフロー](profiler/profiling-workflow.md) / [メモリ分析](profiler/memory-profiler.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
