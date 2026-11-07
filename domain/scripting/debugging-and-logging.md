---
title: "UnityのDebug・Console・ログ出力設計"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# UnityのDebug・Console・ログ出力設計

## 原典の機能

| API / 機能 | 用途 | PDF |
| --- | --- | --- |
| Debug.Break | 実行状態を停止してInspectorで観察 | p.93 |
| Debug.Assert | 前提条件の不成立を検出 | p.93 |
| Debug.Log(message, context) | Consoleのメッセージと対象Objectを結びつける | p.94 |
| Console Rich Text | 調査用ログを視覚的に区別 | p.94 |
| Conditional属性 / Scripting Define | 診断専用ログのコンパイル除外 | p.94 |
| Debug.DrawRay / DrawLine | 物理Raycastや範囲の方向を可視化 | p.94 |
| Debug.isDebugBuild | Development Buildでの診断分岐 | p.95 |
| Application.SetStackTraceLogType | ログ種別ごとのStack Traceの調整 | p.95 |
| Logger / Console表示行数 | ログの出力先・可読性の調整 | p.95–96 |

## 注意点

- **Assertを本番用の入力Validationや例外処理の完全な代わりにしない。** 原典の例は「health > maxhealth」を不正とする一方でAssert条件が「health < maxhealth」なので、health == maxhealthを不正としてしまう。意図が上限超過の禁止なら等号を含む条件に修正する。
- Runtime中に必要な監査ログまでConditionalで除去しない。引数評価・例外・戻り値・観測性の要件をレビューする。
- Debug.isDebugBuildはRuntime分岐、ConditionalやプリプロセッサはCompile経路の制御であり同じではない。
- Stack Trace生成はコストやAllocationを伴う。常時大量ログのPlayer負荷を測る。
- Debug.DrawRayなどのEditor上の見え方はPlayer環境での表示と同じとは限らない。

## テスト

同一操作をDevelopment/Release Buildで実行し、必要なログだけ残るか、ConsoleクリックでContextが一致するか、GC Allocとログ数が許容範囲かを確認。大量ログによるProfilerの歪みを除外して性能比較する。

原典：提供PDF p.93–96。Runtime/Buildテストは未実施。
