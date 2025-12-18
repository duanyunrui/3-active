#!/usr/bin/env python3
import os
import shutil
from ase.io import read, write
from pathlib import Path

# --- user parameters ---
A_root = Path("/public1/home/yrduan/ga-c/AIMD/p")   # 原始根目录
B_root = Path("/public1/home/yrduan/ga-c/scp/plus_c")   # 目标根目录
N = 1                        # 每隔 N 帧取一帧
POTCAR_dir = Path("/public1/home/yrduan/ga-c/scp/plus_c")  # 存放 POTCAR_C, POTCAR_Ga 等
INCAR_file = Path("/public1/home/yrduan/ga-c/scp/plus_c/INCAR")
submit_file = Path("/public1/home/yrduan/ga-c/scp/plus_c/submit.sh")

# --- utility ---
def get_species_from_atoms(atoms):
    return sorted(set(atoms.get_chemical_symbols()), key=lambda s: atoms.get_chemical_symbols().index(s))

def make_potcar_for_species(species_list, dst_path):
    pot_files = []
    # 假设 POTCAR_C, POTCAR_Ga etc. 在 POTCAR_dir 下按 element 命名
    for el in species_list:
        p = POTCAR_dir / f"POTCAR_{el}"
        if not p.exists():
            raise FileNotFoundError(f"POTCAR for element {el} not found: {p}")
        pot_files.append(p)
    with open(dst_path, 'wb') as wfd:
        for p in pot_files:
            with open(p, 'rb') as fd:
                wfd.write(fd.read())

# --- main ---
for root, dirs, files in os.walk(A_root):
    if "movie.xyz" in files:
        rel = Path(root).relative_to(A_root)
        src_movie = Path(root) / "movie.xyz"
        dst_base = B_root / rel
        print("Found movie:", src_movie, "-> target", dst_base)
        # make the target base folder
        dst_base.mkdir(parents=True, exist_ok=True)

        # read all frames
        images = read(str(src_movie), index=":")
        for i, atoms in enumerate(images):
            if i % N != 0:
                continue
            frame_name = f"frame{i:05d}"
            dst = dst_base / frame_name
            dst.mkdir(exist_ok=True)

            # write POSCAR (or retain .xyz?)
            poscar_path = dst / "POSCAR"
            write(str(poscar_path), atoms, format="vasp", direct=True)

            # copy INCAR
            shutil.copy(INCAR_file, dst / "INCAR")

            # make POTCAR depending on species
            species = atoms.get_chemical_symbols()
            # unique species preserving order
            unique = []
            for s in species:
                if s not in unique:
                    unique.append(s)
            potcar_out = dst / "POTCAR"
            make_potcar_for_species(unique, potcar_out)

            # copy submit.sh to parent of frame (i.e. dst_base)
            shutil.copy(submit_file, dst_base / "submit.sh")
