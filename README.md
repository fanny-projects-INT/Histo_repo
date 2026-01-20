# Histology Data Processing

This repository contains a Jupyter notebook for processing histology data, specifically converting brain trajectory coordinates from Brainreg to IBL (International Brain Laboratory) atlas format.

## Installation

1. Clone this repository.
2. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

Note: You may need to install additional packages like `ibllib` if `iblatlas` is not available. Check the IBL documentation for setup.

## Usage

### Environment Setup

#### Launch Brainglobe Environment
To work with Brainglobe:
```
conda activate brainglobe
napari
```
Adjust your conda environment as needed.

#### Launch IBL GUI
To launch the IBL electrophysiology atlas GUI:
```
conda activate spikeinterface_env
python path/to/iblapps/atlaselectrophysiology/ephys_atlas_gui.py -o True
```
Replace `path/to/iblapps` with the actual path to your IBL apps installation.

### Running the Notebook

1. Open `histology.ipynb` in Jupyter Notebook or JupyterLab.
2. Update the configuration variables in the code cell:
   - `DATA_ROOT`: Path to your data directory (e.g., `r"D:\Data_Mice"`)
   - `MOUSE_ID`: The mouse identifier (e.g., `"VF060_2025_08_08"`)
3. Run the cells sequentially.

The notebook performs the following:
- Loads the Allen Atlas at 25μm resolution.
- Automatically constructs paths based on `DATA_ROOT` and `MOUSE_ID`.
- Loads trajectory data from Brainreg (in CCF apdvml coordinates).
- Converts coordinates to IBL format (mlapdv in microns).
- Saves the converted coordinates as `xyz_picks.json` in ALF format.

## Requirements

- Python 3.7+
- Jupyter Notebook
- NumPy
- IBL Atlas library

## License

[Add license if applicable, e.g., MIT]

## Contributing

Feel free to open issues or pull requests.