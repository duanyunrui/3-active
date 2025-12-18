#!/usr/bin/env python3
from pathlib import Path

ACTIVE_ROOT = Path("/public1/home/yrduan/ga-c/active")
GPUMD = "/public1/home/yrduan/soft/gpumd/GPUMD/src/gpumd"

JOB_TEMPLATE = """#!/bin/bash
#SBATCH -J active_{ID}
#SBATCH -N 1
#SBATCH --gres=gpu:1
#SBATCH --output=active_{ID}.out
#SBATCH --error=active_{ID}.err
#SBATCH -p gpu5090

module load gcc/11.3.0
module load cuda/12.4

{COMMANDS}
"""

def main():
    # 1. 发现所有 active learning case（每个包含 run.in）
    cases = sorted([d for d in ACTIVE_ROOT.rglob("*") if (d/"run.in").exists()])

    if len(cases) == 0:
        print("No cases found in active/. Abort.")
        return

    print(f"Found {len(cases)} cases.")

    # 2. 均分为 4 份
    chunks = [cases[i::4] for i in range(4)]

    # 3. 为每份生成提交脚本
    for idx in range(4):
        cmds = []
        for case in chunks[idx]:
            cmds.append(f"cd {case} && {GPUMD} > gpumd.log")

        script = JOB_TEMPLATE.format(ID=idx+1, COMMANDS="\n".join(cmds))

        jobfile = Path(f"submit_{idx+1}.slurm")
        jobfile.write_text(script)
        print(f"Generated {jobfile} with {len(chunks[idx])} cases.")

    print("Done. Use:")
    print("  sbatch submit_1.slurm")
    print("  sbatch submit_2.slurm")
    print("  sbatch submit_3.slurm")
    print("  sbatch submit_4.slurm")

if __name__ == "__main__":
    main()
