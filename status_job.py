import argparse
import subprocess

parser = argparse.ArgumentParser(description="Show the status of a Slurm job.")
parser.add_argument("job_id", type=int, help="Job ID returned by sbatch")
parser.add_argument("--name", help="Job name used when generating the batch script")
args = parser.parse_args()

if args.job_id < 1:
    parser.error("job_id must be a positive integer")

job_id = str(args.job_id)

try:
    queue_result = subprocess.run(
        ["squeue", "--jobs", job_id, "--noheader", "--format=%T"],
        capture_output=True,
        text=True,
        check=True,
    )
    state = queue_result.stdout.strip()

    if not state:
        accounting_result = subprocess.run(
            [
                "sacct", "--jobs", job_id, "--allocations",
                "--noheader", "--parsable2", "--format=JobIDRaw,State",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        for row in accounting_result.stdout.splitlines():
            recorded_id, _, recorded_state = row.partition("|")
            if recorded_id == job_id:
                state = recorded_state.strip()
                break

except FileNotFoundError as error:
    parser.exit(1, f"Status check failed: {error.filename} was not found on PATH.\n")
except subprocess.CalledProcessError as error:
    detail = error.stderr.strip() or f"exit code {error.returncode}"
    parser.exit(1, f"{error.cmd[0]} failed: {detail}\n")

if state:
    print(f"Job {job_id}: {state}")
else:
    print(f"Job {job_id}: no status available yet")
    
if args.name:
    print(f"Expected output file: {args.name}-{job_id}.out")