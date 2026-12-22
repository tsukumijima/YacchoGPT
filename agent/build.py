#!/usr/bin/env python3
"""
src/ の正本から、各プラグインの配布物を生成する (標準ライブラリのみ)。

- エージェント定義: 差分 (src/claude.md・src/antigravity.md) のフロントマター + 空行 + 共通の本文 (src/core.md) + 空行 + 差分の本文
- 自己暗示: src/reminder.md を、自己暗示のフックを持つ各プラグインのフォルダへそのまま写す

プラグインは導入時にフォルダ単位でコピーされ、フォルダの外のファイルを参照できない。
そのため、同じ自己暗示の文を2か所に置いている。

使い方:
    python3 build.py          生成する
    python3 build.py --check  生成物が正本と一致するかだけを検査する (一致しなければ終了コード 1)
"""

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / 'src'

# (差分のファイル, 生成するエージェント定義)
AGENT_TARGETS = (
    ('claude.md', 'claude/agents/yachiyo.md'),
    ('antigravity.md', 'antigravity/agents/yachiyo.md'),
)
# 自己暗示の写し先
REMINDER_TARGETS = (
    'claude-reminder/reminder.md',
    'antigravity/reminder/reminder.md',
)

FRONTMATTER_PATTERN = re.compile(r'^---\r?\n(.*?)\r?\n---\r?\n(.*)$', re.DOTALL)


def compose_agent(core: str, diff: str, diff_name: str) -> str:
    """
    共通の本文と差分から、エージェント定義を合成する。

    Args:
        core (str): 共通の本文 (src/core.md)
        diff (str): 差分のファイルの中身 (フロントマター付き)
        diff_name (str): エラーの表示に使う差分のファイル名

    Returns:
        str: 合成したエージェント定義
    """

    match = FRONTMATTER_PATTERN.match(diff)
    if match is None:
        raise ValueError(f'src/{diff_name} に YAML のフロントマターがありません')
    frontmatter = match.group(1).rstrip()
    diff_body = match.group(2).strip()
    return f'---\n{frontmatter}\n---\n\n{core.rstrip()}\n\n{diff_body}\n'


def expected_outputs() -> dict[Path, str]:
    """
    生成するファイルと、その中身を返す。

    Returns:
        dict[Path, str]: 生成するファイルのパスと中身
    """

    core = (SOURCE_DIR / 'core.md').read_text(encoding='utf-8')
    outputs: dict[Path, str] = {}
    for diff_name, out_rel in AGENT_TARGETS:
        diff = (SOURCE_DIR / diff_name).read_text(encoding='utf-8')
        outputs[ROOT / out_rel] = compose_agent(core, diff, diff_name)
    reminder = (SOURCE_DIR / 'reminder.md').read_text(encoding='utf-8')
    for out_rel in REMINDER_TARGETS:
        outputs[ROOT / out_rel] = reminder
    return outputs


def find_stale() -> list[Path]:
    """
    正本と一致しない (または存在しない) 生成物を返す。

    Returns:
        list[Path]: 一致しない生成物のパス
    """

    stale: list[Path] = []
    for path, content in expected_outputs().items():
        # 改行の変換を受けずに比べるため、バイト列で読む
        if not path.is_file() or path.read_bytes() != content.encode('utf-8'):
            stale.append(path)
    return stale


def main() -> int:
    """引数に応じて、生成または一致の検査を行う。"""

    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] == ['--check']:
        stale = find_stale()
        for path in stale:
            print(f'正本と一致しません: {path.relative_to(ROOT).as_posix()} (python3 build.py で再生成してください)')
        if not stale:
            print('生成物はすべて正本と一致しています')
        return 1 if stale else 0
    if sys.argv[1:]:
        print('使い方: python3 build.py [--check]')
        return 2

    for path, content in expected_outputs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        # Windows でも LF のまま書くため、バイト列で書く
        path.write_bytes(content.encode('utf-8'))
        print(f'生成しました: {path.relative_to(ROOT).as_posix()}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
