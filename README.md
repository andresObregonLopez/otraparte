# Parque Cultural Otraparte, 2012: a building as a set of rules

Theater and library beside the house of the writer Fernando González, Envigado, Colombia.

**Author:** Andrés Obregón L. (full credits at the end)

## Download

You don't need a GitHub account.

1. Click the green **Code** button at the top of this page.
2. Choose **Download ZIP**.
3. Open the ZIP file. All the files are inside one folder.

If you only want to read the logic, open `Otraparte_2012_building.py`, here on this page or in any text editor.

*Coming later: a Grasshopper file with the script already in place, and a Rhino file with the finished model.*

## The project

This script draws the preliminary design of 2012. It starts from two things only: **the corner of the existing house and the axis of the road**. Everything else is a rule or a value that you can change.

The logic was first written in 2012 as a Grasshopper definition with about 2,600 objects. In 2026 it was rewritten as one Python script, so that it can be read as well as run.

*This is the preliminary design. The building that was built is a later version.*

## The logic, in plain words

1. **The place comes first.** A perpendicular line goes from the corner of the house to the axis of the road. It ties the new building to the old one, and it gives the building its position and its direction. In the drawing, the corner of the house is the point 0, 0, 0.
2. **The theater gives the shape.** The plan is 15 m wide at the stage and gets narrower toward the library, to 12 m. The rows of seats are arcs. Each row is 1.05 m deep and 0.36 m higher than the one before.
3. **One slope does several jobs.** The slope of the seats continues beyond the theater. It becomes the ceiling of the entrance and the underside of the cantilever.
4. **The library sits above, in steps.** It has two floors, 1.40 m apart. The shelves of the lower floor form the edge of the upper one.
5. **The ramp joins everything.** It climbs beside the building, on the side of the house, up to the roof of the theater.

## Files

| File | What it is |
|---|---|
| `Otraparte_2012_building.py` | The script, with comments. You can read it here without any program. |
| `Otraparte_casa_museo.py` | The house beside the building, as a script. It writes a Rhino file by itself, or runs in Grasshopper. |
| `LICENSE` | What you can do with the scripts. |

## How to use the building script

You need Rhino 8, with a document in metres.

1. In Grasshopper, add a **Python 3 Script** component.
2. Open the `.py` file, copy all the text and paste it in the component.
3. Give the inputs and outputs the names listed in the first lines of the script.
4. Connect a Panel to the output `out`. It shows the instructions and the names that are still missing.

If you connect nothing, the building appears in its original place. Connect your own point and line to move it. Going from the start to the end of the line, the house must be on the left. Then change the values at the top of the script, one at a time, and watch what happens.

## The house: a Rhino file written by Python

`Otraparte_casa_museo.py` draws the house of Fernando González, the starting point of the project: 544 closed solids on 17 layers, in metres, with the corner of the house at 0, 0, 0.

**You don't need Rhino to run it.** A `.3dm` file is only data, like a text or an image. McNeel, the makers of Rhino, publish a free Python library, `rhino3dm`, that can write it. The script calculates every wall, window and roof, and the library saves them as a Rhino file.

First, install Python 3.10 or later from [python.org](https://www.python.org/downloads/), and download this page as a ZIP (see above). Unzip it. These steps suppose that the folder is in Downloads and is named `otraparte-main`.

### On a Mac

`rhino3dm` needs macOS 14 or later. Open the **Terminal** app and paste these lines, one at a time:

```
cd ~/Downloads/otraparte-main
python3 --version
python3 -m venv casa
casa/bin/python -m pip install rhino3dm shapely numpy
casa/bin/python Otraparte_casa_museo.py
```

The second line must say 3.10 or more. If it says 3.9, the Mac is using its own older Python: install the one from python.org and open Terminal again.

### On Windows

Open **PowerShell** from the Start menu and paste these lines, one at a time:

```
cd $HOME\Downloads\otraparte-main
py --version
py -m venv casa
casa\Scripts\python -m pip install rhino3dm shapely numpy
casa\Scripts\python Otraparte_casa_museo.py
```

The second line must say 3.10 or more. Windows sometimes unzips into two folders with the same name, one inside the other. If a line says that the file does not exist, type `cd otraparte-main` and try again.

### What happens

- `casa` is a small private folder for the libraries. Nothing else on your computer changes. You can delete it at the end.
- The last line takes a few seconds and prints `544 solids, 0 with errors`.
- `Otraparte_casa_museo.3dm` appears in the same folder. Open it with Rhino 8 or later.
- Change a value in the script, run the last line again, and the file is written again.

### In Grasshopper

In Rhino 8, with a document in metres, paste all the text of the file in a **Python 3 Script** component. The house comes out in `a`, with one branch per layer. The first time you need internet, because Rhino installs `numpy` and `shapely`. If you add an input named `bake` and connect a Boolean Toggle, the house goes to the Rhino file, on its layers.

### What this model is, and what it is not

The house is declared heritage. This model is an abstraction for study, not a measured record. The corridor columns and low walls are white, as in the old photographs; the brick seen today on some of them was exposed later. Pieces with "approx" in their name were read from photographs.

## Credits

- Design logic and original Grasshopper definition: Andrés Obregón L., 2012
- Original file: 12-06-RV12-2 (June 2012, version 12), last saved on 2 August 2012
- Project, August 2012: Marco Montes and Andrés Obregón L. (architects)
- Python version: 2026, with the help of AI tools
- House: 3D model in Python by Andrés Obregón L., 2026, with the help of AI tools, based on the 1:50 survey drawings by Delinear, 2012 drawings, a topographic survey and photographs

## License

MIT. You can use, change and share these scripts, also in paid work, if you keep the name of the author and the license text. See the file `LICENSE`.
