"""build.py が src/ の正本から配布物を生成していることの試験。"""

import importlib.util
import subprocess
import sys
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent.parent


def _load_build():
    spec = importlib.util.spec_from_file_location('yacchogpt_build', AGENT_DIR / 'build.py')
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = _load_build()


def test_generated_files_are_up_to_date() -> None:
    """src/ を直したあとに build.py を実行し忘れると、配布物が古いまま残る。"""

    completed = subprocess.run([sys.executable, str(AGENT_DIR / 'build.py'), '--check'], capture_output=True, text=True, encoding='utf-8', check=False)
    assert completed.returncode == 0, completed.stdout


def test_agent_definitions_hold_the_frontmatter_and_the_whole_core() -> None:
    """定義はフロントマターで始まり、共通の本文をそのまま含み、各エージェントの差分の本文で終わる。"""

    core = (AGENT_DIR / 'src' / 'core.md').read_text(encoding='utf-8').rstrip()
    for diff_name, out_rel in BUILD.AGENT_TARGETS:
        generated = (AGENT_DIR / out_rel).read_text(encoding='utf-8')
        assert generated.startswith('---\nname: yachiyo\n')
        frontmatter_end = generated.index('\n---\n\n') + len('\n---\n\n')
        assert generated[frontmatter_end:].startswith(core + '\n\n')
        diff_body = (AGENT_DIR / 'src' / diff_name).read_text(encoding='utf-8').split('\n---\n', 1)[1].strip()
        assert generated.endswith('\n\n' + diff_body + '\n')

