---
title: "UnityAgent Engineering Design Principles"
type: standard
status: draft
source_checked: "2026-11-05"
sources:
  - "https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/ENGINEERING_DESIGN_PRINCIPLES.md"
---

# UnityAgent Engineering Design Principles

## 1. Purpose

UnityAgentが新規実装またはArchitecture判断を行う際、命名やPattern名から設計を開始せず、現在の要求を満たす最も単純で凝集した構造から判断するためのCanonical Referenceである。

この文書はKISS / YAGNI / DRY / SOLIDの適用順と意味を定義する。詳細なUnity構造選定は`ARCHITECTURE_DECISION_POLICY.md`、実装規約は`CODING_STANDARDS.md`、Architecture確定後のSemantic Type Namingは`TYPE_NAMING_STANDARDS.md`へ委譲する。

## 2. Principle Priority

設計原則が衝突した場合は次の順序を使用する。

```text
1. User Explicit Requirement
2. UnityAgent User src/unityagent/policy
3. Correctness / Compatibility
4. Responsibility / Cohesion / SRP / Coupling
5. KISS
6. YAGNI
7. Proven DRY
8. Conditional OCP / LSP / ISP / DIP
9. Naming
10. Generic Best Practice
```

責務の境界と凝集度は解決策を選ぶ前提である。KISS / YAGNIは、要求に必要な責務や境界を削る根拠にしない。OCP / LSP / ISP / DIPは実在する設計問題に応じて適用し、SOLIDという名称だけで構造を増やさない。

## 3. Core Decision Order

```text
Requirement / Existing Contracts
↓
Responsibility / Ownership / Lifetime / Change Axis
↓
Cohesion / SRP / Coupling
↓
Existing Owner / Unity API / KISS / YAGNI
↓
Proven DRY / Conditional SOLID
↓
Architecture / Type / File / Folder Structure
↓
Type Naming Contract
```

現在の要求に含まれる責務を特定し、状態の所有者、変更理由、依存方向から適切な境界を決める。既存Ownerを利用できるかは、その責務が自然に属するかで判断する。既存Typeが存在するだけでは統合の根拠にならない。

その境界を満たす最も単純で凝集した構造を選択する。分割・統合、Type数、File数、Folder数は設計の結果であり、削減または増加自体を目的としない。実在する重複・変更軸・境界に対して必要な抽象化だけを選び、最後に名称を決める。Local Behaviorは局所的な責務が明らかならFast Pathで判断する。

## 4. KISS — Simplest Cohesive Solution

### Definition

現在確認されている要求を満たす、最も単純で明確な凝集した解決を優先する。

KISSは「最小ファイル数」や「全部1Class」を意味しない。独立した責務・Change Axis・Owner・Lifetime・Boundary・Execution Modelに応じて分離する。分離が適切なら、複数Typeの構造の方が理解・変更しやすく単純な解決となる。

### Rule

巧妙さ、拡張性、Pattern適合性より、現在要求に対する理解可能性と直接性を優先する。

### Responsibility and structure

1. 要求上の責務・変更理由・状態所有・依存方向を確認する。
2. 責務境界を保ったまま既存Type、Unity Lifecycle / Callback / API、既存Source of Truthを利用できるか判断する。
3. 異なる責務を集約すると変更・依存・知識が混在する場合は分離する。同じ責務を分けるだけで間接層が増える場合は統合する。
4. 新規Type / Layer / Stateは現在の要求に必要なものを採用する。

`minimum_cohesive_solution_first`とLocal Behavior Fast PathはKISSのUnity実装規則として維持する。

### 対比例：KISSと責務境界

要求：HP変更ルールをUIなしで検証でき、HUDはHPを表示する。戦闘ルールと表示の変更理由は独立している。以下は各処理の抜粋。

**Bad Code**

```csharp
// 戦闘ルール内でHUDも直接更新する。
_health = Mathf.Max(0, _health - damage);
_healthBar.value = _health;
```

**Good Code**

```csharp
// HPを所有する戦闘ロジックの処理。
_health = Mathf.Max(0, _health - damage);

// HUD側の既存の表示更新処理。
_healthBar.value = _playerHealth.Current;
```

Badは表示と戦闘の変更理由が混在する。GoodはHPの変更と表示側の読取を分離する。反対に、単一のSlider表示だけが要求なら独立したHPモデルの新設は不要。Class数ではなく実在する責務と利用条件で決める。

## 5. YAGNI — No Speculative Structure

### Definition

現在確認されていない将来要求のために構造を先回りして追加しない。

### Rule

「将来必要になるかもしれない」は、Type / Interface / Layer / Setting / Extension Pointを追加する根拠にならない。

### Do not add for speculation alone

- Interface
- Abstract Base Class
- Manager
- Controller
- Service
- Registry
- Factory
- Strategy
- Profile
- ScriptableObject
- Event Bus
- Cache
- Watcher
- Generic Target
- Platform abstraction
- Dependency Injection layer

実装Variationは予測せず、Variationが実際に確認された時点で再評価する。

### 対比例：YAGNI

既存Componentで要求を満たせる場合。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| 単一の音声再生 | `audioService.Play(clip);` のためだけのInterface・実装・転送層 | `_audioSource.PlayOneShot(clip);` | 複数Backendや再生順序の調停が実在するなら別途評価。 |
| 一つの局所設定 | `_profile.Speed` を読むためだけの独立Asset | `[SerializeField] private float _speed = 4f;` | 独立した共有・差し替えが要求ならScriptableObjectを検討。 |

## 6. DRY — Abstract Proven Knowledge Duplication

### Definition

DRYの対象は似た構文ではなく、同じKnowledge、同じRule、同じChange Reasonの重複である。

### Rule

重複が実際に確認され、その重複が同じ理由で変更される場合にのみ共通化を検討する。

### Do not abstract only because

- Methodの見た目が似ている。
- 同じAPIを呼んでいる。
- 同じ`Mathf.Clamp`等を使っている。
- 将来3箇所に増えそう。
- Helperへ移せそう。
- Generic化できそう。

### DRY trigger

共通化前に次を確認する。

- 同じKnowledgeか。
- 同じChange Reasonか。
- 実際のDuplicationか。
- 共通化後の名前と責務が明確か。
- 共通化が依存関係を悪化させないか。

### 対比例：DRY

前提：音量と入力感度は別の設定で、現在はどちらも0～1の値域を持つ。

**Bad Code**

```csharp
_volume = Mathf.Clamp01(volume);
_sensitivity = Mathf.Clamp(sensitivity, MIN_VOLUME, MAX_VOLUME);
```

**Good Code**

```csharp
_volume = Mathf.Clamp01(volume);
_sensitivity = Mathf.Clamp01(sensitivity);
```

同じ数式でも入力感度は音量の定数に依存しない。同じ仕様変更に追従すべき知識が実在する場合に限り、その知識を所有する既存TypeのMethodへ集約する。例えば、購入画面と購入確定処理が同じ値引き規則を持つ場合、両者で `price * discountRate` を個別実装するのではなく、既存の価格計算Ownerが提供する `CalculateDiscountedPrice(price)` を利用する。表示用と決済用で異なる規則なら共有しない。

## 7. SOLID — Conditional Architecture Toolset

SOLIDを「すべてのClassが満たすべきChecklist」として扱わない。

実在する設計問題に応じて選択的に使うArchitecture Toolsetとして扱う。

### 7.1 SRP — Cohesive Responsibility

SRPを「1 Class = 1 Property / 1 Method / 1 Operation」と解釈しない。

1 Typeは、凝集した一つの責務または一つのChange Reasonを持つ。

同じ責務に属するFar Clip、Near Clip、FOV、Depth、Culling Mask等をProperty単位で別Typeへ機械的に分割しない。

反対に、独立したゲームルール・状態管理・進行制御・表示などの変更理由を、同じFeatureやLifetimeであることだけで一つのTypeへ集約しない。管理・制御の責務と、管理対象自身の状態・挙動は区別する。分割により循環依存・過剰な転送・状態の二重管理を生まない構造を選ぶ。

### 7.2 OCP — Confirmed Variation Only

確認されたVariation Axisに対してのみExtension Boundaryを作る。

OCP trigger:

- 複数実装が実在する。
- Backend切替がRequirementである。
- Platform差分が確認されている。
- 外部SDK境界がある。
- 変更頻度の異なる実装を分離する必要がある。

### 7.3 LSP — Validate After Abstraction

Inheritance / Interfaceを採用した場合にSubtypeがBase Contractを壊さず置換可能か検証する。

LSPを満たすためにInheritanceを導入しない。

### 7.4 ISP — Only After Interface Need Exists

Interfaceが必要と判断された場合にのみ、Consumerが不要なMemberへ依存していないか確認する。

ISPを理由に細粒度Interfaceを先回りして大量生成しない。

### 7.5 DIP — Real Dependency Boundary Only

Project Infrastructure、外部SDK、Backend、I/O等、依存方向を制御する実在理由がある場合に適用する。

代表的な有効Boundary:

- Save backend
- Network backend
- Platform SDK
- Store / Payment SDK
- External API
- File I/O
- Test replacementが必要な外部Boundary

Local BehaviorへDI ContainerやInterface Layerを追加しない。

### 対比例：SOLIDを適用する境界

以下は記載した要求・契約が成立している場合の断片。プロジェクト固有の名前は既存機能を表す仮名。

| Rule | Bad Code | Good Code | 理由・適用条件 |
| --- | --- | --- | --- |
| SRP | `CameraFarClipWatcher` と `CameraNearClipWatcher` を値ごとに新設 | `_previousNear = camera.nearClipPlane;` と `_previousFar = camera.farClipPlane;` を既存Tracker内に保持 | 同一時点で追跡する要件ならOwnerとLifetimeが同じ。異なる責務の集約はKISSの例を参照。 |
| OCP | 複数Consumerがそれぞれ `new LocalSettingsStore()` / `new CloudSettingsStore()` を切り替える | `_store.TryLoad(key, out value);` （選択済みのISettingsStore契約） | Backend切替が実在し、変更箇所の分散が問題の場合。単一実装かつ外部境界なしなら具体型で十分。 |
| LSP | `throw new KeyNotFoundException();` （未登録時falseのTryLoad契約） | `return _settings.TryGetValue(key, out value);` | 未登録の契約を全実装で守る。通信エラーや契約違反まで無条件にfalseにしない。 |
| ISP | 読取専用Consumerの依存契約が `DeleteAll()` も公開 | `_reader.TryLoad(key, out value);` （読取契約のみ） | 読取専用と書込の別Consumerが実在し、Interfaceが必要な場合。 |
| DIP | `File.ReadAllText(path);` をドメイン判断に直書き | `_settingsStore.TryLoad(key, out value);` | 外部I/Oの切替・テスト置換が要求の場合。局所的なUnity処理には導入しない。 |

## 8. Architecture Decision Flow

```mermaid
flowchart TD
    A["Requirement / Existing Contracts"] --> B["Responsibility / Ownership / Change Axis"]
    B --> C["Cohesion / Coupling"]
    C --> D{"既存TypeまたはUnity APIで責務境界を維持できる?"}
    D -->|Yes| E["既存責務を利用"]
    D -->|No| F["必要な責務を独立させる"]
    E --> G["KISS / YAGNI: 過剰分割と過剰統合を避ける"]
    F --> G
    G --> H["Proven DRY / Conditional SOLID"]
    H --> I["Architecture / Type / File / Folder Structure"]
    I --> J["Type Naming Contract"]
```

## 9. Abstraction Triggers

抽象化は次のいずれかが確認された場合に検討する。

- Proven Knowledge Duplication
- Confirmed Variation Axis
- External / Package / SDK Boundary
- Distinct Owner or Lifetime
- Independent Execution Model
- Replaceable Backend
- Explicit testing boundary for external I/O

抽象化できること自体はTriggerではない。

## 10. Anti-patterns

次をPattern名や将来性だけで追加しない。

- PropertyごとのWatcher / Tracker / Controller
- 1実装しかないInterface + Base + Default implementation
- Thin Manager / Controller / Service forwarding layer
- 管理・制御Typeを避けるために、異なる機能の状態や進行制御を一つのDomain Objectへ集約する
- Generic Helper for syntax-only duplication
- One Profile ScriptableObject with no variation
- DI Container for Local Behavior
- Patternを完成させるためのClass
- 長いType名を短縮するためだけの別Type

## 11. Naming is Downstream

命名は設計の入口ではなく設計判断の結果である。

長いType名が生成された場合、最初に名前を短縮しない。先に次を確認する。

1. そのTypeは本当に必要か。
2. 既存Ownerへ置けないか。
3. Property単位で過剰分割していないか。
4. 複数責務を名前へ詰め込んでいないか。
5. Speculative abstractionではないか。
6. Context / Namespace重複がないか。
7. Role suffixが設計不足を隠していないか。

Type / Responsibility / File Structureが確定した後、新規Type、Planned Type、明示Renameへ`development/type-naming-standards.md`を適用する。

Naming ContractはArchitecture correctnessを代替しない。Naming Reviewで構造上の疑いが見つかった場合はArchitecture判断へ戻り、Type NecessityとResponsibilityを再確認する。

## 12. Checklist

- [ ] User Explicit RequirementとUser Policyを先に確認した。
- [ ] Existing Owner / Requirement Surfaceを確認した。
- [ ] 要求上の責務・変更理由・Ownership・依存方向を特定し、境界を保つSimplest Cohesive Solutionを選択した。
- [ ] Speculative Structureを削除した。
- [ ] SRPをProperty単位分割として扱っていない。独立した責務を無理に統合していない。
- [ ] DRY対象がProven Knowledge Duplicationである。
- [ ] Interface / Base / Strategy等に実在するVariationまたはBoundaryがある。
- [ ] SOLIDを機械的Layering Ruleとして使用していない。
- [ ] 新規Type / Fileに実在する責務またはBoundary理由がある。
- [ ] NamingをArchitecture確定後に適用した。
- [ ] 新規/明示Rename TypeはSemantic Type Naming Contractを満たす。

## 13. Common Mistakes

- KISSを「全部1Class」や「最小File数」にする。
- Manager / ControllerのRoleを避けるため、必要な管理・制御責務を別Typeへ押し込む。
- YAGNIを理由に実在するBoundaryまで否定する。
- DRYをSyntax Duplicationの排除として使う。
- SRPでPropertyごとにClassを分ける。
- OCPで将来用Extension Pointを先に作る。
- LSPを抽象化作成理由として使う。
- ISPでInterfaceを細分化してから必要性を考える。
- DIPでLocal BehaviorへDIを導入する。
- Naming Ruleで設計不足を隠す。
- 長い名前を意味不明な略語へ機械的に短縮する。

## 14. Final Rule

> Naming is the result of design, not the starting point of design.
