# Coordinate frames and direction API specification

Status: local frames, startup loading, UUID discovery, host endpoint contracts,
same-origin basis conversion and optional simulator outputs implemented in source
(2026-11-16). Physical TF, browser discovery, recording metadata and release packages
remain pending. Owning-object examples are application composition targets.
Architecture and implementation questions: robotos ADR 0029 (maintainer source).
Current shipped behavior: [coordinate frames](../coordinate-frames.md).

## Object model and canonical access

`Frame` is the generic coordinate-frame type. Domain objects expose a
`.frame` property. A world is an environment object, not a Frame alias.
The middleware need not create global `world` or `robot` singletons: these
names below are application-owned objects used to illustrate the contract.

```python
world.frame.directions.UP
robot.body.frame.directions.FORWARD
camera.frame.directions.FORWARD  # only if its convention declares forward

world_frame = world.frame
body_frame = robot.body.frame
frame = world_frame  # a normal variable, not a third built-in object
```

| ID | Requirement |
|----|-------------|
| FRAME-01 | A Frame carries scoped identity and an immutable convention reference/hash. A display label alone is not identity. |
| FRAME-02 | Domain objects expose `.frame`; `world_frame` and `frame` are ordinary variables referencing a Frame. |
| FRAME-03 | `.directions` is canonical; `.dirs` is an equivalent read-only alias to the same direction view. No `.dir` alias in the initial contract. |
| FRAME-04 | `.axes` exposes coordinate-axis unit vectors X/Y/Z. `.convention` exposes signed semantic mappings, handedness, units and convention version. |
| FRAME-05 | Direct `robot.F`, `robot.axes.F`, and implicit world/body defaults are superseded design suggestions, not compatibility APIs to implement. |

## Directions and axes

```python
frame.directions.FORWARD
frame.dirs.FORWARD
frame.dirs.F

frame.axes.X                 # local coordinate unit vector (1, 0, 0)
frame.convention.up_axis     # e.g. "+Y"
frame.convention.forward_axis  # e.g. "+X", or absent if not defined
```

The direction view exposes these names when the corresponding semantics
are declared by the frame convention:

| Canonical | Alias | Opposite |
|-----------|-------|----------|
| FORWARD | F | BACKWARD / B |
| BACKWARD | B | FORWARD / F |
| LEFT | L | RIGHT / R |
| RIGHT | R | LEFT / L |
| UP | U | DOWN / D |
| DOWN | D | UP / U |

| ID | Requirement |
|----|-------------|
| DIR-01 | All access paths for a direction return semantically identical immutable frame-bound unit vectors. Object identity is not required across languages. |
| DIR-02 | Values carry frame identity and convention hash; they are not unlabelled tuples or global numeric-axis constants. |
| DIR-03 | Opposites negate each other. Defined independent forward/left/up vectors are orthogonal and consistent with the declared handedness. |
| DIR-04 | UP is frame-declared up, not a live gravity measurement. Body UP can differ from world UP when a robot tilts. |
| DIR-05 | FORWARD and LEFT require a declared semantic heading/basis. A world with only up configured must not invent forward; undefined access returns a typed undefined-direction error. |
| DIR-06 | Resolving body-local directions needs no live pose. Expressing them in another frame requires an explicit valid transform at a requested time; missing/stale transforms are errors. |
| DIR-07 | LEFT/RIGHT are translation directions. Angular turning has a separate API. A differential-drive command endpoint rejects unsupported sideways/vertical commands rather than turning implicitly. |
| DIR-08 | Reading any axis or direction never sends a command. Vector construction does not imply hardware motion capability. |

For fully declared right-handed X-forward presets:

| Direction | `z_up_x_forward` | `y_up_x_forward` |
|-----------|------------------|------------------|
| F / B | +X / -X | +X / -X |
| L / R | +Y / -Y | -Z / +Z |
| U / D | +Z / -Z | +Y / -Y |

`frame.axes.X/Y/Z` always denotes the local coordinate basis. It does not
claim that X means forward or that any local axis is aligned with the world.
Copies expressed in different frames must carry their new frame identity.

Python, TypeScript/web, Rust and C++ provide equivalent typed semantics with
language-appropriate access syntax. C uses opaque frame handles and explicit
direction-resolution functions, with stable direction constants and matching
short aliases. Exact C function signatures and status mappings remain subject
to ABI review; do not freeze them from pseudocode.

## Configuration, discovery and data boundaries

| ID | Requirement |
|----|-------------|
| CFG-01 | Support named right-handed signed-axis conventions per frame, with project defaults for new declarations. Up-axis alone does not define a full convention. |
| CFG-02 | CLI configuration writes validated explicit startup files. It does not silently reconfigure active endpoints. |
| CFG-03 | Effective SDK/CLI inspection returns the running authority's declared frame metadata and provenance, not the inspecting machine's defaults. |
| CFG-04 | Frame declarations are immutable for their identity; changing semantics requires new identities and separate topic/endpoint contracts. |
| DATA-01 | Payload bytes remain unchanged in generic forwarding. Conversions are explicit, schema-aware and include parent/child semantics. |
| DATA-02 | Missing metadata is unknown. Consumers can require a compatible contract; unknown does not mean Z-up. |
| DATA-03 | Odometry binds both parent and child frames. Bare Twist requires endpoint bindings because it has no frame_id. |
| DATA-04 | Current warehouse ROS-style topics retain their existing XY/Z-yaw contract; alternate outputs use explicit topics/frames. |
| DATA-05 | Rendering can remain Y-up internally. Adapters own world/render/message conversion, including sensors, controls and asset placement. |
| DATA-06 | Recordings preserve descriptor/binding snapshots; replay does not reinterpret samples using current local configuration. |
| DATA-07 | Firmware body/sensor axes are not changed merely by selecting a world convention. Coordinate metadata uses separate additive protocol fields; existing payload layouts stay unchanged. |

Physical conversion, browser discovery transport, TF lookup services,
covariance semantics and bag metadata remain implementation work
specified architecturally in ADR 0029. They are not present features.

## Acceptance and agent handoff

Before marking the feature implemented:

1. Share golden fixtures across SDKs for aliases, basis vectors, opposite
   directions, signed axes, unit length, frame identity and undefined semantics.
2. Verify body/world distinction at nonzero heading and tilt, transform time
   selection, missing/stale-transform errors, and unsupported motion rejection.
3. Verify CLI file validation, startup loading, effective discovery, declaration
   conflicts, late joining and compatibility with peers lacking metadata.
4. Verify explicit vector, orientation and covariance conversion with both
   parent/child bases; define covariance meaning before enabling that adapter.
5. Exercise simulator lessons under Y-up/Z-up views and wire profiles while
   preserving the existing default; verify recording/replay metadata.
6. Update implementation-status, language SDK docs, inspector, firmware/bridge
   handoffs where affected, and native packs only after corresponding code lands.

Agents must not add competing robot/global aliases or document these examples
as installed SDK features. Keep this specification authoritative; sibling
handoffs link here and summarize their own integration responsibilities.

## Implementation progress (2026-11-15)

Implemented in source: immutable local Frame/Convention/FrameVector APIs in
Rust, C, C++, Python, Node and browser SDKs; axes/directions/dirs aliases,
scoped identity, convention metadata and SHA-256 definition hashes. CLI axes
presets/configure/show/validate edits or resolves explicit local TOML files;
project manifests validate versioned coordinates sections. File edits do not
reconfigure running nodes or automatically load SDK Frame constructors.

Historical limits after the local foundation (subsequent runtime and endpoint
sections below supersede these): physical TF/basis/pose/covariance
conversion, simulator and
gateway adapters, bag metadata, and new platform packages. Existing wire and
sensor semantics are unchanged. No full-feature completion is claimed.

Python/TypeScript use `frame.dirs.F` / `frame.axes.X`; Rust/C++ use accessors
`frame.dirs().F()` / `frame.axes().X()`. Application-owned world/body/camera
objects can expose these instances as `.frame`; there are no new global objects.

```python
from robotos import Frame, Convention
world_frame = Frame(0, "/robot/01", "my-app", "world",
                    Convention.preset("y_up_x_forward"))
assert world_frame.dirs.U.components == (0.0, 1.0, 0.0)
assert world_frame.dirs.L.components == (0.0, 0.0, -1.0)
print(world_frame.convention.definition_hash)
```

Cross-frame `expressed_in(target)` supports only equal scoped identity and
convention; other requests return a typed unsupported-transform error. No
lookup or timestamp parameter exists yet. Missing forward gives a typed
undefined-direction error. C returns NOT_FOUND and leaves output unchanged;
INVALID_ARGUMENT covers invalid inputs. Metadata strings are borrowed until
frame destruction; C++ vectors retain shared frame ownership. Use the
new opaque C frame handle and matching destroy; existing structs are unchanged.

Convention hashes are lowercase SHA-256 over ASCII
`robotos.axes.v1|right|m|rad|up=<SIGNED_AXIS>|forward=<SIGNED_AXIS_OR_none>`.
Shared fixtures cover 24 complete right-handed signed bases and six up-only
frames. The up axis is frame-declared, not measured gravity.

CLI example: `robotos axes configure --file axes.toml --frame world --preset
y_up_x_forward`, then `robotos axes show --file axes.toml --frame world --effective`.
Configuration uses version=1, default_convention and frames.NAME.convention.
Updates preserve unrelated TOML/comments and use validated atomic replacement.
Live-node axes list/get and explicit startup-file loading are implemented as
described below. Local Frame construction alone does not register with a node.

## Implemented node registry and startup (2026-11-15)

This section supersedes the earlier local-only progress limits for startup,
node-owned registration and discovery. Other pending integration items remain.

```python
from robotos import Node
with Node("robot_app", coordinate_file="axes.toml") as node:
    world_frame = node.axes.get_frame("world")  # declared by startup file
    body_frame = node.axes.declare_frame("body")  # node default convention
    snapshot = node.axes.snapshot()
    print(snapshot["node_uuid"], body_frame.dirs.F.components)

# From another node, query an explicit authority UUID:
# frame = reader.axes.get_frame("world", owner_uuid=owner_uuid)
```

Rust: NodeConfig::new(...).with_coordinates_file(PATH), Node::with_config,
node.axes().list_frames/get_frame/default_convention, node.declare_frame and
node.query_axes(UUID, ID_OR_EMPTY, timeout). Managed nodes support the same
configuration. C++: NodeOptions.coordinate_file (explicit transport), or
Node::from_coordinate_file(name, path) (normal transport defaults), plus declare_frame,
get_frame and axes_json. Node.js uses coordinateFile and asynchronous node.axes
methods; async queries are tracked so close waits for native work to finish.
Python queries are synchronous; NodeAxes does not keep a node alive by a cycle.
Browser SDK currently exposes local geometry only; connected discovery needs
an inspector/companion transport adapter and is not claimed here.

C ABI additions: robotos_node_create_from_file (normal ROBOTOS_* defaults),
robotos_node_create_with_coordinates (explicit transport),
robotos_node_declare_frame, robotos_node_get_frame and robotos_node_axes_json.
Returned C frame handles are owned. JSON out_len excludes NUL; capacity must
be at least out_len+1. On RESOURCE_EXHAUSTED grow the buffer and retry; all
other failures return no partial JSON. Native bindings are lazy in Python/Node
so older libraries continue supporting older operations; these new operations
require rebuilding the native library.

```toml
[coordinates]
version = 1
namespace = "/robot/01"
default_convention = "y_up_x_forward"
[coordinates.frames.world]
convention = "z_up_x_forward"
```

```text
robotos axes list --node UUID
robotos axes get --node UUID --frame world --json
```

The startup reader uses the same strict coordinate schema as the CLI. A
namespace defaults to /; transport domain comes from the actual NodeConfig.
No implicit world/body frames are registered. Declarations are immutable for
node UUID + namespace + frame ID; equal repeats do not advance revision.
Different authorities remain distinct even when frame names match. This is
not a distributed arbitration mechanism for shared physical frames.

Query service: /{UUID}/_axes, version 1, protobuf NodeAxesRequest/Response.
Snapshots include default_convention/default_source, frames, revision, domain,
namespace and node_uuid. Frame entries include convention and source. Queries
are read-only, lifecycle-ungated and hidden from ordinary endpoint lists.
Clients verify owner/scope/version and hashes, with bounded propagation retry.
Metadata is self-reported, not an authentication or motion-safety boundary.

Registry capacity is 256, frame/namespace length <=1024 bytes, source <=4096.
The protobuf snapshot is capped at 2 MiB including publisher contracts.
Protocol definitions and acceptance tests are part of ADR 0029.


## Endpoint contracts and conversion (2026-11-16)

Host SDKs support explicit publisher bindings and strict subscriptions. Existing
unbound APIs remain compatible; empty bindings mean unknown, never assumed axes.
Each binding is a quantity role plus an exact frame reference: domain, namespace,
authority UUID, frame ID and definition hash. Publishers may only bind frames
already declared by their own node. Remote declarations may be queried and used
as strict subscription expectations.

| Schema | Required roles | Constraints |
|---|---|---|
| geometry.v1.Vector3 | vector | One expression frame |
| geometry.v1.Twist | linear, angular | Same frame, same physical origin |
| geometry.v1.Pose / Quaternion | parent, child | Active child-to-parent rotation |
| nav.v1.Odometry | pose.parent, pose.child, twist | twist equals pose.child; payload IDs must match |
| sensor.v1.LaserScan | scan | Payload frame_id must match; angular sample convention remains schema-defined |

All schemas above have the `robotos.` prefix. Unknown schemas/roles are rejected
by framed APIs; ordinary opaque endpoints continue to work. Binding metadata
never rewrites bytes or proves that sensor measurements are correct.
Contracts are frozen for **node UUID + topic + schema**, including after publisher
closure. Envelopes lack endpoint IDs; permitting rebinding would reinterpret
queued samples. Use a new topic or node UUID to change a contract. The node's
axes snapshot retains historical contracts; graph presence shows live endpoints.

Strict subscriptions query one explicitly chosen publisher authority, validate
the exact contract and filter messages by that envelope publisher UUID. Frame-ID
contradictions in Odometry/LaserScan are skipped and counted; the subscriber
continues. Rust raw subscribers expose frame_mismatches(). This is a trusted
network consistency check, not identity authentication. Restarted publishers
have new UUIDs and require an explicit new subscription.

```python
from robotos import BasisChange, Convention
from robotos.messages.robotos.geometry.v1.geometry_pb2 import Vector3
# owner and reader are running Nodes; body was declared by owner.
pub = owner.create_publisher_with_frames("/velocity_vector", Vector3, {"vector": body})
sub = reader.create_subscriber_with_frames("/velocity_vector", Vector3, {"vector": body})
change = BasisChange(Convention.preset("y_up_x_forward"), Convention.preset("z_up_x_forward"))
assert change.vector((4.25, 0, -3)) == (4.25, 3, 0)
```

Rust uses publisher_with_frames/subscriber_with_frames and QuantityFrameBinding;
C++ create_publisher_with_frames/create_subscriber_with_frames takes a vector of
QuantityFrameBinding. Node.js createPublisherWithFrames is synchronous;
createSubscriberWithFrames is asynchronous and must be awaited. Python framed
creation and metadata queries are synchronous, protected against concurrent
Node.close. C inputs are robotos_frame_binding_t arrays copied during creation.

`BasisChange(source_convention, target_convention)` (Rust `new`; C/C++ signed axis
codes) performs a same-origin basis conversion: vector(), quaternion(child_change,
xyzw), vector_covariance(3x3). C uses robotos_basis_vector/quaternion/vector_covariance;
C/C++ covariance buffers are row-major flat arrays. Both conventions need forward
and up. Quaternion conversion uses **C_parent R C_child^-1**, normalizes nonzero
finite inputs and returns xyzw. Vector covariance uses C Sigma C^T. Invalid shapes,
nonfinite values and zero quaternions fail explicitly. No physical translation,
TF lookup, pose/Euler covariance or LaserScan sample rotation is provided.
FrameVector.expressed_in still rejects nonidentical frames: BasisChange does not
establish physical frame equivalence or bypass frame identity.

Additive protocol fields: graph.Endpoint.frame_bindings=5,
NodePresence.coordinate_revision=10 / coordinate_version=11 (0 means unsupported),
NodeAxesResponse.publishers=9. Full query validation checks references against
returned declarations and rejects conflicting/duplicate contracts. CLI `topic info
TOPIC --frames`, inspector graph JSON and C ABI graph JSON expose the hints. They
are self-reported; use the UUID axes query for a fresh full snapshot.

## Simulator opt-in profile

`robotos-sim --coordinates-file axes.toml` loads the same explicit coordinates
section. Internal simulation remains Y-up/XZ. Legacy /robot/01/odom, cmd_vel and
scan keep ROS-style XY floor/Z-yaw, with reserved odom/base_link Z-up frames.
Reserved sim_world/sim_base_link describe the Y-up simulation basis. Conflicting
startup declarations fail before readiness.

A y_up_x_forward default adds /robot/01/odom_y_up and cmd_vel_y_up using
odom_y_up/base_link_y_up. A y_up_neg_z_forward default adds the corresponding
`_y_up_neg_z_forward` topics and frame suffixes. These are additional outputs;
no legacy topic is reinterpreted. Odometry publishers advertise exact bindings.
Alternate commands convert to the simulator basis and reject lateral, vertical,
roll/pitch or nonfinite input the warehouse vehicle cannot execute. They accept
legacy unbound publishers on the explicit profile topic; strict authenticated
command authority selection is not claimed. Both command streams feed the same
vehicle; use one controller at a time. LaserScan stays on its legacy topic with
right/front/left samples; zero covariance arrays remain unchanged unknown values.

Source tests cover both alternate profiles and legacy output. These changes
require rebuilt native libraries and simulator binaries; previous student packs
are not evidence of feature availability. Physical TF, gateway adapters, browser
connected discovery, recording metadata and release packaging remain open work.
