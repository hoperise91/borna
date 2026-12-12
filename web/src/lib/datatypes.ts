// The data list (NVDB-style): which road properties the panel shows, grouped, and which of them
// can colour the map. New data types become rows here, never new tabs.
import type { Strings } from "./i18n";

export type Mode = "category" | "surface" | "maxspeed" | "aadt" | "width" | "owner" | "gradient";
export type ObjectType = "junction" | "level_crossing" | "border" | "toll" | "ferry"
  | "bridge" | "tunnel" | "limit" | "speed_camera" | "bus_stop";
export type DataId = "category" | "owner" | "eroad" | "surface" | "lanes" | "width" | "structures" | "curve"
  | "gradient" | "carriageway" | "built_up" | "limits" | "maxspeed" | "aadt" | `obj_${ObjectType}`;

/** colour: can colour the map; object: a point object type, shown as map dots and listed nearby. */
export interface DataType { id: DataId; label: keyof Strings; colour?: Mode; object?: ObjectType }

export const DATA_GROUPS: { label: keyof Strings; items: DataType[] }[] = [
  { label: "grp_network", items: [
    { id: "category", label: "layer_category", colour: "category" },
    { id: "owner", label: "layer_owner", colour: "owner" },
    { id: "eroad", label: "eroad" },
  ] },
  { label: "grp_road", items: [
    { id: "surface", label: "layer_surface", colour: "surface" },
    { id: "lanes", label: "lanes" },
    { id: "width", label: "layer_width", colour: "width" },
    { id: "structures", label: "structures" },
    { id: "curve", label: "curves" },
    { id: "gradient", label: "layer_gradient", colour: "gradient" },
    { id: "carriageway", label: "carriageway" },
  ] },
  { label: "grp_traffic", items: [
    { id: "built_up", label: "built_up" },
    { id: "maxspeed", label: "layer_maxspeed", colour: "maxspeed" },
    { id: "aadt", label: "layer_aadt", colour: "aadt" },
    { id: "limits", label: "limits" },
  ] },
  { label: "grp_objects", items: [
    { id: "obj_junction", label: "obj_junction", object: "junction" },
    { id: "obj_level_crossing", label: "obj_level_crossing", object: "level_crossing" },
    { id: "obj_border", label: "obj_border", object: "border" },
    { id: "obj_toll", label: "obj_toll", object: "toll" },
    { id: "obj_ferry", label: "obj_ferry", object: "ferry" },
    { id: "obj_bridge", label: "obj_bridge", object: "bridge" },
    { id: "obj_tunnel", label: "obj_tunnel", object: "tunnel" },
    { id: "obj_limit", label: "obj_limit", object: "limit" },
    { id: "obj_speed_camera", label: "obj_speed_camera", object: "speed_camera" },
    { id: "obj_bus_stop", label: "obj_bus_stop", object: "bus_stop" },
  ] },
];

export const OBJECT_COLOR: Record<ObjectType, string> = {
  junction: "#2c9c5a", level_crossing: "#c0392b", border: "#6a3d9a", toll: "#d99a00", ferry: "#1f78b4",
  bridge: "#5b7fa6", tunnel: "#4a4a4a", limit: "#e8590c", speed_camera: "#d6336c", bus_stop: "#0b7285",
};

export const DATA_TYPES: DataType[] = DATA_GROUPS.flatMap((g) => g.items);
export const COLOUR_MODES: DataType[] = DATA_TYPES.filter((d) => d.colour);
export const DEFAULT_DATA: DataId[] = ["category", "owner", "eroad", "surface", "maxspeed",
  "obj_junction", "obj_border", "obj_toll", "obj_ferry"];
