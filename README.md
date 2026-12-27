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
| `LICENSE` | What you can do with the script. |

## How to use it

You need Rhino 8, with a document in metres.

1. In Grasshopper, add a **Python 3 Script** component.
2. Open the `.py` file, copy all the text and paste it in the component.
3. Give the inputs and outputs the names listed in the first lines of the script.
4. Connect a Panel to the output `out`. It shows the instructions and the names that are still missing.

If you connect nothing, the building appears in its original place. Connect your own point and line to move it. Going from the start to the end of the line, the house must be on the left. Then change the values at the top of the script, one at a time, and watch what happens.

## Credits

- Design logic and original Grasshopper definition: Andrés Obregón L., 2012
- Original file: 12-06-RV12-2 (June 2012, version 12), last saved on 2 August 2012
- Project, August 2012: Marco Montes and Andrés Obregón L. (architects)
- Python version: 2026, with the help of AI tools

## License

MIT. You can use, change and share this script, also in paid work, if you keep the name of the author and the license text. See the file `LICENSE`.
