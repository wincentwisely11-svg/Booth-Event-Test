import json
import struct

input_file = "final mix kk booth ex to web.glb"
output_file = "final_mix_kk_booth_fixed.glb"

with open(input_file, "rb") as fp:
    magic, version, length = struct.unpack("<III", fp.read(12))
    chunk0_len, chunk0_type = struct.unpack("<II", fp.read(8))
    json_data = json.loads(fp.read(chunk0_len).decode("utf-8"))
    chunk1_len, chunk1_type = struct.unpack("<II", fp.read(8))
    bin_data = fp.read(chunk1_len)

# 1. Perbaiki kaca (Gasing barier & kelereng) agar bening kristal tanpa blur & tanpa backface hilang
for mat in json_data.get("materials", []):
    if mat.get("name") == "16 - Default" or "KHR_materials_transmission" in mat.get("extensions", {}):
        mat["doubleSided"] = True
        mat["alphaMode"] = "BLEND"
        mat["pbrMetallicRoughness"] = {
            "baseColorFactor": [0.95, 0.98, 1.0, 0.16],
            "metallicFactor": 0.0,
            "roughnessFactor": 0.01,
        }
        mat["extensions"] = {
            "KHR_materials_transmission": {"transmissionFactor": 0.95},
            "KHR_materials_ior": {"ior": 1.05},
        }

# 2. Perbaiki texCoord: -1 & aktifkan doubleSided pada material bertekstur agar tidak hitam
for mat in json_data.get("materials", []):
    mat["doubleSided"] = True
    bct = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
    if bct and bct.get("texCoord", 0) < 0:
        bct.pop("texCoord", None)

# 3. Beri material krem/merah pada mesh yang materialnya kosong (None)
for mesh in json_data.get("meshes", []):
    for prim in mesh.get("primitives", []):
        if prim.get("material") is None:
            prim["material"] = 37  # Material krem bawaan (09 - Default)

ext_used = set(json_data.get("extensionsUsed", []))
ext_used.update(["KHR_materials_transmission", "KHR_materials_ior"])
json_data["extensionsUsed"] = list(ext_used)

# Rakit ulang file GLB baru
json_bytes = json.dumps(json_data, separators=(",", ":")).encode("utf-8")
json_bytes += b" " * ((4 - (len(json_bytes) % 4)) % 4)
bin_data += b"\x00" * ((4 - (len(bin_data) % 4)) % 4)

total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_data)

with open(output_file, "wb") as out:
    out.write(struct.pack("<III", 0x46546C67, 2, total_len))
    out.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
    out.write(json_bytes)
    out.write(struct.pack("<II", len(bin_data), 0x004E4942))
    out.write(bin_data)

print(f"Berhasil membuat file baru: {output_file}")