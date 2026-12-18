# Run inside Blender: keys a custom property "talk" (0..1) per frame on each character object from glow_curves.json.
# Then drive Emission Strength (or a mouth shape key / scale) with a driver: base + gain * var, var = ["talk"] of the object.
import bpy, json
C = json.load(open("/d1/bar4/audio/glow_curves.json"))
MAP = {"neon": "Neon", "fable": "Fable", "astra": "Astra", "bartender": "Bartender"}  # edit to your object names
done = []
for spk, obj_name in MAP.items():
    ob = bpy.data.objects.get(obj_name)
    if not ob:
        continue
    for i, v in enumerate(C["curves"][spk]):
        ob["talk"] = v
        ob.keyframe_insert('["talk"]', frame=i + 1)
    done.append(obj_name)
result = done
