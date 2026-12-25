# Contributing to Demeter

Thanks for your interest in improving Demeter. This repository contains an evolving agricultural environmental-monitoring prototype. Contributions should preserve the distinction between implemented prototype capabilities and planned work.

## Before making changes

- Read the project [README](README.md) and the relevant documents in `docs/`.
- Check the current hardware and measurement limitations before changing sensor logic.
- Keep changes focused. Open an issue first for larger design changes or changes to sensor data contracts.

## Development setup

Use Python 3.10 or later. From the repository root, create and activate a virtual environment, then install the dependencies:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies and run the test suite:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The unit tests do not require an Arduino board or a locally installed Ollama model.

## Branch and pull-request workflow

1. Start from an up-to-date `main` branch.
2. Create a focused branch, for example `feature/sensor-calibration`, `fix/reading-validation`, or `docs/setup-guide`.
3. Make small commits with descriptive messages.
4. Run the relevant tests and record the commands and results.
5. Open a pull request describing the motivation, implementation, validation, and any limitations.
6. Keep unrelated formatting or refactoring out of the pull request.

## Measurement and data integrity

- Treat the Demeter Soil Moisture Index (DSMI) as a prototype-specific relative index, not volumetric water content.
- Treat the LDR-based Demeter Light Index as relative brightness, not lux, PAR, or PPFD.
- Do not report pH or NPK as measured by the current hardware unless the relevant sensors are implemented, calibrated, and validated.
- Preserve validation for missing, non-finite, and out-of-range sensor readings.
- Document calibration procedures and the conditions under which measurements were collected.
- Clearly distinguish measured values, simulated values, estimates, and AI-generated interpretations.

## Architecture guidelines

- Keep serial-port ownership in the monitor process; API routes should not open the hardware serial connection.
- Keep deterministic validation and environmental classification separate from optional AI interpretation.
- Preserve database migration behavior when changing the stored reading schema.
- Ensure that sensor collection and storage continue to behave sensibly when the optional local AI service is unavailable.

## Security and repository hygiene

- Never commit API keys, access tokens, passwords, private farmer data, or a real `.env` file.
- Use `.env.example` for documented configuration defaults.
- Do not commit virtual environments, local SQLite databases, generated logs, or other machine-specific runtime data.
- Review staged files before committing.

## Pull-request checklist

- [ ] The change has a clear, focused purpose.
- [ ] Relevant tests pass, or the reason they could not be run is stated.
- [ ] Documentation and examples match the implemented behavior.
- [ ] Hardware-dependent behavior is identified as such.
- [ ] Simulated, estimated, and AI-generated outputs are not presented as validated measurements.
- [ ] No secrets or private data are included.
