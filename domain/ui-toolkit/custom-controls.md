---
title: "UxmlElement・UxmlAttributeによるUI Toolkit Control"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/custom-controls"
tested_editor_versions: []
---

# カスタムControl

PDF p.120–129。再利用する**単一責務の要素**をVisualElement（または用途の近いSubclass）で実装する。

- Unity 6では`[UxmlElement]`付き`public partial class`をUI Builder / UXML公開に使用。
- 編集可能なPropertyへ`[UxmlAttribute]`を付ける。
- Boolean Field等は`BaseField<T>`のような値とChangeEventを持つ基底型を検討。
- 旧`UxmlFactory / UxmlTraits`の手順を新規Unity 6開発へ機械的にコピーしない。
- VisualElementはGameObjectではない。`Awake/OnEnable/OnDestroy`は使わずConstructorと`AttachToPanelEvent / DetachFromPanelEvent`で扱う（p.120–123）。

### 最小例（概念例、Compile未検証）

```csharp
using UnityEngine.UIElements;

[UxmlElement]
public partial class StatusPill : VisualElement
{
    private readonly Label _label = new Label();

    [UxmlAttribute]
    public string Text
    {
        get => _label.text;
        set => _label.text = value;
    }

    public StatusPill()
    {
        Add(_label);
    }
}
```

## 費用と失敗条件

SceneやManagerに結びついた大きな画面はControl化よりTemplateとViewロジックで分離。外部イベント購読の解除、UXML再ロード、Focus/Input/Navigation、Inspectorに露出する値の検証とDefaultを定義する。

関連：[UXML構造](structure-and-layout.md) / [データBinding](runtime-data-binding.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
