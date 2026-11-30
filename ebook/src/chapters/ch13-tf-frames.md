# Chapter 13 — Frames & TF (concept)

## Learning outcomes

- State why a pose needs a **frame_id**  
- Sketch `map → odom → base_link → sensor`  
- Read `frame_id` / `child_frame_id` on warehouse odom  
- Avoid mixing frames silently  

## Prerequisites

- Chapter 3 (odometry)  

## 1. Motivation

“x = 3.0” is useless for docking unless everyone agrees **which origin and axes** that `x` lives in.

## 2. Theory

| Term | Meaning |
|------|---------|
| Frame | Named coordinate system (`odom`, `base_link`, `map`) |
| `frame_id` | Frame a quantity is expressed in |
| TF | Tree of transforms between frames over time |

Warehouse **P0** does not require you to run a full TF publisher lab. Odometry messages already carry frame fields — treat them as a contract hint. A full TF tree is a later course topic.

### 2.1 Convention metadata is separate from physical TF

A convention says which signed local axes mean forward and up. A physical
transform also relates origins and orientations, at a time. Switching Y-up/Z-up
metadata alone cannot locate a camera relative to the robot.

The newer source SDK uses `Frame` values. Applications may expose
`world.frame.directions.UP` and `robot.body.frame.dirs.F`. `.dirs` aliases
`.directions`; F/B/L/R/U/D alias FORWARD/BACKWARD/LEFT/RIGHT/UP/DOWN.
`.axes.X/Y/Z` are numeric basis vectors, not semantic direction names. World and
body contexts remain explicit. `world_frame = world.frame` and `frame = world_frame`
create ordinary references; they are not three built-in globals. A world without
a declared heading can provide UP/DOWN while FORWARD/LEFT remain undefined.

A runtime frame identity includes domain, namespace, authority UUID, frame ID and
convention hash. Two nodes both saying `base_link` have not established that their
frames are physically identical. A bare Twist has no frame_id; the newer host
SDK can bind its linear/angular roles through endpoint metadata. Missing metadata
means unknown, not automatically Z-up. Current warehouse lessons keep their
explicit legacy contract and remain usable with older packs.

BasisChange performs same-origin convention math: vectors, child-to-parent
quaternions using `C_parent R C_child^-1`, and 3x3 vector covariance. It is not a
physical TF service. Time-aware TF lookup, arbitrary pose/Euler covariance and
recorded frame snapshots are still roadmap work. The existence of TF protobuf
messages does not mean those runtime facilities are implemented.

The source APIs and optional Y-up topic profiles require a verified new SDK and
simulator build. Earlier student binaries lack this feature. For an optional
exercise see the [explicit frame lab](../reference/coordinate-frame-lab.md) and
[frame reference](../reference/coordinate-frames.md).

Classic chain:

```text
map → odom → base_link → sensor_link
```

Mixing frames (e.g. treating `odom` meters as `map` meters without a transform) produces silent geometry bugs.

## 3. Architecture

```mermaid
flowchart LR
  map[map] --> odom[odom]
  odom --> base[base_link]
  base --> sensor[sensor_link]
```

## 4. Sequence (mental model)

```mermaid
sequenceDiagram
  participant S as sim
  participant N as your node
  S->>N: Odometry frame_id=odom child=base_link
  Note over N: Interpret pose only in that frame pair
```

## 5–6. Hands-on (discussion + WH-02)

While running WH-02, print or echo odom and note any `frame_id` fields your tooling shows. No separate TF binary lab in this pack.

## 7–8. Expected insight

You can answer: “This is the pose of child `base_link` expressed in parent `odom`, not GPS.”

## 9. Troubleshooting

| Symptom | Fix |
|---------|-----|
| Path looks rotated vs viewport | Wrong yaw/frame assumption |
| “Dock at x=3” fails in class | Instructor meant a **map** mark — ask which frame |

## 10. Check yourself

Is “x=3.0” enough to dock? Why?

## Glossary

| Term | Meaning |
|------|---------|
| `odom` frame | Local integrated pose frame |
| `map` frame | World/map frame (later) |
| TF | Transform tree between frames |

## Next

- Capstone WH-08 with honest frame talk in your note  
- Theory: [`docs/theory/12-tf-frames.md`](../reference/repository/docs/theory/12-tf-frames.md)  
- Future: dedicated TF publisher lab (lab-outline “out of pack”)  

## Simulator coordinates (Y-up)

The simulator HUD and layouts use an **XZ floor with +Y up**.
Warehouse topics keep ROS-compatible coordinates: **odom x = sim x,
odom y = -sim z**; warehouse odom z is zero. Yaw has the same angle,
but the odom quaternion rotates about message +Z. Commands remain
`Twist.linear.x` and `Twist.angular.z`; a positive turn goes left.
For example, HUD `x=4.25, z=-3` corresponds to odom `x=4.25, y=3`.
The `x y yaw` output in the Python labs is message coordinates.
See [coordinate frames](../reference/coordinate-frames.md) from the workshop root.
