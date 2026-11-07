---
title: "Addressables・AssetBundle設計とObject Pool"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Addressables・AssetBundle設計とObject Pool

## Addressables（原典p.81–82）

AssetBundleの上にAddressablesの参照・依存解決・Load/Releaseの管理を載せる。原典はロード単位に応じたグルーピングとオンデマンド配布を勧めるが、次の推奨は**無条件のルールではない**。

- 「全ての新規AssetをAddressableにする」：常に正しいわけではない。起動常駐の少量Assetなら直接参照で十分な場合がある。
- 「できるだけ小さなBundle」：小分けにしすぎるとBundleヘッダ、依存、ハンドル、IO、ロード回数が増える。ロード同時性と更新粒度で設計する。
- 同じ依存Assetを異なるBundleへ重複配置しないよう、Build LayoutやCatalogと参照構造を調べる。
- Download・Cache・Releaseの境界を明示し、AssetBundle解放後の参照やメモリ残存を計測する。

## Object Pool（原典p.92）

Instantiate/DestroyのCPUコストやGC Spikeが実際に問題ならPoolを比較する。先行作成しすぎるPoolはMemory/Scene管理/初期化コストを増やす。

## 検証方法

同じシーン・Asset集合で「直接参照」「Addressables構成A/B」「Poolあり/なし」を比較。Load Time、Main/Render Thread、GC Alloc、Peak Memory、Texture/AssetBundle Memory、Cold/Warm Startを測る。Poolではリセット漏れ・イベント残存・Animator/Particleの状態をテストする。

原典：提供PDF p.81–82、p.92。性能改善は未測定。
