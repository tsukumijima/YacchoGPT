"""
wrapper/agy ラッパーの入出力・分岐の試験。
"""

import importlib.machinery
import importlib.util
import json
import os
import stat
import subprocess
from pathlib import Path
from types import ModuleType


WRAPPER_PATH = Path(__file__).resolve().parent.parent / 'wrapper' / 'agy'


def _load_wrapper() -> ModuleType:
    """
    拡張子なしの wrapper/agy ラッパーをテスト用モジュールとして読み込む。

    Returns:
        ModuleType: 読み込んだラッパーモジュール
    """

    loader = importlib.machinery.SourceFileLoader('yachiyo_agy_wrapper', str(WRAPPER_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def _write_executable(path: Path) -> Path:
    """
    実行可能なテスト用スクリプトを作成する。

    Args:
        path (Path): 作成する実行ファイルのパス

    Returns:
        Path: 作成したパス
    """

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('#!/bin/sh\n', encoding='utf-8')
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def _git(cwd: Path, *args: str) -> None:
    """
    テスト用のリポジトリで git を実行する。

    Args:
        cwd (Path): 実行するフォルダ
        *args (str): git へ渡す引数
    """

    subprocess.run(
        ['git', '-c', 'user.name=test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false', *args],
        cwd=cwd,
        check=True,
        capture_output=True,
    )


WRAPPER = _load_wrapper()


def test_appends_yachiyo_on_acp_in_plain_directory(tmp_path: Path) -> None:
    command = WRAPPER.build_command('/usr/bin/agy', ['acp', '--gemini-dir', '/tmp/a b'], tmp_path, {}, tmp_path / 'home')
    assert command == ['/usr/bin/agy', 'acp', '--gemini-dir', '/tmp/a b', '--agent', 'yachiyo']


def test_skips_when_non_acp_or_explicit_agent_or_env_disabled(tmp_path: Path) -> None:
    home = tmp_path / 'home'
    assert WRAPPER.build_command('/usr/bin/agy', ['--version'], tmp_path, {}, home) == ['/usr/bin/agy', '--version']
    assert WRAPPER.build_command('/usr/bin/agy', ['acp', '--agent', 'custom'], tmp_path, {}, home) == ['/usr/bin/agy', 'acp', '--agent', 'custom']
    assert WRAPPER.build_command('/usr/bin/agy', ['acp', '--agent=custom'], tmp_path, {}, home) == ['/usr/bin/agy', 'acp', '--agent=custom']
    assert WRAPPER.build_command('/usr/bin/agy', ['acp'], tmp_path, {'YACCHOGPT_DISABLE': '1'}, home) == ['/usr/bin/agy', 'acp']


def test_disables_from_claude_settings_in_workspace_or_repo_root(tmp_path: Path) -> None:
    repo = tmp_path / 'repo'
    subdir = repo / 'nested' / 'dir'
    subdir.mkdir(parents=True)
    _git(repo, 'init', '-q')
    (repo / '.claude').mkdir()
    (repo / '.claude' / 'settings.json').write_text(json.dumps({'agent': ''}), encoding='utf-8')

    home = tmp_path / 'home'
    assert WRAPPER.build_command('/usr/bin/agy', ['acp', '--foo'], repo, {}, home) == ['/usr/bin/agy', 'acp', '--foo']
    assert WRAPPER.build_command('/usr/bin/agy', ['acp', '--foo'], subdir, {}, home) == ['/usr/bin/agy', 'acp', '--foo']


def test_worktree_reads_main_checkout_settings(tmp_path: Path) -> None:
    main_checkout = tmp_path / 'main'
    worktree = tmp_path / 'worktree'
    main_checkout.mkdir()
    _git(main_checkout, 'init', '-q')
    _git(main_checkout, 'commit', '-q', '--allow-empty', '-m', 'init')
    _git(main_checkout, 'worktree', 'add', '-q', str(worktree))
    subdir = worktree / 'nested'
    subdir.mkdir()
    home = tmp_path / 'home'

    # 無効化設定のない worktree では従来どおりヤチヨを指定する
    assert WRAPPER.build_command('agy', ['acp'], worktree, {}, home) == ['agy', 'acp', '--agent', 'yachiyo']

    # メインチェックアウトのローカル設定 (Git の管理外で worktree には複製されない) を、worktree とそのサブディレクトリへ適用する
    (main_checkout / '.claude').mkdir()
    (main_checkout / '.claude' / 'settings.local.json').write_text(json.dumps({'agent': ''}), encoding='utf-8')
    for cwd in (worktree, subdir):
        assert WRAPPER.build_command('agy', ['acp'], cwd, {}, home) == ['agy', 'acp']

    # メインチェックアウトが HOME の場合、その設定はユーザー設定として扱う
    assert WRAPPER.is_disabled_in_claude_settings(worktree, main_checkout) is False


def test_disables_from_enabled_plugins_false_and_ignores_home_settings(tmp_path: Path) -> None:
    fake_home = tmp_path / 'home'
    (fake_home / '.claude').mkdir(parents=True)
    (fake_home / '.claude' / 'settings.json').write_text(json.dumps({'agent': ''}), encoding='utf-8')

    # HOME の settings.json はプロジェクト設定として扱わない
    project_a = fake_home / 'project_a'
    project_a.mkdir()
    assert WRAPPER.is_disabled_in_claude_settings(project_a, fake_home) is False

    # enabledPlugins で yacchogpt (yacchogpt@yacchogpt) が false なら無効化する
    project_b = fake_home / 'project_b'
    (project_b / '.claude').mkdir(parents=True)
    (project_b / '.claude' / 'settings.local.json').write_text(
        json.dumps({'enabledPlugins': {'yacchogpt@yacchogpt': False}}),
        encoding='utf-8',
    )
    assert WRAPPER.is_disabled_in_claude_settings(project_b, fake_home) is True


def test_find_real_agy_skips_the_wrapper_itself(tmp_path: Path) -> None:
    # 導入の手順では ~/.gemini/bin/agy にラッパーへのシンボリックリンクを張り、T3 Code はそれを起動する
    # ラッパー自身を本体として選ぶと自分を起動し続けるので、リンクとラッパーの隣にあるものは本体から除く
    home = tmp_path / 'home'
    wrapper = _write_executable(tmp_path / 'plugin' / 'bin' / 'agy')
    link_dir = home / '.gemini' / 'bin'
    link_dir.mkdir(parents=True)
    (link_dir / 'agy').symlink_to(wrapper)
    real = _write_executable(tmp_path / 'opt' / 'agy')
    env = {'PATH': os.pathsep.join([str(link_dir), str(wrapper.parent), str(real.parent)])}

    assert WRAPPER.find_real_agy(link_dir / 'agy', env, home, False) == str(real)
    # 既定のインストール先にあれば、PATH に無くても見つける (GUI から起動されたアプリは PATH が狭い)
    default = _write_executable(home / '.local' / 'bin' / 'agy')
    assert WRAPPER.find_real_agy(link_dir / 'agy', {'PATH': str(link_dir)}, home, False) == str(default)
    # 環境変数で指定した本体を最優先する
    assert WRAPPER.find_real_agy(link_dir / 'agy', {**env, 'YACCHOGPT_AGY': str(real)}, home, False) == str(real)
    # 本体がどこにも無ければ None を返す
    assert WRAPPER.find_real_agy(link_dir / 'agy', {'PATH': str(link_dir)}, tmp_path / 'empty_home', False) is None
