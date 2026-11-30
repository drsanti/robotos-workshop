# Optional lab: explicit frames and basis conversion

This lab targets the new source SDK (2026-11-16) or a future verified feature
pack. Earlier student binaries lack these APIs. The regular warehouse lessons
continue using /robot/01/odom, cmd_vel and scan with XY floor / Z-yaw.

## 1. Keep world and body meanings separate

A frame owns direction semantics. An application may expose world.frame and
robot.body.frame, but the middleware does not create these objects as globals.
Use frame.directions.FORWARD or frame.dirs.F; axes.X is the numeric local X basis.
LEFT is a translation direction, not an instruction to turn the robot.

With a rebuilt Python SDK/native library:

```python
from robotos import Node, Convention, BasisChange
with Node("frame_lab", multicast=False) as node:
    body = node.axes.declare_frame("body", Convention.preset("y_up_x_forward"))
    print(body.authority, body.frame_id, body.convention.definition_hash)
    assert body.dirs.F.components == (1, 0, 0)
    assert body.directions.LEFT.components == (0, 0, -1)
    assert body.dirs.U.components == (0, 1, 0)
    print(node.axes.snapshot())

change = BasisChange(Convention.preset("y_up_x_forward"), Convention.preset("z_up_x_forward"))
assert change.vector((4.25, 0, -3)) == (4.25, 3, 0)
```

This declares metadata owned by the lab node. It does not locate a real robot,
move it, or establish a physical transform to another node's body frame. Equal
short names under different authorities remain distinct.

## 2. Inspect the running simulator, not local defaults

Use robotos node list to find its UUID. With a newly built simulator and CLI:

```powershell
robotos axes list --node UUID
robotos topic info /robot/01/odom --frames
```

Replace UUID with the actual runtime UUID. Inspect odom/base_link as Z-up and
sim_world/sim_base_link as Y-up. A missing metadata service is unknown; do not
assume that the installed binary supports a frame profile.

## 3. Compare separate profile topics

A newly built simulator can load --coordinates-file axes.toml:

```toml
[coordinates]
version = 1
namespace = "/robot/01"
default_convention = "y_up_x_forward"
```

Compare /robot/01/odom_y_up with /robot/01/odom. For sim x=4.25,z=-3, the Y-up
position is (4.25,0,-3); the legacy position is (4.25,3,0). The corresponding
parent/child IDs differ. Never publish Y-up commands onto the legacy cmd_vel
topic. LaserScan retains its right/front/left legacy sample convention.

## 4. Recognize what metadata cannot do

Two-sided quaternion conversion needs both parent and child basis changes.
BasisChange provides same-origin convention math; it does not look up physical
TF, resolve transform timestamps or convert arbitrary pose/Euler covariance.
Strict subscriptions choose an explicit publisher UUID and exact quantity
bindings. They detect inconsistent metadata/IDs, not malicious senders or
incorrect sensor measurements.

The [shared specification](specs/coordinate-frames.md) defines all SDK methods,
roles, aliases and limits. Use one command controller stream at a time. Rebuild
and smoke each native platform before distributing a pack that teaches these
new features; this source lab does not certify older packages.
