---
title: "Burst・Native Collections・Mathematicsの適用条件"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe"
  - "https://docs.unity3d.com/Packages/com.unity.burst@1.8/manual/index.html"
tested_editor_versions: []
---

# Burst・Native Collections・Mathematicsの適用条件

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行、**Unity 2022 LTS版**）、PDF p.12–15。2026-11-07にUnity 6000.3 / Entities 1.5の公式資料と照合。原典の事例・コードは当時の条件。

## スタックの責務（原典）

| 領域 | 提供するもの | 負荷・制約 |
| --- | --- | --- |
| Burst（p.12–14） | 限定されたC#をネイティブ最適化。SIMDやalias解析等を利用 | managed objectを直接扱えず、コードの書き方とPlatform依存 |
| Collections（p.14–15） | `NativeArray`、`NativeList`、`NativeHashMap`等のアンマネージ格納 | Allocator寿命、Safety Checks、Dispose |
| Mathematics（p.15） | `float3`、`quaternion`、`math`等の数学関数 | HLSL型との取り違え、精度・座標の違い |

## バージョン依存の注意

Unity 6000.3公式Package一覧ではBurst / Collections / MathematicsがReleasedである。**実際の選択バージョンはmanifest.json/lockfileで確認**し、本書のUnity 2022例をそのまま最新APIと見なさない。

原典p.13の比較は特定の`FindNearest`サンプルで`342.9ms → 1.4ms`という差を示す。しかし、同一条件でBurstだけをON/OFFしたA/Bとは限らず、対象データ量・Job化・コード生成も効果に寄与し得る。プロジェクトで同倍率を期待しない。

## Collectionsの選択

- `Native*`型はSafety Checkの対象で、通常は`Unsafe*`より優先（p.14–15）。
- `Unsafe*`を使う場合は所有権・競合・寿命・境界のテストが別途必要。Safety Checkの無いこと自体は高速化の証拠ではない。
- `Allocator.Temp` / `TempJob` / `Persistent`の寿命制約を確認し、破棄漏れと長寿命アロケーションを避ける。
- `math`はデータレイアウトとBurst利用に利点があるが、`Mathf`を機械的に置き換えれば高速化するわけではない。

## 計測

1. 同一計算・同一データ配列でNormal C# / NativeArray単体 / Job / Burst Jobを比較。
2. Startup/Compilationによる最初のフレーム差とウォームアップ後の定常コストを分ける。
3. Job Schedule/Completeとデータコピー、GC/Native Memoryも含む**エンドツーエンド**時間を記録。
4. Burst InspectorでSIMDやベクトル化を確認できても、実機で速いことの証明とは区別。

関連：[Job System](job-system-and-dependencies.md)／[DOD](../fundamentals/data-oriented-design.md)


## 検証範囲

- Source：原典PDF該当箇所とPropertiesの公式URLを照合。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。`status: reviewed`は実機テスト済みを意味しない。
