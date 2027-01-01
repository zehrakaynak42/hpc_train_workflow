# HPC Train Workflow

A small Python command-line tool for generating Slurm batch scripts,
submitting jobs, and checking job status. The workflow is based on how
I prepared and tracked simulation jobs during my master's thesis.

## Requirements

- Python 3, with no additional Python packages.
- A Slurm environment with `sbatch` and `squeue` for submission and tracking.
  The status command uses `sacct` when `squeue` returns no rows.

## Try it locally

Generate a batch script and run its payload with Bash:

```bash
python3 generate_job.py --name hello --command 'echo "Hello from the job"'
bash hello.sbatch
```

Bash runs the payload locally. Slurm applies the CPU, memory, and time
directives when you submit the script on a cluster.

## Run on a Slurm cluster

```bash
python3 generate_job.py --name demo --cpus 2 --mem 512M \
  --time 00:05:00 --command 'echo "Hello from Slurm"' --submit
```

Use the job ID printed by the submit command. For example, if Slurm
returns `12345`:

```bash
python3 status_job.py 12345 --name demo
```

The status command also shows the expected output filename, `demo-12345.out`.
Add any account or partition directives required by your cluster before
submitting. To edit the generated script first, omit `--submit`, then
submit the edited file with `sbatch demo.sbatch`.

## Validation

Batch generation and local payload execution were tested on macOS.
The submission response and both status paths were tested with mock
Slurm commands. A live Slurm cluster test is pending.

## Jupyter demo

Open [slurm_workflow_demo.ipynb](slurm_workflow_demo.ipynb) in VS Code
or JupyterLab. Select a Python 3.8+ kernel and run all cells from the
repository folder.

The notebook reuses the command-line tools to generate a batch script,
submit it, track the returned job ID, and display the output log.

The demo uses mock Slurm commands, so it can run without cluster access.
The job payload runs locally with Bash and writes `5050` to the demo log.
Validation on a live Slurm cluster is pending.