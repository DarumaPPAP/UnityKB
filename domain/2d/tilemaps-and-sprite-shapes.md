---
title: "Tilemap・Rule Tile・Sprite Shape制作"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Tilemap・Rule Tile・Sprite Shape制作

## Tilemap / Rule Tile

TilemapはGridベースの2Dレベル制作に使用。原典p.39は、タイルシートから隣接パターンに対応するTile Assetsを生成するAutoTile操作を紹介し、これを**Unity 6.1の新規ワークフロー**と記載する。この主張はeBookの対象時点のものとして記録し、別Releaseへの対応や開始VersionはRelease Notes/Package Changelog未照合として扱う。

Tileの隙間・Bleedingは[Sprite Atlasの設定](sprite-atlas-and-overdraw.md)で扱う。

## Sprite Shape

アウトラインと制御点を編集して道路、丘、川岸などを生成し、輪郭に沿ってSpriteを変形・配置する（p.44、49–50）。Colliderとの組合せはゲーム要件に応じて選択。

## 設計・性能判断

- Tilemapは規則的グリッドに強い。自由形状はSprite Shapeと比較。
- 見た目のSpline/Pathデータ、Collision Path、実行時に動く地形のUpdate頻度は分けて管理。
- 動的に制御点を編集する場合、Mesh/Collider再生成やPhysicsの更新コストを測定する。
- ランダム・手続き生成の結果はSeedと入力ルールを記録し、Scene編集時とビルド時の再現性を確認する。

原典：提供PDF p.39–44、49–50。Editor/Runtime動作テスト未実施。
