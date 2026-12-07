# -*- coding: utf-8 -*-
"""
个人心得星球双仓同步脚本：
1. 增量镜像到 E:\\ai-media-archive\\personal_insights\\（E 盘未接入时安全跳过）
2. 若已配置 Git 远程仓库 origin，则自动提交并推送到 GitHub
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SRC_ROOT = Path(r"D:\反重力\personal-insight-planet")
E_DRIVE_ROOT = Path("E:/")
E_TARGET = Path(r"E:\ai-media-archive\personal_insights")

SKIP_NAMES = {".git", "__pycache__", ".DS_Store"}


def sync_to_e_drive() -> tuple[bool, str]:
    if not E_DRIVE_ROOT.exists():
        return False, "未检测到 E 盘，已跳过 E 盘镜像"
    E_TARGET.mkdir(parents=True, exist_ok=True)
    copied = 0
    for src in SRC_ROOT.rglob("*"):
        if not src.is_file():
            continue
        if any(part in SKIP_NAMES for part in src.parts):
            continue
        rel = src.relative_to(SRC_ROOT)
        dst = E_TARGET / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime or src.stat().st_size != dst.stat().st_size:
            shutil.copy2(src, dst)
            copied += 1
    stamp = E_TARGET / "LAST_SYNC.txt"
    stamp.write_text(
        f"最后同步时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"源目录: {SRC_ROOT}\n"
        f"增量更新文件数: {copied}\n",
        encoding="utf-8",
    )
    return True, f"已增量同步 {copied} 个文件至 {E_TARGET}"


def find_git() -> str:
    for candidate in (r"D:\Git\cmd\git.exe", r"C:\Program Files\Git\cmd\git.exe", "git"):
        if candidate == "git" or Path(candidate).exists():
            return candidate
    return "git"


def sync_to_github(message: str = "") -> tuple[bool, str]:
    git = find_git()
    if not (SRC_ROOT / ".git").exists():
        return False, "尚未初始化 Git 仓库（可先在 D:\\反重力\\personal-insight-planet 执行 git init 并绑定 GitHub origin）"

    status = subprocess.run(
        [git, "status", "--porcelain"],
        cwd=str(SRC_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    if status.stdout.strip():
        commit_msg = message.strip() or f"sync: 更新个人心得星球 ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
        subprocess.run([git, "add", "."], cwd=str(SRC_ROOT), check=True)
        subprocess.run([git, "commit", "-m", commit_msg], cwd=str(SRC_ROOT), check=True)

    remotes = subprocess.run(
        [git, "remote"],
        cwd=str(SRC_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    if "origin" not in remotes.stdout.split():
        return False, "本地已提交，但尚未绑定 GitHub 远程仓库 origin"

    push = subprocess.run(
        [git, "push", "-u", "origin", "main"],
        cwd=str(SRC_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    if push.returncode == 0:
        return True, "已推送至 GitHub"
    return False, f"GitHub 推送失败（退出码 {push.returncode}）"


def main() -> int:
    parser = argparse.ArgumentParser(description="个人心得星球双仓同步")
    parser.add_argument("-m", "--message", default="", help="Git 提交说明")
    parser.add_argument("--skip-e", action="store_true", help="跳过 E 盘镜像")
    parser.add_argument("--skip-git", action="store_true", help="跳过 GitHub 同步")
    args = parser.parse_args()

    if not args.skip_e:
        ok_e, msg_e = sync_to_e_drive()
        print(f"[{'PASS' if ok_e else 'SKIP'}] {msg_e}")

    if not args.skip_git:
        ok_g, msg_g = sync_to_github(args.message)
        print(f"[{'PASS' if ok_g else 'SKIP'}] {msg_g}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
