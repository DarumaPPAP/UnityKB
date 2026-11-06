---
title: "Unity 6 UI Toolkit Runtime Data Binding"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/data-binding"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
tested_editor_versions: []
---

# Runtime Data Binding

PDF p.70–95, 141–142。宣言的なBindingは手書き更新処理を減らすが、**デフォルトのRuntime Bindingは毎フレーム更新される**ため無条件の高速化ではない。

## 構成

`Model → Data Source / ViewModel → PropertyPath → DataBinding → VisualElement property`。

- Data SourceはSO/MonoBehaviour/C# Object等。`dataSource`は親から子へ継承でき、子要素側でoverrideできる（p.73–77）。
- `CreateProperty`でBindableなPropertyを明示し、`SetBinding`やUI Builder/UXMLのBindingと接続。
- ModeはSource→UI、UI→Source、双方向の更新を制御。Model変更とUI入力を混同しない。
- ConverterはFloat→表示文字列・Color等の変換に使い、頻繁なdelegate内で重い計算や割当をしない（p.86–90）。
- `ListView`は大量のItemをVirtualize。Bindingの貼り直し、Rowの再利用と表示更新に注意（p.91–94）。

## 更新頻度と最適化

| 方式 | 向くデータ | 注意 |
| --- | --- | --- |
| Every Frame | 本当に高頻度で変化する値 | Binding数×頻度のCPUコスト |
| On Change Detection | Changedが分かる統計・Inventory | 検出できないと毎フレーム更新に戻る場合 |
| MarkDirty / Manual | 設定など低頻度の値 | 変更通知の漏れが古いUIを残す |
| `INotifyBindablePropertyChanged` | Property単位の変更 | イベント管理、解除 |
| `IDataSourceViewHashProvider` | Data Source単位のVersioning | Version更新漏れ、粒度 |
| `GeneratePropertyBag` | PropertyBag初期化Reflection削減 | 対応AssemblyやVersionの条件を確認 |

## 特に誤解しやすい点

- 原典p.73はStructを軽量と説明する一方、p.94は`dataSource`がObjectで扱われることによる**Boxing**を警告。Structだから必ず有利とはいえない。
- `[CreateProperty]`と`[GeneratePropertyBag]`は役割が異なる。属性を付けるだけで常にFrame Timeが改善するわけではない（p.141–142）。
- MVVMや新しいObservable層を全画面へ強制しない。単純な固定UIなら直接代入・イベント更新も有力。

## 小規模比較

同一画面で(A)直接代入(B)イベント(C)Runtime Bindingを比較。Data Source更新頻度、Binding数、CPU Update、GC Alloc、初回表示時Spike、UI表示同期の遅延、保守作業量を記録。

関連：[UI計測](profiling-and-benchmark.md) / [Custom Control](custom-controls.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
