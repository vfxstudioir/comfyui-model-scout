# ComfyUI Model Scout

A small, read-only command-line tool for auditing a ComfyUI `models` directory.

It helps you:
- inventory model files by folder and extension;
- find exact duplicate files using SHA-256;
- locate empty directories;
- export a machine-readable JSON report;
- avoid accidentally moving or deleting model files.

**No files are modified.** Model files are only read when duplicate detection is enabled.

## Requirements

- Python 3.10+
- No third-party dependencies

## Quick start

```bash
python -m comfyui_model_scout "F:\ComfyUI\models"
```

On Windows, you can also use:

```powershell
py -m comfyui_model_scout "F:\ComfyUI\models" --duplicates --json report.json
```

Or run the single-file script directly:

```bash
python scout.py "F:\ComfyUI\models" --duplicates
```

## Options

```text
usage: comfyui-model-scout PATH [--duplicates] [--json FILE] [--include-hidden]
```

- `PATH`: the ComfyUI `models` directory to inspect.
- `--duplicates`: hash files and report exact duplicates. This can take time for large model collections.
- `--json FILE`: save the full inventory report as JSON.
- `--include-hidden`: include hidden files and directories.

## Example output

```text
ComfyUI Model Scout
Root: F:\ComfyUI\models

Folders
  checkpoints       12 files   48.2 GB
  clip               4 files    7.1 GB
  loras             31 files   18.4 GB
  vae                3 files    1.2 GB

Total: 50 files, 74.9 GB
Empty directories: 1
Exact duplicate groups: 2
```

The numbers above are illustrative.

## Safety and limitations

- The tool is read-only; it never deletes, renames, moves, or edits files.
- Duplicate detection compares file contents, not just filenames.
- Symlinks are not followed.
- Files that cannot be read are reported as errors rather than silently ignored.
- The report is an inventory aid, not a guarantee that a model is compatible with a particular ComfyUI node or workflow.

## Development

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome. Please include your Python version, operating system, and a small anonymized example of the folder structure when reporting a bug.

## License

MIT. See [LICENSE](LICENSE).
