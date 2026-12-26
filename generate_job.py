import argparse
import re
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description="Generate a Slurm batch script.")
parser.add_argument("--name", default="hello", help="Job name")
parser.add_argument("--cpus", type=int, default=1, help="CPUs per task")
parser.add_argument("--mem", default="128M", help="Memory per node, e.g. 512M or 2G")
parser.add_argument("--time", default="00:01:00", help="Time limit in HH:MM:SS")
parser.add_argument(
    "--command",
    default='echo "Hello from Slurm"',
    help="Shell command to run inside the job",
)
parser.add_argument(
    "--submit",
    action="store_true",
    help="Submit the generated script to Slurm",
)
args = parser.parse_args()

if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.name):
    parser.error("--name must start with a letter or digit and use only letters, digits, _ or -")
if args.cpus < 1:
    parser.error("--cpus must be at least 1")
if not re.fullmatch(r"[1-9][0-9]*[MG]", args.mem):
    parser.error("--mem must be a positive number followed by M or G")
if not re.fullmatch(r"[0-9]{2,}:[0-5][0-9]:[0-5][0-9]", args.time):
    parser.error("--time must use HH:MM:SS")

script = f"""#!/bin/bash
#SBATCH --job-name={args.name}
#SBATCH --ntasks=1
#SBATCH --cpus-per-task={args.cpus}
#SBATCH --mem={args.mem}
#SBATCH --time={args.time}
#SBATCH --output={args.name}-%j.out

{args.command}
"""

output_path = Path(f"{args.name}.sbatch")
output_path.write_text(script, encoding="utf-8")
print(f"Created {output_path}")
if args.submit:
    try:
        result = subprocess.run(
            ["sbatch", "--parsable", str(output_path)],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        parser.exit(1, "Submission failed: sbatch was not found on PATH.\n")
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"Submission failed: {error.stderr.strip()}\n")

    job_id = result.stdout.strip().split(";", 1)[0]
    print(f"Submitted job {job_id}")