# Target Profile: Python (`python`)

- **ターゲットバージョン**: `1.0`
- **対象システムの性質（ADR 0008）**: Python CLI スクリプト（非対話・引数入力・stdout/stderr 出力）
- **採用言語・固定ツール一式（ADR 0007）**:
  - 言語 / ランタイム: Python 3.12（標準ライブラリのみ、外部依存ゼロ）
  - 構文検査・単体テスト: `python3 -m compileall -q .` / `python3 -m unittest discover -s tests`
- **設計イディオム**:
  - `calc_pkg/lexer.py`, `calc_pkg/parser.py`, `calc_pkg/evaluator.py`, `calc.py` に分離し、`dataclasses` と型ヒントを活用する。
  - Go ターゲットのコードは一切参照・流用しない（ADR 0002）。
- **Layer 4 検証ハーネスと検証境界（ADR 0008）**:
  - バイトコード構文検査（`compileall`）＋ Python 単体テスト（`unittest`）＋ 共通 Conformance Test（`specs/conformance/cases.json` を `python3 targets/python/generated/calc.py` へ実行）。
- **デフォルト再生成戦略（ADR 0009）**: `patch`（必要に応じてユニット単位 `clean` を実行。常に Clean Rebuild 可能性を維持）。
