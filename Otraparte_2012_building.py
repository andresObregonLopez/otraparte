#! python 3
"""
PARQUE CULTURAL OTRAPARTE - 2012 preliminary design, as one script
Theater and library, Envigado, Colombia

Design logic and original Grasshopper definition: Andrés Obregón L., 2012
Original file: 12-06-RV12-2 (June 2012, version 12), last saved on 2 August 2012
Rewritten as a Python script for Grasshopper in 2026, with the help of AI tools
Project, August 2012: Marco Montes and Andrés Obregón L. (architects)
License: MIT. Copyright (c) 2026 Andrés Obregón L.

This is the preliminary design of 2012. The building that was built is a later version.


THE IDEA
The whole building starts from two things: the corner of the existing house
and the axis of the road. A perpendicular from one to the other gives the
position and the orientation. Everything else is a rule or a value below.
In the drawing of 2012, the corner of the house is the point 0, 0, 0.


HOW TO USE IT (Rhino 8, document in metres)
1. In Grasshopper, place a Python 3 Script component and paste this code in it.
2. Zoom in on the component. With the + and - signs, leave these two inputs,
   with these exact names (both with Item Access):

   house_corner   a point: the corner of the house
   road_axis      a straight line: the axis of the road

   If nothing is connected to an input, the original place of 2012 is used.

3. Leave these outputs, with these exact names. To rename one, right-click it.
   A Panel connected to the output "out" says which names are still missing.

   report           text: levels, contents of each output, and messages
   setting_out      points, lines and planes that place the building
   axes             the two long sides, the four cross axes and their points
   theater_stage    stage slabs
   theater_seating  {0} stepped seating and its slab, {1} aisle steps
   vestibule        access floors, ceiling and cantilever
   offices          office slab
   walls            {0} access and toilets, {1} side A, upper part,
                    {2} side B, {3} retaining wall beside the ramp,
                    {4} retaining wall on axis 1, {5} side A, lower part
   stairs           {0} from the access to the offices and the library,
                    {1} steps between the two library floors
   library_floors   the two library floors, the beam between them and the two
                    side walkways
   library_shelves  shelves and table, one branch for each piece
   roof             {0} theater roof, {1} library roof and its ceilings
   north_facade     sill and walls around the window of the library
   library_glass    the glass of that window
   ramp             {0} the two runs and the landing, {1} side surfaces,
                    {2} side walls, {3} entrance and ramp to the theater,
                    {4} floor under the ramp
   stage_tower      front wall and the two sides of the low stage tower

4. To see the building in another place, connect your own point and line.
   Draw both flat, at the same level. Going from the start to the end of the
   line, the house must be on the left.
5. Change the values below, one at a time, and watch the building change.


WORDS USED IN THE CODE
Axis 1 is at the stage and axis 4 at the library. Side A looks to the house and
side B to the road. A "station" is a distance from axis 1 along the building.
Levels are measured from the ground level, 0.00.
"""
import Rhino
import Rhino.Geometry as rg
from Grasshopper import DataTree
from Grasshopper.Kernel.Data import GH_Path
from Grasshopper.Kernel import GH_RuntimeMessageLevel
from System import Guid
import rhinoscriptsyntax as rs


# ---------------------------------------------------------------------------
# THE ORIGINAL PLACE - used only when nothing is connected to an input
# ---------------------------------------------------------------------------
DEFAULT_HOUSE_CORNER = (0.0, 0.0, 0.0)
DEFAULT_ROAD_AXIS = ((94.398846, 1.635232, 0.0),
                     (11.385583, 40.715356, 0.0))


# ---------------------------------------------------------------------------
# VALUES YOU CAN CHANGE - all lengths in metres
# In the 2012 definition these were sliders and panels.
# ---------------------------------------------------------------------------

# Two choices
CEILING_SIDE = 1                 # vestibule ceiling: 1 = above the seating plane, -1 = below
LAST_AISLE_STEPS_AS_2012 = True  # True = last aisle steps as in 2012, longer; False = regular steps

# From the road to the building
ROAD_WIDTH = 5.50                # width of the road
PARKING_WIDTH = 5.00             # strip for parking
VERGE_WIDTH = 1.80               # green strip between the parking and the building line

# The grid
FIRST_BAY_OFFSET = 0.00          # moves the cross axes along the road
BAY_SPACING = 15.00              # distance between cross axes
AXIS_COUNT = 4                   # number of cross axes (4 axes make 3 bays)
THEATER_RADIUS = 15.00           # width of the building at the stage
LIBRARY_FRONTAGE = 12.00         # width of the building at the library
START_AXIS_RADIUS = 15.00        # half length of the guide lines of the cross axes
END_AXIS_RADIUS = 15.00          # limit for the width at the library end
SERVICES_OFFSET = 6.00           # strip for toilets and stairs, after axis 3

# Levels
ACCESS_DROP = 0.50               # the theater access is this much below the ground level
STOREY_RISE = 2.70               # from the access to the offices, and from the offices to the library
STOREY_COUNT = 3                 # levels: access, offices, library
SHELF_HEIGHT = 2.10              # height of the library shelves
LIBRARY_STEP_DEDUCTION = 0.70    # step between library floors = shelf height minus this value
LIBRARY_ROOF_CLEARANCE = 3.60    # height from the lower library floor to the roof line at axis 3
ROOF_START_OFFSET = 0.00         # level where the roof line starts, at axis 1

# Theater: the rows
ROW_DEPTH = 1.05                 # depth of each row
ROW_RISE = 0.36                  # height of each row
ROW_SOURCE_SETTING = 14          # sets the number of rows (the first ones are left out, see below)
SEAT_CENTER_CONTROL = 5.0        # curve of the rows: 5 x 10 = center 50 m behind axis 2
SEAT_CENTER_FACTOR = 10.0
THEATER_SIDE_CIRCULATION = 1.50  # width of the side aisles
SLAB_THICKNESS = 0.30            # thickness of all the floor slabs

# Vestibule
VESTIBULE_DEPTH = 7.50           # depth of the vestibule floor
VESTIBULE_FLOOR_GRADE = 0.02     # slope of the floor (2 %), down and away from the theater
CEILING_THICKNESS = 0.30         # thickness of the ceiling and the cantilever

# Access, toilets, offices and stairs
ACCESS_WALL_SETBACK = -1.20      # wall in front of the access, before axis 3
ACCESS_DOOR_WIDTH = 3.00         # opening between the toilets
ACCESS_TRAP_EXTRA_WIDTH = 6.00   # the wall in front is this much wider than the opening
WALL_THICKNESS = 0.20            # thickness of these walls
TOILET_DEPTH = 6.00              # depth of the toilets
STAIR_ZONE_WIDTH = 1.80          # strip for the stairs, along side A
SIDE_SHELF_WIDTH = 0.30          # space for shelves between the stairs and side A
PROJECTION_BALCONY = 2.10        # projection balcony, from axis 3 towards the theater
OFFICE_STAIR_RISERS = 16         # risers in each flight
OFFICE_STAIR_TREAD = 0.30        # depth of each step

# Library
LIBRARY_CONTROL_BAY = 3.75       # the lower floor goes this far over the theater, from axis 3
LIBRARY_BEAM_WIDTH = 0.30        # width of the beam between the two floors
LIBRARY_UPPER_SETBACK = 1.20     # edge of the upper floor, before the point where the seating
                                 # plane reaches the lower floor
LIBRARY_NORTH_SETBACK = 0.90     # distance from the shelves to the north end
LIBRARY_WALKWAY_WIDTH = 2.40     # width of the side walkways
LIBRARY_WALKWAY_THICKNESS = 0.15
LIBRARY_STAIR_SHIFT = -4.50      # position of the library steps, from the change of level
LIBRARY_STAIR_RISERS = 8         # risers between the two library floors
LIBRARY_STAIR_TREAD = 0.30       # depth of each step
LIBRARY_STAIR_THICKNESS = 0.07   # thickness of each step
LIBRARY_SHELF_DEPTH = 0.30       # depth of the shelves
LIBRARY_LATERAL_EXTENSION = 4.20 # length of the side shelves, added to the steps
LIBRARY_CONTROL_DIVISIONS = 3    # divides axis 3 to find where the front shelf starts
LIBRARY_TABLE_DEPTH = 0.80       # table
LIBRARY_TABLE_THICKNESS = 0.05
LIBRARY_DINTEL_SILL = 0.07       # thickness of the window sill
LIBRARY_DINTEL_GLASS = 3.50      # length of the glass

# Roofs and north facade
THEATER_TOWER_STATION = 4.50     # the stage tower goes from axis 1 to this distance
THEATER_TOWER_FRONTAGE = 9.00    # width of the stage tower
THEATER_TOWER_HEIGHT = 8.10      # height of the stage tower, from the stage
LIBRARY_EAVE_CLEARANCE = 2.40    # height of the eave over the lower library floor
NORTH_FRONT_DROP = 0.30          # height of the band over the window
NORTH_WALL_THICKNESS = 0.15

# Ramp and side walls
RAMP_CLEAR_WIDTH = 1.35          # width of each run
RAMP_SIDE_WALL = 0.30            # space for the side wall
RAMP_LANDING_GRADE = 0.08        # slope of the second run (8 %)
RAMP_RETURN_RUN_COUNT = 2        # the landing is as wide as two runs
RAMP_FACADE_THICKNESS = 0.15     # thickness of the side walls of the ramp
RAMP_PARAPET_HEIGHT = 0.60       # parapet between the two runs
RAMP_FACADE_END_SETBACK = 0.15   # the outer wall ends this much before the landing edge;
                                 # the ramp to the theater narrows by the same value
SIDE_WALL_THICKNESS = 0.30       # side walls of the building
STAGE_TOWER_WALL_THICKNESS = 0.30
AISLE_RISE_DIVISOR = 3           # aisle steps: each row is divided in 3
AISLE_TREAD_DIVISOR = 3


# ---------------------------------------------------------------------------
# INTERNAL VALUES - the logic depends on them, better not to change them
# ---------------------------------------------------------------------------
ROAD_WIDTH_DIVISOR = 2           # from width to half width
FRONTAGE_TO_RADIUS = 2           # from width to half width
MID_PARAMETER = 0.5              # middle of a line
KEEP_REFLEX_CANDIDATE = True     # which angle turns the grid when the library is wider than the stage
SERIES_COUNT_INCREMENT = 1       # one more distance than rows
LEADING_GUIDE_CULLS = (0, 0, 0)  # the first three rows are left out: that space is the stage
LAST_GUIDE_CULL = 1              # the last line of the rows is the access level

# Position of each guide inside setting_out and axes
THEATER_ARCHITECTURAL_STAGE = 6
THEATER_ACCESS = 7
OFFICE_GUIDE = 8
LOWER_LIBRARY_GUIDE = 9
LONGITUDINAL_GUIDE = 10
SEATING_INCLINE_GUIDE = 13
UPPER_LIBRARY_GUIDE = 14
ROOF_SEED_GUIDE = 16
FIRST_CROSS_AXIS = 2
SERVICE_AXIS_INDEX = 2           # axis 3 (the count starts at 0)

GH_PANEL_DECIMALS = 6            # the 2012 definition rounded the angle of the grid to 6 decimals
FIRST, SECOND = 0, 1
SINGLE_LOFT_BREP = 1
OFFICE_STAIRS_PATH = 0
LIBRARY_STAIRS_PATH = 1


# ---------------------------------------------------------------------------
# SMALL TOOLS - used by all the steps
# ---------------------------------------------------------------------------
def _unit(vector):
    """The same direction, with length 1."""
    direction = rg.Vector3d(vector)
    if not direction.Unitize():
        raise ValueError('A construction direction is zero length.')
    return direction


def _offset(curve, distance, plane, tolerance):
    """A parallel curve at a distance."""
    offsets = curve.Offset(plane, distance, tolerance, rg.CurveOffsetCornerStyle.Sharp)
    if offsets is None or len(offsets) != 1:
        raise ValueError('A road or structural offset did not return exactly one curve.')
    return offsets[FIRST]


def _closest(curve, point):
    """The closest point on a curve."""
    ok, parameter = curve.ClosestPoint(point)
    if not ok:
        raise ValueError('Could not locate the perpendicular foot on the road guide.')
    return curve.PointAt(parameter), parameter


def _cross(curve_a, curve_b, tolerance):
    """The point where two lines meet."""
    events = rg.Intersect.Intersection.CurveCurve(curve_a, curve_b, tolerance, tolerance)
    if events is None or events.Count != 1 or not events[FIRST].IsPoint:
        raise ValueError('Expected one point where two setting-out guides meet.')
    return events[FIRST].PointA


def _mid(line):
    """The middle of a line."""
    return line.PointAt(MID_PARAMETER)


def _shift_z(geometry, delta):
    """A copy, moved up or down."""
    shift = rg.Vector3d.ZAxis * delta
    if isinstance(geometry, rg.Plane):
        return rg.Plane(geometry.Origin + shift, geometry.XAxis, geometry.YAxis)
    return geometry + shift


def _is_connected(name):
    """True if a wire arrives at the input with this name."""
    return any(p.SourceCount > 0 for p in ghenv.Component.Params.Input if name in (p.Name, p.NickName))


def _or_default(value, name, default):
    """Use what is connected. If nothing is connected, use the original place of 2012."""
    if value is not None:
        return value, '{}: from the input.'.format(name)
    if _is_connected(name):
        raise ValueError('Something is connected to {}, but it is empty.'.format(name))
    return default, '{}: nothing connected, so the original place of 2012 is used.'.format(name)


def _resolve_inputs(point, axis):
    """Accept a point and a line in the different forms that Grasshopper can send."""
    if isinstance(point, Guid):
        point = rs.coerce3dpoint(point, True)
    if isinstance(axis, Guid):
        axis = rs.coercecurve(axis, raise_if_missing=True)
    if isinstance(axis, rg.Line):
        axis = rg.LineCurve(axis)
    if not isinstance(point, rg.Point3d) or not point.IsValid:
        raise ValueError('house_corner must be one point.')
    if not isinstance(axis, rg.Curve) or not axis.IsValid:
        raise ValueError('road_axis must be one line.')
    return point, axis


def _check_place(point, road, tolerance):
    """Explain the problem if the building cannot be placed with this point and this line."""
    if max(abs(end.Z - point.Z) for end in (road.PointAtStart, road.PointAtEnd)) > tolerance:
        raise ValueError('The point and the line must be flat and at the same level.')
    foot, parameter = _closest(road, point)
    along = _unit(road.TangentAt(parameter))
    to_house = point - foot
    if abs(to_house * along) > tolerance:
        raise ValueError('The line is too short: the perpendicular from the house must fall on it.')
    if along.X * to_house.Y - along.Y * to_house.X < 0.0:
        raise ValueError('The house is on the right side of the line. Flip the line, so that the house is on the left.')
    needed = ROAD_WIDTH / ROAD_WIDTH_DIVISOR + PARKING_WIDTH + VERGE_WIDTH + THEATER_RADIUS
    if to_house.Length < needed:
        raise ValueError('The house is too close to the road: {:.2f} m. It needs {:.2f} m or more.'.format(to_house.Length, needed))


def _row_offsets():
    """Distances of the rows from axis 2, without the first three."""
    offsets = [i * ROW_DEPTH for i in range(ROW_SOURCE_SETTING + SERIES_COUNT_INCREMENT)]
    for index in LEADING_GUIDE_CULLS:
        del offsets[index]
    return offsets


def _shared_datums(base, cross_axes, axis_a, axis_b, tolerance):
    """The levels and planes that all the elements share."""
    levels = [base.OriginZ - ACCESS_DROP + i * STOREY_RISE for i in range(STOREY_COUNT)]
    access_z, offices_z, library_z = levels
    upper_library_z = library_z + SHELF_HEIGHT - LIBRARY_STEP_DEDUCTION

    # Leave out the access line. The stage level results from counting the rows down.
    incline_stations = _row_offsets()[:-LAST_GUIDE_CULL]
    stage_z = access_z - (len(incline_stations) - 1) * ROW_RISE
    stage = _shift_z(base, stage_z - base.OriginZ)
    side_a = rg.Plane(_shift_z(cross_axes[FIRST].From, stage_z - base.OriginZ), _unit(-axis_a.Direction), rg.Vector3d.ZAxis)
    side_b = rg.Plane(_shift_z(cross_axes[FIRST].To, stage_z - base.OriginZ), _unit(-axis_b.Direction), rg.Vector3d.ZAxis)
    mids = [_mid(line) for line in cross_axes]
    section = rg.Plane(mids[FIRST], mids[SECOND], mids[FIRST] + rg.Vector3d.ZAxis)
    ahead = section.XAxis
    row_low = _shift_z(mids[SECOND] + ahead * incline_stations[FIRST], stage_z - base.OriginZ)
    row_high = _shift_z(mids[SECOND] + ahead * incline_stations[-1], access_z - base.OriginZ)
    seating_incline = rg.Plane(row_low, row_high, row_low + _unit(cross_axes[FIRST].Direction))

    # Toilets and stairs: a strip between axis 3 and a parallel line, called axis 3 prime.
    access_axis = rg.LineCurve(cross_axes[SERVICE_AXIS_INDEX])
    service_guide = _offset(access_axis, SERVICES_OFFSET, base, tolerance)
    service_a = _cross(service_guide, rg.LineCurve(axis_a), tolerance)
    service_b = _cross(service_guide, rg.LineCurve(axis_b), tolerance)
    datum_loft = rg.Brep.CreateFromLoft([access_axis, rg.LineCurve(service_a, service_b)], rg.Point3d.Unset, rg.Point3d.Unset, rg.LoftType.Normal, False)
    if not datum_loft:
        raise ValueError('Could not build the access datum frame.')
    ok, access_frame = datum_loft[FIRST].Faces[FIRST].TryGetPlane(tolerance)
    if not ok:
        raise ValueError('The access datum guides were not coplanar.')
    access = _shift_z(access_frame, access_z - access_frame.OriginZ)
    office = _shift_z(access_frame, offices_z - access_frame.OriginZ)
    library = _shift_z(access_frame, library_z - access_frame.OriginZ)
    upper_library = _shift_z(access_frame, upper_library_z - access_frame.OriginZ)
    roof_clearance = _shift_z(library, LIBRARY_ROOF_CLEARANCE)
    roof_seed = _shift_z(base, ROOF_START_OFFSET)
    return [stage, access, office, library, section, side_a, side_b, seating_incline, upper_library, roof_clearance, roof_seed]


# ---------------------------------------------------------------------------
# STEP 0 - PLACE THE BUILDING
# A perpendicular from the house corner to the road gives the first line.
# From the road axis: half the road, the parking and the green strip.
# There starts side B. Then come the four cross axes, and the grid turns a
# little, because the building is wider at the stage than at the library.
# ---------------------------------------------------------------------------
def step_00_setting_out(point, road, tolerance):
    """Return the guides, the axes and the angle of the grid."""
    offset_plane = rg.Plane.WorldXY
    road_foot, _ = _closest(road, point)
    # Go from the road axis towards the house, strip by strip.
    sidewalk = road
    for distance in (-ROAD_WIDTH / ROAD_WIDTH_DIVISOR, -PARKING_WIDTH, -VERGE_WIDTH):
        sidewalk = _offset(sidewalk, distance, offset_plane, tolerance)
    b_zero, sidewalk_t = _closest(sidewalk, point)
    perpendicular = rg.Line(point, b_zero)
    stage_front_offset = _offset(sidewalk, -THEATER_RADIUS, offset_plane, tolerance)
    a_zero = _cross(rg.LineCurve(perpendicular), stage_front_offset, tolerance)

    outward = _unit(b_zero - a_zero)
    along_road = _unit(sidewalk.PointAtEnd - sidewalk.PointAtStart if sidewalk.IsLinear(tolerance) else sidewalk.TangentAt(sidewalk_t))
    first_mid = _mid(rg.Line(a_zero, b_zero)) - along_road * FIRST_BAY_OFFSET
    module_lines = []
    for i in range(AXIS_COUNT):
        center = first_mid - along_road * (i * BAY_SPACING)
        module_lines.append(rg.Line(center + outward * START_AXIS_RADIUS, center - outward * START_AXIS_RADIUS))
    last_mid = _mid(module_lines[-1])
    library_radius = LIBRARY_FRONTAGE / FRONTAGE_TO_RADIUS
    far_b = last_mid + outward * library_radius
    far_a = last_mid - outward * library_radius
    if library_radius > min(START_AXIS_RADIUS, END_AXIS_RADIUS) + tolerance:
        raise ValueError('The library frontage misses the finite last-module construction chord.')
    raw_b = rg.Line(far_b, b_zero)
    raw_a = rg.Line(far_a, a_zero)
    angle = rg.Vector3d.VectorAngle(along_road, raw_b.Direction)
    if not LIBRARY_FRONTAGE < THEATER_RADIUS:
        if not KEEP_REFLEX_CANDIDATE:
            raise ValueError('The library must be narrower than the stage.')
        from math import tau
        angle = tau - angle
    angle = round(angle, GH_PANEL_DECIMALS)
    rotation = rg.Transform.Rotation(angle, rg.Vector3d.ZAxis, b_zero)
    a_points, b_points = [], []
    for raw in module_lines:
        a = _cross(rg.LineCurve(raw_a), rg.LineCurve(raw), tolerance)
        b = _cross(rg.LineCurve(raw_b), rg.LineCurve(raw), tolerance)
        a.Transform(rotation)
        b.Transform(rotation)
        a_points.append(a)
        b_points.append(b)
    cross_axes = [rg.Line(a, b) for a, b in zip(a_points, b_points)]
    raw_a.Transform(rotation)
    raw_b.Transform(rotation)
    base = rg.Plane(_mid(cross_axes[FIRST]), _mid(cross_axes[SECOND]), b_points[FIRST])
    datums = _shared_datums(base, cross_axes, raw_a, raw_b, tolerance)
    sidewalk.Domain = rg.Interval(0.0, sidewalk.GetLength())
    geometry = [point, b_zero, a_zero, perpendicular, sidewalk, base] + datums + [road_foot, rg.Line(point, road_foot), rg.Line(b_zero, a_zero)]
    axis_curves = [rg.LineCurve(line) for line in [raw_a, raw_b] + cross_axes]
    for curve in axis_curves:
        curve.Domain = rg.Interval(0.0, 1.0)
    axis_geometry = axis_curves + a_points + b_points
    return geometry, axis_geometry, angle


def _at_level(curve, elevation):
    """A copy of a curve at another level."""
    copy = curve.DuplicateCurve()
    copy.Transform(rg.Transform.Translation(rg.Vector3d.ZAxis * (elevation - copy.PointAtStart.Z)))
    return copy


def _loft(profiles, loft_type):
    """A surface through several lines."""
    result = rg.Brep.CreateFromLoft(profiles, rg.Point3d.Unset, rg.Point3d.Unset, loft_type, False)
    if not result or len(result) != SINGLE_LOFT_BREP or not result[FIRST].IsValid:
        raise ValueError('The theater loft did not return one valid Brep.')
    return result[FIRST]


def _solid_slab(profiles, extrusion):
    """A solid: a surface through some lines, with thickness."""
    return _closed_extrusion(_loft(profiles, rg.LoftType.Normal).Faces[FIRST], extrusion)


def _closed_extrusion(face, extrusion):
    """Give thickness to a surface and check that the solid is closed."""
    start = face.PointAt(face.Domain(FIRST).T0, face.Domain(SECOND).T0)
    path = rg.LineCurve(start, start + extrusion)
    solid = face.CreateExtrusion(path, True)
    if solid is None or not solid.IsSolid or not solid.IsValid:
        raise ValueError('An architectural element could not be extruded as a valid closed solid.')
    if solid.SolidOrientation == rg.BrepSolidOrientation.Inward:
        solid.Flip()
    return solid


def _floor_slab(profiles):
    # The thickness always goes straight down, also when the floor slopes.
    return _solid_slab(profiles, -rg.Vector3d.ZAxis * SLAB_THICKNESS)


def _theater_profiles(guides, grid, tolerance):
    """The rows: arcs from side A to side B, with a shared center behind the stage."""
    axis_two = grid[FIRST_CROSS_AXIS + SECOND]
    center_axis_two = axis_two.PointAt(axis_two.Domain.ParameterAt(MID_PARAMETER))
    forward = guides[LONGITUDINAL_GUIDE].XAxis
    center = center_axis_two - forward * (SEAT_CENTER_CONTROL * SEAT_CENTER_FACTOR)
    plane = rg.Plane(center, rg.Vector3d.ZAxis)
    planar_arcs = []
    for offset in _row_offsets():
        middle = center_axis_two + forward * offset
        circle = rg.Circle(plane, center.DistanceTo(middle)).ToNurbsCurve()
        start = _cross(grid[FIRST], circle, tolerance)
        end = _cross(grid[SECOND], circle, tolerance)
        arc = rg.Arc(start, middle, end)
        if not arc.IsValid:
            raise ValueError('A theater row arc is invalid.')
        planar_arcs.append(rg.ArcCurve(arc))
    stage_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    access_z = guides[THEATER_ACCESS].OriginZ
    rows = planar_arcs[:-LAST_GUIDE_CULL]
    weave = []
    for index, row in enumerate(rows):
        level = stage_z + index * ROW_RISE
        weave.append(_at_level(row, level))
        if index < len(rows) - LAST_GUIDE_CULL:
            weave.append(_at_level(row, level + ROW_RISE))
    access_arc = _at_level(planar_arcs[-LAST_GUIDE_CULL], access_z)
    return planar_arcs, weave, access_arc


# ---------------------------------------------------------------------------
# STEP 1 - THE THEATER
# The stage slab, and the rows that go up from the stage to the access.
# ---------------------------------------------------------------------------
def step_01_theater(guides, grid, tolerance, angle_tolerance):
    """The stage slabs and the stepped seating."""
    planar_arcs, weave, _ = _theater_profiles(guides, grid, tolerance)
    stage_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    axis_one = _at_level(grid[FIRST_CROSS_AXIS], stage_z)
    axis_two = _at_level(grid[FIRST_CROSS_AXIS + SECOND], stage_z)
    first_row = _at_level(planar_arcs[FIRST], stage_z)
    stage = [_floor_slab([axis_one, axis_two]), _floor_slab([first_row, axis_two])]
    seating = _loft(weave, rg.LoftType.Straight)
    seating.Faces.SplitKinkyFaces(angle_tolerance, True)
    riser_count = len(weave) - (len(planar_arcs) - LAST_GUIDE_CULL)
    if seating.IsSolid or not seating.IsValid or seating.Faces.Count != riser_count + riser_count:
        raise ValueError('Expected valid open seating with one face per tread and riser.')
    # The first and the last row are used again by the slabs and the walls.
    seating_edges = (first_row, weave[-LAST_GUIDE_CULL])
    return stage, [seating], len(planar_arcs), len(weave), riser_count, seating_edges


def _station_line(grid, frame, station, elevation):
    """A line across the building, from side A to side B, at a given distance and level."""
    transverse = rg.Plane(frame.Origin + frame.XAxis * station, frame.XAxis)
    points = []
    for side in (grid[FIRST], grid[SECOND]):
        line = rg.Line(side.PointAtStart, side.PointAtEnd)
        ok, t = rg.Intersect.Intersection.LinePlane(line, transverse)
        if not ok:
            raise ValueError('A side axis did not meet the transverse station plane.')
        p = line.PointAt(t)
        points.append(rg.Point3d(p.X, p.Y, elevation))
    return rg.LineCurve(points[FIRST], points[SECOND])


# ---------------------------------------------------------------------------
# STEP 2 - THE VESTIBULE
# The slope of the seats continues: under the rows it is the slab, and beyond
# them it becomes the ceiling of the vestibule and the cantilever.
# ---------------------------------------------------------------------------
def step_02_vestibule(guides, grid, seating_edges):
    """The slab under the seats, the access floors, the ceiling and the cantilever."""
    frame = guides[LONGITUDINAL_GUIDE]
    incline = guides[SEATING_INCLINE_GUIDE]
    access_z = guides[THEATER_ACCESS].OriginZ
    lower_library_z = guides[LOWER_LIBRARY_GUIDE].OriginZ
    upper_library_z = guides[UPPER_LIBRARY_GUIDE].OriginZ
    bottom_row, top_row = seating_edges
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    axis_3_prime_s = axis_3_s + SERVICES_OFFSET
    entrance_s = axis_3_prime_s + VESTIBULE_DEPTH
    entrance_z = access_z - VESTIBULE_DEPTH * VESTIBULE_FLOOR_GRADE
    axis_3 = _station_line(grid, frame, axis_3_s, access_z)
    axis_3_prime = _station_line(grid, frame, axis_3_prime_s, access_z)
    entrance = _station_line(grid, frame, entrance_s, entrance_z)
    under_seating = _floor_slab([bottom_row, top_row])
    floors = [_floor_slab(profiles) for profiles in ([top_row, axis_3], [axis_3, axis_3_prime], [axis_3_prime, entrance])]

    # Where the plane of the seats reaches each level.
    incline_s = (incline.Origin - frame.Origin) * frame.XAxis
    run_component = incline.XAxis * frame.XAxis
    gradient = incline.XAxis.Z / run_component
    ceiling_start_z = incline.OriginZ + gradient * (axis_3_prime_s - incline_s)
    ceiling_end_s = incline_s + (lower_library_z - incline.OriginZ) / gradient
    cantilever_end_s = incline_s + (upper_library_z - incline.OriginZ) / gradient
    ceiling_start = _station_line(grid, frame, axis_3_prime_s, ceiling_start_z)
    ceiling_end = _station_line(grid, frame, ceiling_end_s, lower_library_z)
    cantilever_end = _station_line(grid, frame, cantilever_end_s, upper_library_z)
    normal = _unit(incline.ZAxis)
    if normal.Z < 0.0:
        normal = -normal
    if CEILING_SIDE not in (-1, 1):
        raise ValueError('CEILING_SIDE must be +1 or -1.')
    ceiling_extrusion = normal * (CEILING_THICKNESS * CEILING_SIDE)
    ceiling = _solid_slab([ceiling_start, ceiling_end], ceiling_extrusion)
    cantilever = _solid_slab([cantilever_end, ceiling_end], ceiling_extrusion)
    info = {'axis_3_prime': axis_3_prime_s, 'entrance_z': entrance_z, 'ceiling_start_z': ceiling_start_z,
            'ceiling_end_s': ceiling_end_s, 'cantilever_end_s': cantilever_end_s}
    return under_seating, floors + [ceiling, cantilever], info


def _step_03_frame(guides):
    """The long direction and the cross direction of the building."""
    longitudinal = guides[LONGITUDINAL_GUIDE]
    transverse = _unit(rg.Vector3d.CrossProduct(rg.Vector3d.ZAxis, longitudinal.XAxis))
    return longitudinal, transverse


def _local_point(frame, transverse, station, across, z):
    """A point given by its distance along the building, across it, and its level."""
    p = frame.Origin + frame.XAxis * station + transverse * across
    return rg.Point3d(p.X, p.Y, z)


def _closed_outline(corners):
    """A closed outline through some points."""
    return rg.PolylineCurve(list(corners) + [corners[FIRST]])


def _planar_solid(outlines, extrusion, tolerance):
    """A solid from a flat outline, with its openings."""
    pieces = rg.Brep.CreatePlanarBreps(outlines, tolerance)
    if pieces is None or len(pieces) != SINGLE_LOFT_BREP:
        raise ValueError('Expected one planar region with its opening preserved.')
    return _closed_extrusion(pieces[FIRST].Faces[FIRST], extrusion)


# ---------------------------------------------------------------------------
# STEP 3 - ACCESS, TOILETS, OFFICES AND STAIRS
# The wall in front of the access and the two groups of toilets.
# ---------------------------------------------------------------------------
def step_03_access_walls(guides, grid, tolerance):
    """The wall in front of the access and the walls of the toilets."""
    frame, transverse = _step_03_frame(guides)
    access_z = guides[THEATER_ACCESS].OriginZ
    clear_height = guides[OFFICE_GUIDE].OriginZ - access_z - SLAB_THICKNESS
    vertical = rg.Vector3d.ZAxis * clear_height
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    axis_3_prime_s = axis_3_s + SERVICES_OFFSET
    baffle_s = axis_3_s + ACCESS_WALL_SETBACK
    baffle_half = (ACCESS_DOOR_WIDTH + ACCESS_TRAP_EXTRA_WIDTH) / 2
    baffle_pts = [_local_point(frame, transverse, baffle_s, t, access_z) for t in (-baffle_half, baffle_half)]
    baffle_face = _loft([rg.LineCurve(p, p + vertical) for p in baffle_pts], rg.LoftType.Normal)
    baffle = _closed_extrusion(baffle_face.Faces[FIRST], frame.XAxis * WALL_THICKNESS)

    # Each group of toilets is a rectangle with walls to the inside.
    rear = _station_line(grid, frame, axis_3_prime_s, access_z)
    access_half = ACCESS_DOOR_WIDTH / 2
    side_a_across = (rear.PointAtStart - frame.Origin) * transverse
    side_b_across = (rear.PointAtEnd - frame.Origin) * transverse
    front_s = axis_3_prime_s - TOILET_DEPTH
    toilets = []
    for outer, inner in ((side_b_across - STAIR_ZONE_WIDTH, access_half),
                         (side_a_across + STAIR_ZONE_WIDTH, -access_half)):
        lo, hi = sorted((inner, outer))
        loops = []
        for inset in (0.0, WALL_THICKNESS):
            near, far = front_s + inset, axis_3_prime_s - inset
            left, right = lo + inset, hi - inset
            loops.append(_closed_outline([_local_point(frame, transverse, s, y, access_z)
                                          for s, y in ((near, left), (far, left), (far, right), (near, right))]))
        toilets.append(_planar_solid(loops, vertical, tolerance))
    return [baffle] + toilets


def _office_stair_base_rows(guides, grid):
    """The edges of the steps, seen in plan."""
    frame, transverse = _step_03_frame(guides)
    z = guides[THEATER_ACCESS].OriginZ
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    axis_3_prime_s = axis_3_s + SERVICES_OFFSET
    side = grid[FIRST]
    axis_3_prime_a = _station_line(grid, frame, axis_3_prime_s, z).PointAtStart
    inner_across = (axis_3_prime_a - frame.Origin) * transverse + STAIR_ZONE_WIDTH
    # Leave space for the shelves along side A.
    forward = _unit(side.PointAtEnd - side.PointAtStart)
    inset_dir = _unit(rg.Vector3d.CrossProduct(rg.Vector3d.ZAxis, forward))
    if inset_dir * transverse < 0.0:
        inset_dir = -inset_dir
    shift = inset_dir * SIDE_SHELF_WIDTH
    inset_side = rg.Line(side.PointAtStart + shift, side.PointAtEnd + shift)
    rows = []
    for index in range(OFFICE_STAIR_RISERS):
        station = axis_3_s + (OFFICE_STAIR_RISERS - 1 - index) * OFFICE_STAIR_TREAD
        inner = _local_point(frame, transverse, station, inner_across, z)
        ok, t = rg.Intersect.Intersection.LinePlane(inset_side, rg.Plane(inner, frame.XAxis))
        if not ok:
            raise ValueError('The inset side A axis did not meet a stair station.')
        outer = inset_side.PointAt(t)
        rows.append(rg.LineCurve(rg.Point3d(outer.X, outer.Y, z), inner))
    return rows


def step_03_office_slab(guides, grid, base_rows, tolerance):
    """The office floor, with the projection balcony and the opening for the stairs."""
    frame = guides[LONGITUDINAL_GUIDE]
    z = guides[OFFICE_GUIDE].OriginZ
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    balcony = _station_line(grid, frame, axis_3_s - PROJECTION_BALCONY, z)
    rear = _station_line(grid, frame, axis_3_s + SERVICES_OFFSET, z)
    outline = _closed_outline([balcony.PointAtStart, rear.PointAtStart, rear.PointAtEnd, balcony.PointAtEnd])
    bottom = _at_level(base_rows[FIRST], z)
    top = _at_level(base_rows[-1], z)
    opening = _closed_outline([bottom.PointAtStart, top.PointAtStart, top.PointAtEnd, bottom.PointAtEnd])
    return [_planar_solid([outline, opening], -rg.Vector3d.ZAxis * SLAB_THICKNESS, tolerance)]


def step_03_axis_a_stairs(guides, base_rows, angle_tolerance):
    """Two flights: from the access to the offices, and from there to the library."""
    access_z = guides[THEATER_ACCESS].OriginZ
    office_z = guides[OFFICE_GUIDE].OriginZ
    rise = (office_z - access_z) / OFFICE_STAIR_RISERS
    weave = []
    # Each step goes from one edge to the next, one riser higher.
    for index, (low, high) in enumerate(zip(base_rows[:-1], base_rows[1:])):
        z = access_z + (index + 1) * rise
        weave.extend((_at_level(low, z), _at_level(high, z)))
    treads = _loft(weave, rg.LoftType.Straight)
    treads.Faces.SplitKinkyFaces(angle_tolerance, True)
    riser = rg.Vector3d.ZAxis * rise
    last = rg.Surface.CreateExtrusion(weave[-1], riser).ToBrep()
    first = rg.Surface.CreateExtrusion(base_rows[FIRST], riser).ToBrep()
    flight = [last, treads, first]
    if any(not part.IsValid or part.IsSolid for part in flight):
        raise ValueError('Expected three valid open pieces for the Axis A stair flight.')
    upper = []
    for part in flight:
        copy = part.DuplicateBrep()
        copy.Translate(rg.Vector3d.ZAxis * (office_z - access_z))
        upper.append(copy)
    return flight + upper


def _translated_profile(profile, vector):
    """A copy of a curve, moved."""
    copy = profile.DuplicateCurve()
    copy.Translate(vector)
    return copy


def _profile_between(a, b):
    """A line between two points."""
    return rg.LineCurve(a, b)


def _outline_between(front, back):
    """A closed outline between two lines."""
    return _closed_outline([front.PointAtStart, back.PointAtStart, back.PointAtEnd, front.PointAtEnd])


def _side_forward(side, frame):
    """The direction of a side, from the stage to the library."""
    vector = _unit(side.PointAtEnd - side.PointAtStart)
    return vector if vector * frame.XAxis > 0.0 else -vector


# ---------------------------------------------------------------------------
# STEP 4 - THE LIBRARY
# Two floors over the theater. The step between them is a shelf less 0.70 m,
# so the low shelves are also the edge of the upper floor.
# ---------------------------------------------------------------------------
def step_04_library_floors(guides, grid, vestibule_info, office_stair_rows, tolerance):
    """The two floors, the beam between them and the side walkways."""
    frame, transverse = _step_03_frame(guides)
    forward = frame.XAxis
    vertical = rg.Vector3d.ZAxis
    lower_z = guides[LOWER_LIBRARY_GUIDE].OriginZ
    upper_z = guides[UPPER_LIBRARY_GUIDE].OriginZ
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    hinge_s = vestibule_info['ceiling_end_s'] - LIBRARY_UPPER_SETBACK
    upper_end_s = vestibule_info['cantilever_end_s'] - LIBRARY_NORTH_SETBACK
    axis_3 = _station_line(grid, frame, axis_3_s, lower_z)
    lower_front = _station_line(grid, frame, axis_3_s - LIBRARY_CONTROL_BAY, lower_z)
    ceiling_edge = _station_line(grid, frame, vestibule_info['ceiling_end_s'], lower_z)
    lower_back = _translated_profile(ceiling_edge, forward * (LIBRARY_BEAM_WIDTH - LIBRARY_UPPER_SETBACK))
    lower_hinge = _station_line(grid, frame, hinge_s, lower_z)
    void_front = _at_level(office_stair_rows[-1], lower_z)
    void_back = _at_level(office_stair_rows[FIRST], lower_z)
    lower = _planar_solid([_outline_between(lower_front, lower_back), _outline_between(void_front, void_back)],
                         -vertical * SLAB_THICKNESS, tolerance)
    beam = _solid_slab([lower_hinge, lower_back], vertical * (upper_z - lower_z - SLAB_THICKNESS))
    upper_hinge = _at_level(lower_hinge, upper_z)
    # The upper floor ends before the tip of the cantilever.
    cantilever_edge = _station_line(grid, frame, vestibule_info['cantilever_end_s'], upper_z)
    upper_back = _translated_profile(cantilever_edge, -forward * LIBRARY_NORTH_SETBACK)
    upper = _floor_slab([upper_hinge, upper_back])
    directions = [_side_forward(grid[i], frame) for i in (FIRST, SECOND)]
    pairs = [(upper_hinge.PointAtStart, transverse), (upper_hinge.PointAtEnd, -transverse)]
    landings, walks = [], []
    for direction, (outer, inward) in zip(directions, pairs):
        at_hinge = _profile_between(outer, outer + inward * LIBRARY_WALKWAY_WIDTH)
        at_stairs = _translated_profile(at_hinge, direction * LIBRARY_STAIR_SHIFT)
        walks.append(_solid_slab([at_hinge, at_stairs], -vertical * LIBRARY_WALKWAY_THICKNESS))
        landings.append(at_stairs)
    data = {'frame': frame, 'transverse': transverse, 'lower_z': lower_z, 'upper_z': upper_z,
            'axis_3': axis_3, 'hinge': upper_hinge, 'upper_end_s': upper_end_s, 'directions': directions,
            'landings': landings, 'cantilever_edge': cantilever_edge}
    return [lower, beam, upper] + walks, data


def step_04_library_stairs(data):
    """The steps between the two floors, on both sides."""
    lower_z, upper_z = data['lower_z'], data['upper_z']
    rise = (upper_z - lower_z) / LIBRARY_STAIR_RISERS
    tread_count = LIBRARY_STAIR_RISERS - 1
    pieces, first_outer_points = [], []
    for landing, direction in zip(data['landings'], data['directions']):
        for index in range(tread_count):
            z = lower_z + (index + 1) * rise
            back = _translated_profile(_at_level(landing, z), -direction * (tread_count - index) * LIBRARY_STAIR_TREAD)
            front = _translated_profile(back, direction * LIBRARY_STAIR_TREAD)
            pieces.append(_solid_slab([back, front], -rg.Vector3d.ZAxis * LIBRARY_STAIR_THICKNESS))
            if index == FIRST:
                first_outer_points.append(back.PointAtStart)
    return pieces, first_outer_points


def _shelf_profile(point, lower_z, upper_z):
    """A vertical line: the edge of a shelf."""
    return _profile_between(rg.Point3d(point.X, point.Y, upper_z), rg.Point3d(point.X, point.Y, lower_z))


def _library_roof_seed(guides, data):
    """The line of the roof: from the ground at axis 1 to 3.60 m over the library floor at axis 3."""
    frame = data['frame']
    seed_s = SERVICE_AXIS_INDEX * BAY_SPACING
    roof_start_z = guides[ROOF_SEED_GUIDE].OriginZ
    seed_start = _local_point(frame, data['transverse'], 0.0, 0.0, roof_start_z)
    seed_end = _local_point(frame, data['transverse'], seed_s, 0.0, data['lower_z'] + LIBRARY_ROOF_CLEARANCE)
    return rg.Line(seed_start, seed_end)


def _library_dintel_station(guides, data):
    """Where the top of the glass of the north window ends."""
    # The glass is perpendicular to the roof.
    frame = data['frame']
    cantilever_mid = data['cantilever_edge'].PointAtNormalizedLength(MID_PARAMETER)
    seed = _library_roof_seed(guides, data)
    towards_roof = _unit(seed.ClosestPoint(cantilever_mid, False) - cantilever_mid)
    dintel_s = data['upper_end_s'] - LIBRARY_SHELF_DEPTH + (towards_roof * frame.XAxis) * LIBRARY_DINTEL_GLASS
    dintel_z = data['upper_z'] + SHELF_HEIGHT + LIBRARY_DINTEL_SILL + towards_roof.Z * LIBRARY_DINTEL_GLASS
    return dintel_s, dintel_z


def step_04_library_shelves(guides, grid, data, first_tread_outer, angle_tolerance):
    """The shelves and the table."""
    frame, transverse = data['frame'], data['transverse']
    forward, vertical = frame.XAxis, rg.Vector3d.ZAxis
    lower_z, upper_z = data['lower_z'], data['upper_z']
    lower_top, upper_top = lower_z + SHELF_HEIGHT, upper_z + SHELF_HEIGHT
    a_dir, b_dir = data['directions']
    a_in = _unit(rg.Vector3d.CrossProduct(vertical, a_dir))
    b_in = _unit(rg.Vector3d.CrossProduct(b_dir, vertical))
    a_thick, b_thick = a_in * LIBRARY_SHELF_DEPTH, b_in * LIBRARY_SHELF_DEPTH
    toward_theater = -forward * LIBRARY_SHELF_DEPTH
    hinge = data['hinge']
    end_a = hinge.PointAtStart + transverse * LIBRARY_WALKWAY_WIDTH
    end_b = hinge.PointAtEnd - transverse * LIBRARY_WALKWAY_WIDTH
    north = _station_line(grid, frame, data['upper_end_s'], upper_z)
    control = data['axis_3']
    def shelf(points, base, top, thickness):
        return _solid_slab([_shelf_profile(p, base, top) for p in points], thickness)

    north_shelf = shelf([north.PointAtStart, north.PointAtEnd], upper_z, upper_top, toward_theater)
    back_shelf = shelf([end_a, end_b], lower_z, lower_top, toward_theater)
    a_reach = LIBRARY_LATERAL_EXTENSION + (LIBRARY_STAIR_RISERS - 1) * LIBRARY_STAIR_TREAD
    lateral_a = shelf([end_a, end_a - a_dir * a_reach], lower_z, lower_top, a_thick)
    b_reference = control.PointAtEnd + b_dir * LIBRARY_WALKWAY_WIDTH + b_in * LIBRARY_WALKWAY_WIDTH
    lateral_b = shelf([end_b, b_reference], lower_z, lower_top, b_thick)
    upper_a = shelf([data['landings'][FIRST].PointAtStart, north.PointAtStart], upper_z, upper_top, a_thick)
    control_start = control.PointAtNormalizedLength(1.0 / LIBRARY_CONTROL_DIVISIONS)
    control_shelf = shelf([control_start, control.PointAtEnd], lower_z, lower_top, toward_theater)

    # The shelves of side A follow the steps between the two floors.
    dintel_s, dintel_z = _library_dintel_station(guides, data)
    front_s = (control.PointAtStart - frame.Origin) * forward
    section_s = front_s + (dintel_s - front_s) * (upper_top - lower_top) / (dintel_z - lower_top)
    step_a = _station_line(grid, frame, section_s, lower_z).PointAtStart
    shared = _shelf_profile(step_a, lower_z, upper_top)
    low_stepped = _solid_slab([shared, _shelf_profile(control.PointAtStart, lower_z, lower_top)], a_thick)
    at_first_tread = _shelf_profile(first_tread_outer[FIRST], lower_z, upper_top)
    at_landing = _shelf_profile(data['landings'][FIRST].PointAtStart, upper_z, upper_top)
    stepped_face = _loft([shared, at_first_tread, at_landing], rg.LoftType.Straight).Faces[FIRST]
    high_stepped = _closed_extrusion(stepped_face, a_thick)
    high_stepped.Faces.SplitKinkyFaces(angle_tolerance, True)

    table_front = _at_level(_profile_between(end_a, end_b), lower_top)
    table_front = _translated_profile(table_front, toward_theater)
    table_back = _translated_profile(table_front, forward * LIBRARY_TABLE_DEPTH)
    table = _solid_slab([table_front, table_back], vertical * LIBRARY_TABLE_THICKNESS)
    return [('side A, low', lateral_a), ('between the two floors', back_shelf), ('side B, low', lateral_b),
            ('front, on axis 3', control_shelf), ('north end', north_shelf),
            ('side A, upper floor', upper_a), ('side A, along the steps', high_stepped),
            ('side A, before the steps', low_stepped), ('table', table)]


# ---------------------------------------------------------------------------
# STEP 5 - THE ROOFS AND THE NORTH FACADE
# The theater roof is a terrace: a lower part that rises from the ground, and
# an upper part that arrives at the library floor.
# ---------------------------------------------------------------------------
def step_05_theater_roof(guides, grid, library, tol):
    """The lower and the upper part of the terrace, with the arrival of the ramp."""
    frame, across = library['frame'], library['transverse']
    a_dir = library['directions'][FIRST]
    axis_2_s = BAY_SPACING
    axis_3_s = SERVICE_AXIS_INDEX * BAY_SPACING
    tower_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ + THEATER_TOWER_HEIGHT
    lower_z = library['lower_z']
    upper_grade = (lower_z - tower_z) / (axis_3_s - THEATER_TOWER_STATION)
    upper_z = lambda s: tower_z + upper_grade * (s - THEATER_TOWER_STATION)
    axis_2_z = upper_z(axis_2_s)
    roof_start_z = guides[ROOF_SEED_GUIDE].OriginZ
    lower_grade = (axis_2_z - roof_start_z) / axis_2_s
    tower_lower_z = roof_start_z + THEATER_TOWER_STATION * lower_grade
    first = _station_line(grid, frame, 0.0, roof_start_z)
    second = _station_line(grid, frame, axis_2_s, axis_2_z)
    third = library['axis_3']
    tower_lower = _station_line(grid, frame, THEATER_TOWER_STATION, tower_lower_z)
    tower_upper = _station_line(grid, frame, THEATER_TOWER_STATION, tower_z)
    tower_half = THEATER_TOWER_FRONTAGE / 2
    tower_below_b = _local_point(frame, across, THEATER_TOWER_STATION, tower_half, tower_lower_z)
    tower_top_a = _local_point(frame, across, THEATER_TOWER_STATION, -tower_half, tower_z)
    tower_top_b = _local_point(frame, across, THEATER_TOWER_STATION, tower_half, tower_z)
    axis_2_b_inner = second.PointAtEnd - across * THEATER_SIDE_CIRCULATION
    lower_outline = _closed_outline([first.PointAtStart, tower_lower.PointAtStart, tower_below_b,
                                     axis_2_b_inner, second.PointAtEnd, first.PointAtEnd])

    # The second run of the ramp goes up until it meets the roof.
    axis_3_prime_s = axis_3_s + SERVICES_OFFSET
    office_z = guides[OFFICE_GUIDE].OriginZ
    a_at_offices = _station_line(grid, frame, axis_3_prime_s, office_z).PointAtStart
    apron_width = RAMP_CLEAR_WIDTH + RAMP_SIDE_WALL
    ramp_start = a_at_offices - a_dir * RAMP_CLEAR_WIDTH - across * apron_width
    ramp_run = -a_dir + rg.Vector3d.ZAxis * RAMP_LANDING_GRADE
    roof_plane = rg.Plane(tower_top_a, tower_top_b, third.PointAtEnd)
    ok, t = rg.Intersect.Intersection.LinePlane(rg.Line(ramp_start, ramp_start + ramp_run), roof_plane)
    if not ok:
        raise ValueError('The ramp landing did not meet the theater roof plane.')
    landing_outer = ramp_start + ramp_run * t
    landing_inner = landing_outer + across * apron_width
    tower_apron = tower_upper.PointAtStart - across * apron_width
    upper_outline = _closed_outline([third.PointAtStart, third.PointAtEnd, second.PointAtEnd, axis_2_b_inner,
                                     tower_top_b, tower_top_a, tower_apron, landing_outer, landing_inner, second.PointAtStart])
    downward = -rg.Vector3d.ZAxis * SLAB_THICKNESS
    edges = {'first': first, 'tower_lower': tower_lower, 'tower_top_b': tower_top_b,
             'tower_apron': tower_apron, 'axis_2_b_inner': axis_2_b_inner,
             'landing_inner': landing_inner, 'upper_plane': roof_plane,
             'ramp_start': ramp_start, 'landing_outer': landing_outer}
    return [_planar_solid([lower_outline], downward, tol), _planar_solid([upper_outline], downward, tol)], edges


def _center(profile):
    """The middle of a curve."""
    return profile.PointAtNormalizedLength(MID_PARAMETER)


def _at_station_from_point(point, frame):
    """Distance of a point from axis 1."""
    return (point - frame.Origin) * frame.XAxis


def step_05_library_roof(guides, grid, library):
    """The library roof, its eave and its ceilings."""
    frame, across = library['frame'], library['transverse']
    seed = _library_roof_seed(guides, library)
    axis = _unit(seed.Direction)
    lower_z, upper_z = library['lower_z'], library['upper_z']
    cantilever_edge = library['cantilever_edge']
    # The roof ends at the perpendicular from the tip of the cantilever.
    roof_end = seed.ClosestPoint(_center(cantilever_edge), False)
    roof_end_edge = _station_line(grid, frame, _at_station_from_point(roof_end, frame), roof_end.Z)
    eave_z = lower_z + LIBRARY_EAVE_CLEARANCE
    eave = seed.From + axis * ((eave_z - seed.From.Z) / axis.Z)
    eave_top = _station_line(grid, frame, _at_station_from_point(eave, frame), eave_z)
    eave_under = _at_level(eave_top, lower_z + SHELF_HEIGHT)
    inside_start = _at_level(library['axis_3'], lower_z + SHELF_HEIGHT)
    lintel_s, lintel_z = _library_dintel_station(guides, library)
    lintel = _station_line(grid, frame, lintel_s, lintel_z)
    pieces = [_loft(profiles, rg.LoftType.Normal) for profiles in
              ([eave_top, roof_end_edge], [eave_top, eave_under], [eave_under, inside_start], [inside_start, lintel])]
    return pieces, {'roof_end': roof_end_edge, 'lintel': lintel, 'roof_plane': rg.Plane(seed.From, axis, across)}


def _interpolated_section(bottom, top, z):
    """A line between two edges, at a given level."""
    b, e = bottom.PointAtStart, top.PointAtStart
    t = (z - b.Z) / (e.Z - b.Z)
    a = b + (e - b) * t
    b, e = bottom.PointAtEnd, top.PointAtEnd
    return _profile_between(a, b + (e - b) * t)


def step_05_north_facade(guides, grid, library, roof_edges, tol, angle_tol):
    """The window at the north end, its sill and its walls."""
    frame = library['frame']
    forward, vertical = frame.XAxis, rg.Vector3d.ZAxis
    roof_end, lintel = roof_edges['roof_end'], roof_edges['lintel']
    # This band always goes down. It does not depend on CEILING_SIDE.
    normal = _unit(guides[SEATING_INCLINE_GUIDE].ZAxis)
    if normal.Z > 0.0:
        normal = -normal
    roof_drop = _translated_profile(roof_end, normal * NORTH_FRONT_DROP)
    front = _loft([roof_end, roof_drop, lintel], rg.LoftType.Straight)
    front.Faces.SplitKinkyFaces(angle_tol, True)

    sill_z = library['upper_z'] + SHELF_HEIGHT
    north_shelf = _station_line(grid, frame, library['upper_end_s'], sill_z)
    inside_bottom = _translated_profile(north_shelf, -forward * LIBRARY_SHELF_DEPTH)
    inside_top = _translated_profile(inside_bottom, vertical * LIBRARY_DINTEL_SILL)
    glass_top = _translated_profile(inside_top, _center(lintel) - _center(inside_top))
    glazing = _loft([inside_top, glass_top], rg.LoftType.Normal)
    cantilever = library['cantilever_edge']
    outside_bottom = _interpolated_section(cantilever, roof_end, sill_z)
    outside_top = _interpolated_section(cantilever, roof_end, sill_z + LIBRARY_DINTEL_SILL)
    sill_skin = _loft([_outline_between(inside_top, outside_top), _outline_between(inside_bottom, outside_bottom)], rg.LoftType.Normal)
    sill = sill_skin.CapPlanarHoles(tol)
    if sill is not None:
        sill.Faces.SplitKinkyFaces(angle_tol, True)
    if sill is None or not sill.IsSolid or not sill.IsValid:
        raise ValueError('Could not close the sill of the north window.')
    if sill.SolidOrientation == rg.BrepSolidOrientation.Inward:
        sill.Flip()
    glass_line = rg.Line(_center(inside_top), _center(glass_top))
    ok, t = rg.Intersect.Intersection.LinePlane(glass_line, roof_edges['roof_plane'])
    if not ok:
        raise ValueError('The window plane did not meet the library roof.')
    interior_top = _translated_profile(glass_top, glass_line.PointAt(t) - _center(glass_top))
    wall_vec = -forward * NORTH_WALL_THICKNESS
    interior = _solid_slab([glass_top, interior_top], wall_vec)
    parapet = _solid_slab([cantilever, outside_bottom], wall_vec)
    return [front, glazing, sill, interior, parapet]


# ---------------------------------------------------------------------------
# STEP 6 - THE RAMP, THE SIDE WALLS AND THE STAGE TOWER
# The ramp goes up along side A, on the side of the house: first run, landing
# at the level of the offices, and second run to the roof of the theater.
# ---------------------------------------------------------------------------
def step_06_exterior_ramp(guides, grid, library, roof_edges, seating_edges, tol):
    """The two runs, the landing and the surfaces beside them."""
    frame, across = library['frame'], library['transverse']
    z0 = guides[ROOF_SEED_GUIDE].OriginZ
    office_z = guides[OFFICE_GUIDE].OriginZ
    axis_3_prime_s = SERVICE_AXIS_INDEX * BAY_SPACING + SERVICES_OFFSET
    a_at_offices = _station_line(grid, frame, axis_3_prime_s, office_z).PointAtStart
    a_forward = library['directions'][FIRST]
    a_return = a_at_offices - a_forward * RAMP_CLEAR_WIDTH
    apron_width = RAMP_CLEAR_WIDTH + RAMP_SIDE_WALL
    landing_width = RAMP_RETURN_RUN_COUNT * RAMP_CLEAR_WIDTH + RAMP_SIDE_WALL
    run_start_inner = roof_edges['first'].PointAtStart - across * apron_width
    join_outer = roof_edges['ramp_start'] - across * RAMP_CLEAR_WIDTH
    run1 = _floor_slab([_profile_between(run_start_inner, run_start_inner - across * RAMP_CLEAR_WIDTH),
                        _profile_between(roof_edges['ramp_start'], join_outer)])
    landing = _floor_slab([_profile_between(a_at_offices, a_at_offices - across * landing_width),
                           _profile_between(a_return, a_return - across * landing_width)])
    start_return, end_return = roof_edges['ramp_start'], roof_edges['landing_outer']
    run2 = _floor_slab([_profile_between(start_return, start_return + across * RAMP_CLEAR_WIDTH),
                        _profile_between(end_return, end_return + across * RAMP_CLEAR_WIDTH)])
    run1_s = _at_station_from_point(join_outer, frame)
    run1_grade = (office_z - z0) / run1_s
    def under_run1(p):
        return rg.Point3d(p.X, p.Y, z0 + _at_station_from_point(p, frame) * run1_grade)
    wall_triangle = rg.Brep.CreateFromCornerPoints(end_return, start_return, under_run1(end_return), tol)
    tower = roof_edges['tower_apron']
    wall_near_tower = _loft([_profile_between(tower, under_run1(tower)),
                             _profile_between(end_return, under_run1(end_return))], rg.LoftType.Normal)
    last_row = seating_edges[SECOND].PointAtStart
    wall_end_low = last_row - across * landing_width
    wall_end_high = under_run1(wall_end_low)
    ramp_wall_back = a_at_offices - across * landing_width
    wall_back_low = rg.Point3d(ramp_wall_back.X, ramp_wall_back.Y, last_row.Z)
    # The surface beside the landing, down to the access level.
    wall_join_low = rg.Point3d(join_outer.X, join_outer.Y, last_row.Z)
    wall_far = _loft([_profile_between(wall_back_low, ramp_wall_back),
                     _profile_between(wall_join_low, join_outer),
                     _profile_between(wall_end_low, wall_end_high)], rg.LoftType.Normal)
    return [run1, landing, run2], [wall_triangle, wall_near_tower, wall_far], landing_width


def step_06_ramp_facades(guides, grid, library, theater_edges, seating_edges, landing_width, tol):
    """The side walls of the ramp, the entrance slab and the ramp to the theater access."""
    frame, across = library['frame'], library['transverse']
    axis_one = 0.0
    axis_one_prime = THEATER_TOWER_STATION
    axis_three_prime = SERVICE_AXIS_INDEX * BAY_SPACING + SERVICES_OFFSET
    z0 = guides[ROOF_SEED_GUIDE].OriginZ
    access_z = guides[THEATER_ACCESS].OriginZ
    stage_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    join = theater_edges['ramp_start']
    join_s = _at_station_from_point(join, frame)
    return_end_s = _at_station_from_point(theater_edges['landing_outer'], frame)
    stage_end_s = _at_station_from_point(seating_edges[FIRST].PointAtStart, frame)
    last_row_s = _at_station_from_point(seating_edges[SECOND].PointAtStart, frame)
    end_s = axis_three_prime - RAMP_FACADE_END_SETBACK
    shared_offset = RAMP_CLEAR_WIDTH + RAMP_SIDE_WALL
    run_one_grade = (join.Z - z0) / (join_s - axis_one)
    entrance_z = z0 + (axis_one_prime - axis_one) * run_one_grade
    tower_parapet_z = theater_edges['tower_apron'].Z + RAMP_PARAPET_HEIGHT

    def at(s, offset, z):
        return _station_line(grid, frame, s, z).PointAtStart - across * offset

    def outline(offset, stations_and_levels):
        return _closed_outline([at(s, offset, z) for s, z in stations_and_levels])

    # The walls get their thickness outwards, away from the building.
    outward = _unit(rg.Vector3d.CrossProduct(library['directions'][FIRST], rg.Vector3d.ZAxis))
    wall_vector = outward * RAMP_FACADE_THICKNESS
    down = -rg.Vector3d.ZAxis * SLAB_THICKNESS
    outer = outline(landing_width, [
        (axis_one, stage_z - SLAB_THICKNESS), (axis_one, z0), (join_s, join.Z),
        (end_s, join.Z), (end_s, access_z - SLAB_THICKNESS),
        (last_row_s, access_z - SLAB_THICKNESS), (stage_end_s, stage_z - SLAB_THICKNESS)])
    separator = outline(shared_offset, [
        (join_s, join.Z), (join_s, join.Z + RAMP_PARAPET_HEIGHT),
        (return_end_s, tower_parapet_z), (axis_one_prime, tower_parapet_z),
        (axis_one_prime, entrance_z)])
    entrance_section = [at(axis_one_prime, offset, entrance_z)
                        for offset in (shared_offset, RAMP_SIDE_WALL)]
    entrance = _closed_outline([
        at(axis_one, shared_offset, z0), at(axis_one, RAMP_SIDE_WALL, z0),
        entrance_section[SECOND], entrance_section[FIRST]])
    access = _closed_outline([
        entrance_section[FIRST], entrance_section[SECOND], at(last_row_s, RAMP_SIDE_WALL, access_z),
        at(last_row_s, shared_offset - RAMP_FACADE_END_SETBACK, access_z)])
    return ([_planar_solid([outer], wall_vector, tol), _planar_solid([separator], wall_vector, tol)],
            [_planar_solid([entrance], down, tol), _planar_solid([access], down, tol)])


def step_06_under_ramp_floor(guides, grid, library, seating_edges, landing_width):
    """The floor under the ramp: at the stage, sloping beside the seats, and at the access."""
    frame, across = library['frame'], library['transverse']
    stage_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    access_z = guides[THEATER_ACCESS].OriginZ
    stage_end, last_row = (seating_edges[i].PointAtStart for i in (FIRST, SECOND))
    axis_three_prime = SERVICE_AXIS_INDEX * BAY_SPACING + SERVICES_OFFSET
    # Each slab starts where the one before ends.
    axis_one_a = _station_line(grid, frame, 0.0, stage_z).PointAtStart
    axis_three_prime_a = _station_line(grid, frame, axis_three_prime, access_z).PointAtStart
    rows = [_profile_between(a, a - across * landing_width)
            for a in (axis_one_a, stage_end, last_row, axis_three_prime_a)]
    return [_floor_slab([a, b]) for a, b in zip(rows, rows[1:])]


def step_06_side_walls(guides, grid, library, roof_edges, theater_edges, seating_edges, landing_width, tol):
    """The long side walls and the retaining walls."""
    frame, across = library['frame'], library['transverse']
    forward = frame.XAxis
    vertical = rg.Vector3d.ZAxis
    first = theater_edges['first']
    stage_z = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    access_z = guides[THEATER_ACCESS].OriginZ
    last_s = _at_station_from_point(_center(seating_edges[SECOND]), frame)
    last_centerline_section = _station_line(grid, frame, last_s, access_z)
    cap_end = library['cantilever_edge']
    roof_end = roof_edges['roof_end']
    upper, lower = [], []
    for side, at in ((FIRST, lambda c: c.PointAtStart), (SECOND, lambda c: c.PointAtEnd)):
        d = library['directions'][side]
        outward = rg.Vector3d.CrossProduct(d, vertical) if side == FIRST else rg.Vector3d.CrossProduct(vertical, d)
        wall_vec = _unit(outward) * SIDE_WALL_THICKNESS
        upper_outline = _closed_outline([at(first), at(last_centerline_section), at(cap_end), at(roof_end)])
        upper.append(_planar_solid([upper_outline], wall_vec, tol))
        deck_start = at(first)
        below_deck = rg.Point3d(deck_start.X, deck_start.Y, stage_z)
        lower_outline = _closed_outline([deck_start, below_deck, at(seating_edges[FIRST]), at(seating_edges[SECOND])])
        lower.append(_planar_solid([lower_outline], wall_vec, tol))
    drop = vertical * (first.PointAtStart.Z - stage_z)
    first_a, first_b = first.PointAtStart, first.PointAtEnd
    retaining_outside = first_a - across * landing_width
    cross_thick = forward * SIDE_WALL_THICKNESS
    retaining_extension = _solid_slab([_profile_between(first_a - drop, first_a),
                                       _profile_between(retaining_outside - drop, retaining_outside)], cross_thick)
    retaining_axis1 = _solid_slab([_profile_between(first_a - drop, first_a),
                                   _profile_between(first_b - drop, first_b)], cross_thick)
    return [[upper[FIRST]], [upper[SECOND], lower[SECOND]], [retaining_extension], [retaining_axis1], [lower[FIRST]]]


def step_06_stage_tower(library, theater_edges, library_roof_edges, tol):
    """The front wall and the two sides of the low stage tower."""
    vertical = rg.Vector3d.ZAxis
    bottom_a = theater_edges['tower_lower'].PointAtStart
    top_b = theater_edges['tower_top_b']
    delta = vertical * (top_b.Z - bottom_a.Z)
    bottom_b = top_b - delta
    top_a = bottom_a + delta
    facade = _solid_slab([_profile_between(bottom_a, bottom_b), _profile_between(top_a, top_b)],
                         library['frame'].XAxis * STAGE_TOWER_WALL_THICKNESS)
    side_b = rg.Brep.CreateFromCornerPoints(bottom_b, top_b, theater_edges['axis_2_b_inner'], tol)

    # Side A, beside the ramp: a wall closes the triangle between the inclined top
    # of the long side wall and the terrace. It stands on that wall, in the same plane.
    wall_top = rg.Line(theater_edges['first'].PointAtStart, library_roof_edges['roof_end'].PointAtStart)
    start_s, end_s = (_at_station_from_point(p, library['frame']) for p in (wall_top.From, wall_top.To))
    tower_s = _at_station_from_point(bottom_a, library['frame'])
    low = wall_top.PointAt((tower_s - start_s) / (end_s - start_s))
    ok, t = rg.Intersect.Intersection.LinePlane(wall_top, theater_edges['upper_plane'])
    if not ok:
        raise ValueError('The side wall did not meet the terrace.')
    landing = theater_edges['landing_inner']
    # Up to the arrival of the ramp the wall stays under the terrace slab; after it, it covers the edge of the slab.
    slab = vertical * SLAB_THICKNESS
    outline = _closed_outline([low, top_a - slab, landing - slab, landing, wall_top.PointAt(t)])
    outward = _unit(rg.Vector3d.CrossProduct(library['directions'][FIRST], vertical))
    side_a = _planar_solid([outline], outward * SIDE_WALL_THICKNESS, tol)
    return [facade, side_b, side_a]


def _seat_aisle_section(row, inner_side, setback, tol):
    """The front edge of an aisle step: an arc parallel to its row."""
    ok, arc = row.TryGetArc(tol)
    if not ok:
        raise ValueError('A row of seats is not an arc.')
    center, radius = arc.Center, arc.Radius - setback
    circle = rg.Circle(rg.Plane(center, rg.Vector3d.ZAxis), radius)
    inner = _cross(inner_side, circle.ToNurbsCurve(), tol)
    outer = center + _unit(row.PointAtStart - center) * radius
    mid = center + _unit(_unit(inner - center) + _unit(outer - center)) * radius
    return rg.ArcCurve(rg.Arc(inner, mid, outer))


def step_06_seating_aisles(guides, grid, library, tol):
    """The steps of the two side aisles."""
    frame, transverse = library['frame'], library['transverse']
    arcs, _, _ = _theater_profiles(guides, grid, tol)
    tread_rows = arcs[:-(LAST_GUIDE_CULL + 1)]
    # In 2012 the last pair of steps used the row before, so it is longer.
    adjusted_rows = tread_rows[:-LAST_GUIDE_CULL] if LAST_AISLE_STEPS_AS_2012 else tread_rows
    inner_axis = grid[FIRST].DuplicateCurve()
    inner_axis.Translate(transverse * THEATER_SIDE_CIRCULATION)
    depth = ROW_DEPTH / AISLE_TREAD_DIVISOR
    rise = ROW_RISE / AISLE_RISE_DIVISOR
    z0 = guides[THEATER_ARCHITECTURAL_STAGE].OriginZ
    lift = rg.Vector3d.ZAxis * rise
    aisle = []
    for part_index, depth_scale in enumerate((AISLE_TREAD_DIVISOR - 1, 1)):
        for i, raw in enumerate(tread_rows):
            front_src = adjusted_rows[min(i, len(adjusted_rows) - 1)]
            z = z0 + i * ROW_RISE + part_index * rise
            front = _at_level(_seat_aisle_section(front_src, inner_axis, depth * depth_scale, tol), z)
            back = _at_level(_seat_aisle_section(raw, inner_axis, 0.0, tol), z)
            aisle.append(_solid_slab([front, back], lift))
    mirror = rg.Transform.Mirror(frame)
    other_side = []
    for part in aisle:
        other = part.DuplicateBrep()
        other.Transform(mirror)
        if other.SolidOrientation == rg.BrepSolidOrientation.Inward:
            other.Flip()
        other_side.append(other)
    return aisle + other_side


def _output_branches(branches):
    """Put lists of pieces in the branches {0}, {1}, {2}... of an output."""
    tree = DataTree[object]()
    for i, pieces in enumerate(branches):
        path = GH_Path(i)
        tree.EnsurePath(path)
        for piece in pieces:
            tree.Add(piece, path)
    return tree


# ---------------------------------------------------------------------------
# INSTRUCTIONS INSIDE GRASSHOPPER
# Connect a Panel to the output "out" to read them. They say which inputs and
# outputs are still missing.
# ---------------------------------------------------------------------------
INPUT_NAMES = ('house_corner', 'road_axis')
OUTPUT_NAMES = ('report', 'setting_out', 'axes', 'theater_stage', 'theater_seating', 'vestibule', 'offices', 'walls',
                'stairs', 'library_floors', 'library_shelves', 'roof', 'north_facade', 'library_glass', 'ramp',
                'stage_tower')


def _parameter_names(params):
    """All the names of the inputs or the outputs of this component."""
    return [{str(n) for n in (getattr(p, 'NickName', None), getattr(p, 'Name', None),
                              getattr(p, 'VariableName', None)) if n} for p in params]


def _print_instructions():
    """Print the title and how to complete the component."""
    print('PARQUE CULTURAL OTRAPARTE - 2012 preliminary design')
    print('Design logic: Andrés Obregón L., 2012. Python version: 2026.')
    try:
        inputs = _parameter_names(ghenv.Component.Params.Input)
        outputs = _parameter_names(ghenv.Component.Params.Output)
    except Exception:
        # The names cannot be read here. The full list is at the top of the script.
        print('The names of the inputs and outputs are at the top of the script.')
        return
    missing_in = [name for name in INPUT_NAMES if not any(name in names for names in inputs)]
    missing_out = [name for name in OUTPUT_NAMES if not any(name in names for names in outputs)]
    if not missing_in and not missing_out:
        print('Ready: the component is complete.')
        return
    print('')
    print('HOW TO COMPLETE THIS COMPONENT')
    print('1. Zoom in until you see the + and - signs on both sides.')
    print('2. Add the inputs and outputs that are missing.')
    print('3. Right-click each one and write its name exactly as in the list below.')
    print('4. The inputs x and y and the output a are not used. You can rename or remove them.')
    if missing_in:
        print('')
        print('INPUTS MISSING')
        for name in missing_in:
            print('   ' + name)
        print('   (Without them, the building appears in its original place.)')
    if missing_out:
        print('')
        print('OUTPUTS MISSING')
        for name in missing_out:
            print('   ' + name)


# ---------------------------------------------------------------------------
# BUILD EVERYTHING, FROM THE GROUND TO THE TOP
# If a step fails, the outputs of the next steps stay empty and the report
# says why.
# ---------------------------------------------------------------------------
_print_instructions()

setting_out, axes = [], []
theater_stage, theater_seating, vestibule, offices = [], [], [], []
library_glass = []
library_floors, walls, ramp, stage_tower = [], [], [], []
roof = DataTree[object]()
north_facade = DataTree[object]()
library_shelves = DataTree[object]()
stairs = DataTree[object]()
stairs.EnsurePath(GH_Path(OFFICE_STAIRS_PATH))
stairs.EnsurePath(GH_Path(LIBRARY_STAIRS_PATH))

# If the component has no input with this name, treat it as not connected.
try:
    house_value = house_corner
except NameError:
    house_value = None
try:
    road_value = road_axis
except NameError:
    road_value = None

notes = ['PARQUE CULTURAL OTRAPARTE - preliminary design of 2012']
try:
    model_doc = Rhino.RhinoDoc.ActiveDoc
    if model_doc is None or model_doc.ModelUnitSystem != Rhino.UnitSystem.Meters:
        raise ValueError('Change the units of the Rhino document to metres and recompute.')
    house_value, house_note = _or_default(house_value, 'house_corner', rg.Point3d(*DEFAULT_HOUSE_CORNER))
    road_value, road_note = _or_default(road_value, 'road_axis',
                                        rg.Line(*(rg.Point3d(*end) for end in DEFAULT_ROAD_AXIS)))
    notes.extend([house_note, road_note])
    house, road = _resolve_inputs(house_value, road_value)
    _check_place(house, road, model_doc.ModelAbsoluteTolerance)

    # Step 0: place
    setting_out, axes, rotation_angle = step_00_setting_out(house, road, model_doc.ModelAbsoluteTolerance)
    notes.append('From the house corner to the road axis: {:.2f} m.'.format(house.DistanceTo(setting_out[-3])))
    notes.append('Levels: ground {:+.2f}, stage {:+.2f}, access {:+.2f}, offices {:+.2f}, library {:+.2f} and {:+.2f} m.'.format(
        *(setting_out[i].OriginZ for i in (5, 6, 7, 8, 9, 14))))

    # Step 1: theater
    theater_stage, theater_seating, arc_count, profile_count, risers, seating_edges = step_01_theater(
        setting_out, axes, model_doc.ModelAbsoluteTolerance, model_doc.ModelAngleToleranceRadians
    )
    notes.append('Theater: {} steps of {:.2f} x {:.2f} m.'.format(risers, ROW_DEPTH, ROW_RISE))

    # Step 2: vestibule
    support, vestibule, vestibule_info = step_02_vestibule(setting_out, axes, seating_edges)
    theater_seating.append(support)
    notes.append('Tip of the cantilever: {:.2f} m from axis 1.'.format(vestibule_info['cantilever_end_s']))

    # Step 3: access, toilets, offices and stairs
    tol = model_doc.ModelAbsoluteTolerance
    stair_rows = _office_stair_base_rows(setting_out, axes)
    walls = step_03_access_walls(setting_out, axes, tol)
    offices = step_03_office_slab(setting_out, axes, stair_rows, tol)
    axis_a = step_03_axis_a_stairs(setting_out, stair_rows, model_doc.ModelAngleToleranceRadians)
    for part in axis_a:
        stairs.Add(part, GH_Path(OFFICE_STAIRS_PATH))
    notes.append('Stairs: {} risers in each flight.'.format(OFFICE_STAIR_RISERS))

    # Step 4: library
    library_floors, library_data = step_04_library_floors(setting_out, axes, vestibule_info, stair_rows, tol)
    library_treads, first_tread_outer = step_04_library_stairs(library_data)
    for tread in library_treads:
        stairs.Add(tread, GH_Path(LIBRARY_STAIRS_PATH))
    shelves = step_04_library_shelves(setting_out, axes, library_data, first_tread_outer, model_doc.ModelAngleToleranceRadians)
    for branch, (name, piece) in enumerate(shelves):
        library_shelves.Add(piece, GH_Path(branch))
        notes.append('library_shelves {{{}}}: {}'.format(branch, name))

    # Step 5: roofs and north facade
    theater_roof, theater_edges = step_05_theater_roof(setting_out, axes, library_data, tol)
    library_roof, roof_edges = step_05_library_roof(setting_out, axes, library_data)
    for branch, pieces in enumerate((theater_roof, library_roof)):
        for piece in pieces:
            roof.Add(piece, GH_Path(branch))
    front, glazing, sill, interior, parapet = step_05_north_facade(
        setting_out, axes, library_data, roof_edges, tol, model_doc.ModelAngleToleranceRadians)
    library_glass.append(glazing)
    for branch, piece in enumerate((front, sill, interior, parapet)):
        north_facade.Add(piece, GH_Path(branch))

    # Step 6: ramp, side walls, stage tower and aisles
    ramp_slabs, ramp_surfaces, ramp_landing_width = step_06_exterior_ramp(setting_out, axes, library_data, theater_edges, seating_edges, tol)
    additional_walls = step_06_side_walls(setting_out, axes, library_data, roof_edges, theater_edges, seating_edges, ramp_landing_width, tol)
    stage_tower = step_06_stage_tower(library_data, theater_edges, roof_edges, tol)
    aisles = step_06_seating_aisles(setting_out, axes, library_data, tol)
    ramp_facades, ramp_access = step_06_ramp_facades(setting_out, axes, library_data, theater_edges, seating_edges, ramp_landing_width, tol)
    under_ramp = step_06_under_ramp_floor(setting_out, axes, library_data, seating_edges, ramp_landing_width)
    ramp = _output_branches([ramp_slabs, ramp_surfaces, ramp_facades, ramp_access, under_ramp])
    walls = _output_branches([walls] + additional_walls)
    theater_seating = _output_branches([theater_seating, aisles])
    notes.append('Finished: all the steps are complete.')
except (TypeError, ValueError) as exc:
    notes.append('NOT COMPLETE: {}'.format(exc))
    ghenv.Component.AddRuntimeMessage(GH_RuntimeMessageLevel.Error, str(exc))
report = '\n'.join(notes)
