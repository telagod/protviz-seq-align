from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class Alignment:
    names: List[str]
    seqs: List[str]  # 已对齐（包含'-'）

    def check(self):
        if not self.seqs:
            raise ValueError("未读取到序列")
        L = len(self.seqs[0])
        for s in self.seqs:
            if len(s) != L:
                raise ValueError("输入不是对齐的：序列长度不一致。请先做多序列比对(MSA)。")
        return self


def parse_alignment(path: str) -> Alignment:
    with open(path, "r", encoding="utf-8") as f:
        head = f.read(1024)
        f.seek(0)
        if head.lstrip().upper().startswith("CLUSTAL"):
            return _parse_clustal(f.read()).check()
        else:
            return _parse_fasta(f.read()).check()


def parse_alignment_text(text: str) -> Alignment:
    head = text[:1024]
    if head.lstrip().upper().startswith("CLUSTAL"):
        return _parse_clustal(text).check()
    else:
        return _parse_fasta(text).check()


def _parse_fasta(text: str) -> Alignment:
    names: List[str] = []
    seqs: List[str] = []
    name = None
    buf: List[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            if name is not None:
                names.append(name)
                seqs.append("".join(buf))
            name = line[1:].strip() or f"seq{len(names)+1}"
            buf = []
        else:
            buf.append(line)
    if name is not None:
        names.append(name)
        seqs.append("".join(buf))
    return Alignment(names=names, seqs=seqs)


def _parse_clustal(text: str) -> Alignment:
    lines = [ln.rstrip("\n") for ln in text.splitlines() if ln.strip()]
    # 跳过标题行（第一行以CLUSTAL开头）
    if not lines or not lines[0].upper().startswith("CLUSTAL"):
        raise ValueError("CLUSTAL 文件格式错误：缺少标题行")
    lines = lines[1:]

    chunks: Dict[str, List[str]] = {}
    for ln in lines:
        if ln.startswith("#"):
            continue
        # 共识行（*:.）或纯空格行跳过
        if set(ln.strip()) <= set("*:. "):
            continue
        # 典型格式: name  <spaces>  SEQ-SEGMENT  [position]
        parts = ln.split()
        if len(parts) < 2:
            continue
        name = parts[0]
        seg = parts[1]
        chunks.setdefault(name, []).append(seg)

    names = list(chunks.keys())
    seqs = ["".join(chunks[n]) for n in names]
    return Alignment(names=names, seqs=seqs)
