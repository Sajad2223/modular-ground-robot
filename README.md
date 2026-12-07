# Modular Ground Robot

CAD and engineering source for two ground-robot layouts with modular electronics, drivetrain and sensor mounts. The project combines Fusion assembly scripts, printed-part preparation and mechanical calculation reports.

## Getting started

Autodesk Fusion for native assembly scripts. Python and the CAD/plotting dependencies used by each generator. Supplier geometry and the appropriate fabrication tools are required for a full rebuild.

## Project structure

`cad/` contains geometry and Fusion scripts. `engineering/` contains calculations. `manufacturing/` contains print-preparation tools. `research/` and `documentation/` retain supporting notes.

## Configuration

Open the Fusion scripts in `cad/` inside Autodesk Fusion. The engineering and manufacturing generators use settings near the top of each script. Full geometry regeneration requires the referenced supplier parts and baseline CAD assets.
