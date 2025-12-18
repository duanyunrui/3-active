#!/usr/bin/env python3
import shutil
from pathlib import Path
from ase.io import read
from ase.io.extxyz import write_extxyz

# 配置：源根目录 & 目标根目录
SRC_ROOT = Path("/public1/home/yrduan/ga-c/AIMD")
DST_ROOT = Path("/public1/home/yrduan/ga-c/active")

# 判断：是否正交晶格
def is_orthorhombic(cell, tol=1e-3):
    a, b, c = cell.angles()
    return abs(a-90) < tol and abs(b-90) < tol and abs(c-90) < tol

def process():
    for src in SRC_ROOT.rglob("*"):
        if src.is_file() and src.name == "POSCAR":
            src_dir = src.parent

            # 相对路径计算
            try:
                rel = src_dir.relative_to(SRC_ROOT)
            except Exception:
                rel = Path(src_dir.name)

            dst_dir = DST_ROOT / rel
            dst_dir.mkdir(parents=True, exist_ok=True)

            print(f"Processing: {src_dir} → {dst_dir}")

            # 复制 POSCAR
            dst_poscar = dst_dir / "POSCAR"
            shutil.copy(src, dst_poscar)

            # === POSCAR → Extended XYZ ===
            try:
                atoms = read(str(dst_poscar), format="vasp")

                # 输出 extended xyz（GPUMD 推荐格式）
                dst_xyz = dst_dir / "model.xyz"
                write_extxyz(dst_xyz, atoms)
                print(f"  → Written extended XYZ: {dst_xyz}")

                # 晶格判断
                cell = atoms.cell
                alpha, beta, gamma = cell.angles()
                print(f"  Cell angles: α={alpha:.4f}, β={beta:.4f}, γ={gamma:.4f}")

                if is_orthorhombic(cell):
                    run_src = DST_ROOT / "run1.in"
                    print("  Lattice: ORTHORHOMBIC → use run1.in")
                else:
                    run_src = DST_ROOT / "run2.in"
                    print("  Lattice: NON-ORTHORHOMBIC → use run2.in")

                # 覆盖写入 run.in
                shutil.copy(run_src, dst_dir / "run.in")

            except Exception as e:
                print(f"  ! ASE conversion failed: {dst_poscar}: {e}")
                continue

            # 复制 nep 文件
            for nep in ["nep0", "nep1", "nep2", "nep3"]:
                nep_src = DST_ROOT / nep
                if nep_src.exists():
                    shutil.copy(nep_src, dst_dir / nep)

            print(f"  Finished case → {dst_dir}\n")

if __name__ == "__main__":
    process()
    print("Done.")
